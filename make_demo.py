"""Adds 150 made-up volunteers so there is something to match. Run once. Never commit real people's details."""
import csv
import random
from datetime import timedelta

import db
from rules import india_today
from texts import LANGUAGES

GROUPS = ["O+", "B+", "A+", "AB+", "O-", "B-", "A-", "AB-"]


def add_demo_volunteers():
    """Returns False if they are already there."""
    if any(v["name"].startswith("Demo Volunteer") for v in db.volunteers()):
        return False
    with open("data/areas.csv", encoding="utf-8") as f:
        areas = list(csv.DictReader(f))
    pick = random.Random(7)
    for i in range(1, 151):
        a = pick.choice(areas)
        gave = pick.random() < 0.7
        db.add_volunteer(
            name=f"Demo Volunteer {i:03}", sex=pick.choice("MF"), age=pick.randint(18, 65),
            weight_kg=pick.randint(42, 90), blood_group=pick.choices(GROUPS, [34, 30, 20, 6, 4, 3, 2, 1])[0],
            last_donation=(india_today() - timedelta(days=pick.randint(10, 500))).isoformat() if gave else None,
            medical_ok=int(pick.random() < 0.9), area=a["name"], lat=float(a["lat"]), lon=float(a["lon"]),
            language=pick.choice(list(LANGUAGES)), status="on", checked_in=india_today().isoformat())
    return True


if __name__ == "__main__":
    print("Added 150 demo volunteers." if add_demo_volunteers() else "Demo volunteers are already there.")
