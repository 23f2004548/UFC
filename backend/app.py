import asyncio
import json
import os
import re
import secrets
import time
from threading import Lock

import click
from flask import Flask, abort, jsonify, request, session
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_login import (
    LoginManager,
    current_user,
    login_user,
    logout_user,
    login_required,
)
from flask_migrate import Migrate
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_wtf.csrf import CSRFProtect, generate_csrf
from redis import Redis
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, User, Favorite, Fighter, Fight, Ranking
from services import snapshot, summary, replay
from ingest import fetch, sync

app = Flask(__name__)
from history import history
app.register_blueprint(history)
redis_url = os.getenv("REDIS_URL")
cache = Redis.from_url(redis_url) if redis_url else None
app.config.update(
    SECRET_KEY=os.getenv("SECRET_KEY") or secrets.token_hex(32),
    SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", "sqlite:///demo.db"),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("HTTPS_ONLY") == "1",
    MAX_CONTENT_LENGTH=16384,
)
db.init_app(app)
Migrate(app, db)
login = LoginManager(app)
CSRFProtect(app)
limiter = Limiter(get_remote_address, app=app, storage_uri=redis_url or "memory://")
socket = SocketIO(
    app, async_mode="threading", message_queue=redis_url, channel="roundbook"
)
CACHE_KEY = "roundbook:season:v1"


def season():
    cached = cache.get(CACHE_KEY) if cache is not None else None
    if cached:
        return json.loads(cached)
    data = snapshot()
    if cache is not None:
        cache.setex(CACHE_KEY, 60, json.dumps(data))
    return data


def invalidate():
    if cache is not None:
        cache.delete(CACHE_KEY)


@app.cli.command("sync")
@click.option("--interval", type=click.IntRange(min=60))
def import_feed(interval):
    """Run once or refresh every N seconds in a dedicated process."""
    while True:
        try:
            sync(asyncio.run(fetch()))
            invalidate()
            click.echo("Demo season synchronized")
        except Exception:
            db.session.rollback()
            if not interval:
                raise
            app.logger.error("Import failed. Retrying next interval.")
        finally:
            db.session.remove()
        if not interval:
            return
        time.sleep(interval)


@app.cli.command("promote")
@click.argument("username")
def promote(username):
    user = db.session.scalar(db.select(User).filter_by(username=username.lower()))
    if not user:
        raise click.ClickException("Unknown account")
    user.admin = True
    db.session.commit()


@app.errorhandler(HTTPException)
def error(exc):
    return jsonify(error=exc.description), exc.code


@app.after_request
def no_cache(response):
    response.headers["Cache-Control"] = "no-store"
    return response


def body():
    data = request.get_json()
    if not isinstance(data, dict):
        abort(400, "Expected a JSON object")
    return data


def number(key, default, maximum):
    value = request.args.get(key, str(default))
    if not re.fullmatch(r"[0-9]{1,6}", value) or not 1 <= int(value) <= maximum:
        abort(400, f"Invalid {key}")
    return int(value)


@app.get("/api/fighters")
def fighters():
    data = season()
    query = request.args.get("q", "").strip().casefold()
    division = request.args.get("division")
    page, size = number("page", 1, 100000), number("size", 24, 100)
    rows = [
        summary(f)
        for f in data["fighters"].values()
        if (not division or f["division"] == division)
        and query in (f["name"] + " " + f["nickname"]).casefold()
    ]
    rows.sort(key=lambda f: (f["division"], f["rank"] or 999, f["name"]))
    return jsonify(
        items=rows[(page - 1) * size : page * size],
        total=len(rows),
        page=page,
        source="mock",
    )


@app.get("/api/fighters/<slug>")
def profile(slug):
    fighter = season()["fighters"].get(slug)
    if not fighter:
        abort(404, "Fighter not found")
    return jsonify(fighter=fighter, source="mock")


@app.get("/api/events")
def events():
    return jsonify(items=list(season()["events"].values()), source="mock")


@app.get("/api/events/<slug>")
def event(slug):
    item = season()["events"].get(slug)
    if not item:
        abort(404, "Event not found")
    return jsonify(event=item, source="mock")


@login.user_loader
def load_user(uid):
    return db.session.get(User, int(uid))


