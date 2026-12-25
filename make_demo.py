"""Adds 150 made-up volunteers so there is something to match. Run once. Never commit real people's details."""
import csv
import random
from datetime import date, timedelta

import db

random.seed(7)
with open("data/areas.csv", encoding="utf-8") as f:
    AREAS = list(csv.DictReader(f))
GROUPS = ["O+", "B+", "A+", "AB+", "O-", "B-", "A-", "AB-"]

if any(v["name"].startswith("Demo Volunteer") for v in db.volunteers()):
    raise SystemExit("Demo volunteers are already there.")
for i in range(1, 151):
    a = random.choice(AREAS)
    gave = random.random() < 0.7
    db.add_volunteer(
        name=f"Demo Volunteer {i:03}", sex=random.choice("MF"), age=random.randint(18, 65),
        weight_kg=random.randint(42, 90), blood_group=random.choices(GROUPS, [34, 30, 20, 6, 4, 3, 2, 1])[0],
        last_donation=(date.today() - timedelta(days=random.randint(10, 500))).isoformat() if gave else None,
        medical_ok=int(random.random() < 0.9), area=a["name"], lat=float(a["lat"]), lon=float(a["lon"]),
        language=random.choice(["ta-IN", "hi-IN", "en-IN"]))
print("Added 150 demo volunteers.")
