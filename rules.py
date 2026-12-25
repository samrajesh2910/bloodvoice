"""Who gets an alert. Plain Python, no AI, so every decision can be explained and tested.

Based on India's NBTC 2017 donor guidelines, used only as a first filter.
The blood bank always makes the final decision after its own checks.
"""
import math
from datetime import date

GAP_DAYS = {"M": 90, "F": 120}      # days since the last donation; anything else uses 120
RINGS_KM = [5, 10, 25]              # nearest ring is alerted first
LIMITS = {                          # component: (minimum weight in kg, maximum age)
    "whole_blood": (45, 65),
    "red_cells": (45, 65),
    "platelets": (50, 60),
}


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
    """None if this volunteer may be alerted, otherwise the reason they are skipped."""
    if component not in LIMITS:
        return "component needs the blood bank"
    min_weight, max_age = LIMITS[component]
    if not v["active"]:
        return "alerts paused"
    if not v["medical_ok"]:
        return "medical check needed"
    if not can_match(v["blood_group"], patient_group, component):
        return "blood group does not match"
    if not 18 <= v["age"] <= max_age:
        return f"age outside 18-{max_age}"
    if v["age"] > 60 and not v["last_donation"]:
        return "first-time donor over 60"
    if v["weight_kg"] < min_weight:
        return f"weight under {min_weight} kg"
    if v["last_donation"]:
        days = (today - date.fromisoformat(v["last_donation"])).days
        gap = GAP_DAYS.get(v["sex"], 120)
        if days < gap:
            return f"donated in the last {gap} days"
    return None


def ring(km: float):
    """0 for the nearest ring, 1 for the next, None if too far away."""
    return next((i for i, limit in enumerate(RINGS_KM) if km <= limit), None)


def plan(volunteers, request, place, today=None):
    """Return (ranked, skipped). Order: nearest ring, then same blood group, then distance."""
    today = today or date.today()
    ranked, skipped = [], []
    for v in volunteers:
        km = distance_km(v["lat"], v["lon"], float(place["lat"]), float(place["lon"]))
        reason = why_not(v, request["blood_group"], request["component"], today)
        if reason is None and ring(km) is None:
            reason = f"more than {RINGS_KM[-1]} km away"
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
