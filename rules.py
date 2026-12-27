"""Who gets an alert. Plain Python, no AI, so every decision can be explained and tested.

Based on India's NBTC 2017 donor guidelines, used only as a first filter.
The blood bank always makes the final decision after its own checks.
"""
import math
from datetime import date, datetime, timedelta, timezone

GAP_DAYS = {"M": 90, "F": 120}      # days since the last donation; anything else uses 120
RINGS_KM = [5, 10, 25]              # nearest ring is alerted first
LIMITS = {                          # component: (minimum weight in kg, maximum age)
    "whole_blood": (45, 65),
    "red_cells": (45, 65),
    "platelets": (50, 60),
}


def india_today() -> date:
    """The date in India. Servers often run on UTC, where it is still yesterday until 5:30 in the morning."""
    return datetime.now(timezone(timedelta(hours=5, minutes=30))).date()


def find_place(places, request):
    """The hospital if it is in our list, otherwise the middle of the area the family named."""
    return next((p for p in places if p["name"] == request["hospital"]), None) or next(
        p for p in places if p["name"] == request["area"])


def can_match(donor: str, patient: str, component: str) -> bool:
    """Whole blood and platelets: same group only. Red cells: standard ABO/Rh compatibility."""
    if component != "red_cells":
        return donor == patient

    def antigens(group):
        return set(group[:-1].replace("O", "")) | ({"+"} if group.endswith("+") else set())
    return antigens(donor) <= antigens(patient)


def distance_km(lat1, lon1, lat2, lon2) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = (math.sin((p2 - p1) / 2) ** 2
         + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 6371 * 2 * math.asin(math.sqrt(a))


def why_not(v: dict, patient_group: str, component: str, today: date):
    """None if this volunteer may be alerted, otherwise (reason, number), shown in texts.py as why_<reason>."""
    if component not in LIMITS:
        return ("blood_bank", 0)
    min_weight, max_age = LIMITS[component]
    if v["status"] != "on":
        return ("pending" if v["status"] == "pending" else "paused", 0)
    if not v["medical_ok"]:
        return ("medical", 0)
    if not can_match(v["blood_group"], patient_group, component):
        return ("group", 0)
    if not 18 <= v["age"] <= max_age:
        return ("age", max_age)
    if v["age"] > 60 and not v["last_donation"]:
        return ("first60", 0)
    if v["weight_kg"] < min_weight:
        return ("weight", min_weight)
    free = next_date(v)
    if free and today < free:
        return ("recent", GAP_DAYS.get(v["sex"], 120))
    return None


def next_date(v: dict):
    """The first day this volunteer may be alerted again, or None if they have never donated."""
    if not v["last_donation"]:
        return None
    return date.fromisoformat(v["last_donation"]) + timedelta(days=GAP_DAYS.get(v["sex"], 120))


def ring(km: float):
    """0 for the nearest ring, 1 for the next, None if too far away."""
    return next((i for i, limit in enumerate(RINGS_KM) if km <= limit), None)


def plan(volunteers, request, place, today=None):
    """Return (ranked, skipped). Order: nearest ring, then same blood group, then distance.
    Volunteers must be free to donate on the day the blood is needed, which may be later than today."""
    today = today or india_today()
    if request.get("needed"):
        today = max(today, date.fromisoformat(request["needed"]))
    ranked, skipped = [], []
    for v in volunteers:
        km = distance_km(v["lat"], v["lon"], float(place["lat"]), float(place["lon"]))
        reason = why_not(v, request["blood_group"], request["component"], today)
        if reason is None and ring(km) is None:
            reason = ("far", RINGS_KM[-1])
        if reason:
            skipped.append({**v, "km": round(km, 1), "reason": reason})
        else:
            ranked.append({**v, "km": round(km, 1), "ring": ring(km)})
    ranked.sort(key=lambda v: (v["ring"], v["blood_group"] != request["blood_group"], v["km"]))
    return ranked, skipped


def next_wave(ranked, already_alerted: set, units: int):
    """The next people to alert: only the nearest ring with anyone left, up to 5 per unit."""
    left = [v for v in ranked if v["id"] not in already_alerted]
    return [v for v in left if v["ring"] == left[0]["ring"]][: units * 5] if left else []
