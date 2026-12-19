import os
import re
import secrets
import hmac
from itsdangerous import URLSafeTimedSerializer, BadData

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
from flask_wtf.csrf import CSRFProtect, generate_csrf
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, User, Favorite, Editorial
from sqlalchemy import inspect

from history import history, archive

app = Flask(__name__)
app.register_blueprint(history)
redis_url = os.getenv("REDIS_URL")
app.config.update(
    SECRET_KEY=os.getenv("SECRET_KEY") or secrets.token_hex(32),
    SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", "sqlite:///roundbook.db"),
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


@login.user_loader
def load_user(uid):
    user = db.session.get(User, int(uid))
    if user and hmac.compare_digest(session.get("login_version", ""), version(user)):
        return user
    return None


def version(user):
    return hmac.digest(app.secret_key.encode(), user.password_hash.encode(), "sha256").hex()


def recovery_serializer(user):
    return URLSafeTimedSerializer(app.secret_key, salt="roundbook-recovery:" + version(user))


@app.post("/api/recovery")
@limiter.limit("4 per hour")
@login_required
def issue_recovery():
    password = body().get("password")
    if not isinstance(password, str) or len(password) > 128 or not check_password_hash(current_user.password_hash, password):
        abort(403, "Confirm your current password")
    code = recovery_serializer(current_user).dumps([current_user.id, secrets.token_urlsafe(16)])
    return jsonify(code=code)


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
    elif action == "reset":
        user = db.session.scalar(db.select(User).filter_by(username=name))
        code = data.get("code")
        invalid = "Invalid or expired recovery code"
        if not user or not isinstance(code, str) or len(code) > 512:
            abort(400, invalid)
        try:
            uid, _ = recovery_serializer(user).loads(code, max_age=90 * 86400)
        except (BadData, ValueError, TypeError):
            abort(400, invalid)
        if uid != user.id:
            abort(400, invalid)
        changed = db.session.execute(db.update(User).where(
            User.id == uid, User.password_hash == user.password_hash
        ).values(password_hash=generate_password_hash(password)))
        if changed.rowcount != 1:
            db.session.rollback()
            abort(400, invalid)
        db.session.commit()
        session.clear()
        return account()
    elif action == "login":
        user = db.session.scalar(db.select(User).filter_by(username=name))
        if not user or not check_password_hash(user.password_hash, password):
            abort(401, "Invalid login")
    else:
        abort(404)
    session.clear()
    session["login_version"] = version(user)
    login_user(user)
    return account()


@app.route("/api/favorites/<slug>", methods=["PUT", "DELETE"])
@login_required
def favorite(slug):
    if slug not in archive()["fighters"]:
        abort(404)
    item = db.session.get(Favorite, (current_user.id, slug))
    if request.method == "PUT" and not item:
        db.session.add(Favorite(account=current_user.id, fighter=slug))
    elif request.method == "DELETE" and item:
        db.session.delete(item)
    db.session.commit()
    return account()





def editorial_table():
    Editorial.__table__.create(db.engine, checkfirst=True)


@app.get("/api/editorial")
def editorial():
    if not inspect(db.engine).has_table(Editorial.__tablename__):
        return jsonify(edits={})
    return jsonify(edits={r.key: r.value for r in db.session.scalars(db.select(Editorial))})


@app.route("/api/admin/<kind>/<slug>", methods=["PUT", "DELETE"])
@login_required
def manage(kind, slug):
    if not current_user.admin:
        abort(403)
    if kind not in ("photo", "title"):
        abort(404)
    target = "fighters" if kind == "photo" else "bouts"
    if slug not in archive()[target]:
        abort(404)
    editorial_table()
    key = kind + ":" + slug
    item = db.session.get(Editorial, key)
    if request.method == "DELETE":
        if item:
            db.session.delete(item)
    else:
        data = body()
        source = data.get("source")
        if not isinstance(source, str) or not re.fullmatch(r"https://[a-zA-Z0-9.-]+/[^\s]{1,1000}", source):
            abort(400, "Provide a public HTTPS source link")
        value = data.get("value")
        if kind == "photo":
            if not isinstance(value, str) or not re.fullmatch(r"https://upload\.wikimedia\.org/wikipedia/commons/[^\s?#]{1,900}\.(jpg|jpeg|png|webp)", value, re.I):
                abort(400, "Use a direct Wikimedia Commons JPG, PNG or WebP link")
            if not source.startswith("https://commons.wikimedia.org/wiki/File:"):
                abort(400, "Link the Commons file page for credit")
        elif value not in ("Defense", "New champion", "Vacant", "Retained", "No decision"):
            abort(400)
        db.session.merge(Editorial(key=key, value=dict(value=value, source=source)))
    db.session.commit()
    return editorial()



if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)

