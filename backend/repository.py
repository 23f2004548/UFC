"""Ordered database reads used by the season service."""

from models import db, Fighter, Event, Ranking, Fight, Round


def fighters():
    return db.session.scalars(db.select(Fighter).order_by(Fighter.name))


def rankings():
    return db.session.scalars(db.select(Ranking).order_by(Ranking.day.desc()))


def events():
    return db.session.scalars(db.select(Event).order_by(Event.day.desc(), Event.slug))


def rounds():
    return db.session.scalars(db.select(Round).order_by(Round.number))


def fights():
    query = (
        db.select(Fight)
        .join(Event, Fight.event == Event.slug)
        .order_by(Event.day.desc(), Fight.slug)
    )
    return db.session.scalars(query)