@app.get("/api/session")
def account():
    user = None
    if current_user.is_authenticated:
        user = dict(
            username=current_user.username,
            admin=current_user.admin,
            favorites=list(
                db.session.scalars(
                    db.select(Favorite.fighter).filter_by(account=current_user.id)
                )
            ),
        )
    return jsonify(user=user, csrf=generate_csrf())


@app.post("/api/auth/<action>")
@limiter.limit("15 per minute")
def auth(action):
    if action == "logout":
        logout_user()
        session.clear()
        return account()
    data = body()
    name, password = data.get("username"), data.get("password")
    if not isinstance(name, str) or not re.fullmatch("[A-Za-z0-9_]{3,32}", name):
        abort(400, "Use 3–32 letters, digits or underscores")
    if not isinstance(password, str) or not 12 <= len(password) <= 128:
        abort(400, "Use a password of 12–128 characters")
    name = name.lower()
    if action == "register":
        user = User(username=name, password_hash=generate_password_hash(password))
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            abort(409, "Username unavailable")
    elif action == "login":
        user = db.session.scalar(db.select(User).filter_by(username=name))
        if not user or not check_password_hash(user.password_hash, password):
            abort(401, "Invalid login")
    else:
        abort(404)
    session.clear()
    login_user(user)
    return account()


@app.route("/api/favorites/<slug>", methods=["PUT", "DELETE"])
@login_required
def favorite(slug):
    if not db.session.get(Fighter, slug):
        abort(404)
    item = db.session.get(Favorite, (current_user.id, slug))
    if request.method == "PUT" and not item:
        db.session.add(Favorite(account=current_user.id, fighter=slug))
    elif request.method == "DELETE" and item:
        db.session.delete(item)
    db.session.commit()
    return account()


@app.route("/api/fighters/<slug>", methods=["PUT", "DELETE"])
@login_required
def edit(slug):
    if not current_user.admin:
        abort(403)
    if not re.fullmatch("[a-z0-9-]{1,64}", slug):
        abort(400)
    item = db.session.get(Fighter, slug)
    if db.session.scalar(
        db.select(Fight.slug).where(or_(Fight.red == slug, Fight.blue == slug)).limit(1)
    ) or db.session.scalar(db.select(Ranking.fighter).filter_by(fighter=slug).limit(1)):
        abort(409, "Imported fighters are managed by the feed")
    if request.method == "DELETE":
        if not item:
            abort(404)
        db.session.query(Favorite).filter_by(fighter=slug).delete()
        db.session.delete(item)
    else:
        data = body()
        limits = dict(name=80, division=40, country=50, nickname=60, stance=20)
        if set(data) != set(limits) or any(
            not isinstance(data[k], str)
            or len(data[k]) > n
            or (k != "nickname" and not data[k].strip())
            for k, n in limits.items()
        ):
            abort(400, "Expected name, division, country, nickname and stance")
        db.session.merge(Fighter(slug=slug, **data))
    db.session.commit()
    invalidate()
    return "", 204


def frame(script):
    if not script:
        return dict(lines=[], tick=0)
    tick = int(time.time() // 4)
    count = 1 + tick % len(script["lines"])
    return dict(script, lines=script["lines"][:count], tick=tick)


def broadcast():
    previous = -1
    while True:
        tick = int(time.time() // 4)
        if tick != previous:
            with app.app_context():
                script = replay(season())
                socket.emit("frame", frame(script), to="replay")
            previous = tick
        socket.sleep(1)


@app.cli.command("broadcast")
def worker():
    """Start one shared replay producer when using Redis."""
    if cache is None:
        raise click.ClickException("Shared broadcast requires REDIS_URL")
    broadcast()


guard = Lock()
producer = None


@socket.on("watch")
def watch():
    global producer
    join_room("replay")
    emit("frame", frame(replay(season())))
    if cache is None and not app.testing:
        with guard:
            if producer is None or not producer.is_alive():
                producer = socket.start_background_task(broadcast)


@socket.on("unwatch")
def unwatch():
    leave_room("replay")


if __name__ == "__main__":
    socket.run(app, host="127.0.0.1", port=5000, allow_unsafe_werkzeug=True)
