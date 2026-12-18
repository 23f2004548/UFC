from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from sqlalchemy import CheckConstraint, UniqueConstraint

db = SQLAlchemy()


class Fighter(db.Model):
    slug = db.Column(db.String(64), primary_key=True)
    name = db.Column(db.String(80), nullable=False, index=True)
    division = db.Column(db.String(40), nullable=False, index=True)
    nickname = db.Column(db.String(60), nullable=False, default="")
    country = db.Column(db.String(50), nullable=False)
    stance = db.Column(db.String(20), nullable=False, default="Orthodox")


class Ranking(db.Model):
    fighter = db.Column(db.ForeignKey("fighter.slug"), primary_key=True)
    day = db.Column(db.Date, primary_key=True)
    division = db.Column(db.String(40), nullable=False)
    position = db.Column(db.Integer, nullable=False)
    __table_args__ = (
        UniqueConstraint("division", "day", "position"),
        CheckConstraint("position > 0"),
    )


class Event(db.Model):
    slug = db.Column(db.String(64), primary_key=True)
    title = db.Column(db.String(90), nullable=False)
    city = db.Column(db.String(60), nullable=False)
    day = db.Column(db.Date, nullable=False, index=True)
    promotion = db.Column(db.String(30), nullable=False)


class Fight(db.Model):
    slug = db.Column(db.String(90), primary_key=True)
    event = db.Column(db.ForeignKey("event.slug"), nullable=False, index=True)
    red = db.Column(db.ForeignKey("fighter.slug"), nullable=False, index=True)
    blue = db.Column(db.ForeignKey("fighter.slug"), nullable=False, index=True)
    result = db.Column(db.String(12), nullable=False)
    method = db.Column(db.String(40), nullable=False)
    __table_args__ = (
        CheckConstraint("red <> blue"),
        CheckConstraint("result IN ('red','blue','draw','nc','scheduled')"),
    )


class Round(db.Model):
    fight = db.Column(db.ForeignKey("fight.slug"), primary_key=True)
    number = db.Column(db.Integer, primary_key=True)
    corner = db.Column(db.String(4), primary_key=True)
    seconds = db.Column(db.Integer, nullable=False)
    landed = db.Column(db.Integer, nullable=False)
    attempted = db.Column(db.Integer, nullable=False)
    takedowns = db.Column(db.Integer, nullable=False)
    shots = db.Column(db.Integer, nullable=False)
    __table_args__ = (
        CheckConstraint("number > 0 AND seconds BETWEEN 1 AND 300"),
        CheckConstraint("corner IN ('red','blue')"),
        CheckConstraint("landed >= 0 AND attempted >= landed"),
        CheckConstraint("takedowns >= 0 AND shots >= takedowns"),
    )


class User(UserMixin, db.Model):
    __tablename__ = "account"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(32), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    admin = db.Column(db.Boolean, nullable=False, default=False)


class Favorite(db.Model):
    account = db.Column(db.ForeignKey("account.id"), primary_key=True)
    fighter = db.Column(
        db.ForeignKey("fighter.slug", ondelete="CASCADE"), primary_key=True
    )
