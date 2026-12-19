from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = "account"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(32), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    admin = db.Column(db.Boolean, nullable=False, default=False)


class Favorite(db.Model):
    __tablename__ = "archive_favorite"
    account = db.Column(db.ForeignKey("account.id"), primary_key=True)
    fighter = db.Column(db.String(160), primary_key=True)

class Editorial(db.Model):
    __tablename__ = "roundbook_editorial"
    key = db.Column(db.String(200), primary_key=True)
    value = db.Column(db.JSON, nullable=False)
