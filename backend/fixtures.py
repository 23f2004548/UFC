"""Deterministic fiction. Dates and rankings belong to a frozen demo season."""

from datetime import date, timedelta
from random import Random

ROSTER = [
    ("Ari Vale", "North", "India"),
    ("Nico Cruz", "Atlas", "Mexico"),
    ("Leon Park", "", "South Korea"),
    ("Sam Reed", "Tempo", "Canada"),
    ("Eli Costa", "Rio", "Brazil"),
    ("Ren Ito", "", "Japan"),
    ("Jo Hart", "Ember", "England"),
    ("Ana Lima", "", "Brazil"),
    ("Mina Seo", "Nova", "South Korea"),
    ("Liv Ray", "", "Australia"),
    ("Ada West", "Ace", "Ireland"),
    ("Maya Das", "Sky", "India"),
]


def season():
    rng = Random(41)
    fighters, rankings, events, fights, rounds = [], [], [], [], []
    for i, (name, nickname, country) in enumerate(ROSTER):
        slug = name.lower().replace(" ", "-")
        division = "Lightweight" if i < 6 else "Flyweight"
        fighters.append(
            dict(
                slug=slug,
                name=name,
                nickname=nickname,
                country=country,
                division=division,
                stance="Southpaw" if i % 3 == 1 else "Orthodox",
            )
        )
        for day, shift in [("2026-09-01", 1), ("2026-12-15", 0)]:
            rankings.append(
                dict(
                    fighter=slug,
                    day=day,
                    division=division,
                    position=(i + shift) % 6 + 1,
                )
            )
    for n in range(17):
        upcoming = n >= 15
        promotion = "Regional" if n < 4 else "UFC"
        code = f"card-{n+1}"
        events.append(
            dict(
                slug=code,
                title=f"{promotion} Fight Night {n+1}",
                city=["London", "São Paulo", "Tokyo", "Mumbai", "Toronto", "Sydney"][
                    n % 6
                ],
                day=(date(2026, 12, 12) + timedelta(days=84 * (n - 14))).isoformat(),
                promotion=promotion,
            )
        )
        for base in (0, 6):
            order = [base] + [base + 1 + (n + j) % 5 for j in range(5)]
            for i in range(3):
                a, b = order[i], order[5 - i]
                slug = f"{code}-{a}"
                result = rng.choice(["red", "blue"])
                if a == 0:
                    result = {4: "blue", 7: "draw", 11: "blue"}.get(n, "red")
                elif a == 6 and n == 9:
                    result = "nc"
                method = {"nc": "No contest", "draw": "Decision"}.get(
                    result, rng.choice(["Decision", "TKO", "Submission"])
                )
                fights.append(
                    dict(
                        slug=slug,
                        event=code,
                        red=fighters[a]["slug"],
                        blue=fighters[b]["slug"],
                        result="scheduled" if upcoming else result,
                        method="" if upcoming else method,
                    )
                )
                if upcoming:
                    continue
                count = 3 if method == "Decision" else rng.randint(1, 3)
                for r in range(1, count + 1):
                    seconds = (
                        300
                        if r < count or method == "Decision"
                        else rng.randint(60, 295)
                    )
                    for corner in ("red", "blue"):
                        attempts = int(rng.uniform(4, 12) * seconds / 60)
                        shots = rng.randrange(5)
                        rounds.append(
                            dict(
                                fight=slug,
                                number=r,
                                corner=corner,
                                seconds=seconds,
                                attempted=attempts,
                                landed=int(attempts * rng.uniform(0.2, 0.7)),
                                shots=shots,
                                takedowns=rng.randint(0, shots),
                            )
                        )
    return dict(
        fighters=fighters,
        rankings=rankings,
        events=events,
        fights=fights,
        rounds=rounds,
    )
