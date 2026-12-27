"""Does the real Sarvam 105B keep to what people say? Run: python detail_check.py   (about 30 short calls)
The sentences are made up.

A plain "yes" must never bring any details, and a blood group must never be wrong. Not finding a detail is
safe: the app simply asks."""
import csv

import sarvam_api
from extract import KEYS, read_day, settle
from sarvam_api import extract_request, get_client
from talk import SAY


def load(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


HOSPITALS, AREAS = load("data/hospitals.csv"), load("data/areas.csv")
SAID = [  # what the app asked last, what the person said, and the details really in it
    ("", "I need A positive, 3 units at demo hospital.", dict(blood_group="A+", units=3)),
    ("", "We need a A+Ve blood 2 units, at Miot hospital by today",
     dict(blood_group="A+", units=2, hospital="miot", needed="today")),
    ("", "O negative platelets, 4 units, Demo South, tomorrow",
     dict(blood_group="O-", units=4, component="platelets", hospital="demo south hospital", needed="tomorrow")),
    ("", "அப்பாவுக்கு ஓ பாசிட்டிவ் இரத்தம் இரண்டு யூனிட் வேணும், டெமோ சிட்டி ஹாஸ்பிடல், நாளைக்கு",
     dict(blood_group="O+", units=2, hospital="demo city hospital", needed="tomorrow")),
    ("", "मुझे बी नेगेटिव खून के तीन यूनिट चाहिए, डेमो नॉर्थ हॉस्पिटल में, आज",
     dict(blood_group="B-", units=3, hospital="demo north hospital", needed="today")),
    ("", "Hello, can you help me?", {}),
    ("", "I need O blood", {}), ("", "2 units of B positive whole blood", dict(units=2, blood_group="B+", component="whole_blood")),
    ("units", "one minute please", {}), ("units", "two", dict(units=2)), ("units", "ரெண்டு", dict(units=2)), ("units", "तीन", dict(units=3)),
    ("blood_group", "AB negative", dict(blood_group="AB-")), ("component", "platelets", dict(component="platelets")),
    ("hospital", "Apollo Hospital", dict(hospital="apollo")), ("hospital", "I don't know", {}),
    ("area", "Porur", dict(area="Porur")), ("area", "அடையாறு", dict(area="Adyar")),
    ("needed", "today itself", dict(needed="today")), ("needed", "surgery is on 5th January", dict(needed="5 january")),
    ("needed", "நாளைக்கு", dict(needed="tomorrow")), ("needed", "तीन दिन बाद", dict(needed="in 3 days")),
    ("confirm", "Yes.", {}), ("confirm", "ஆமா", {}), ("confirm", "हाँ", {}), ("confirm", "yes that's right", {}),
    ("confirm", "change it to 2 units", dict(units=2)), ("confirm", "இல்ல, பி பாசிட்டிவ்", dict(blood_group="B+")),
]


def same(key, got, expected):
    if key == "needed":
        return got == read_day(expected)
    if key == "hospital":
        return bool(got) and expected in got.lower()
    return got == expected


if __name__ == "__main__":
    answers, check = [], sarvam_api.parse_reply
    sarvam_api.parse_reply = lambda content, *rest: answers.append(content) or check(content, *rest)
    client, good, missed, made_up, group = get_client(), 0, 0, 0, 0
    for asked, said, expected in SAID:
        question = "" if asked in ("", "confirm") else SAY["en-IN"][asked]
        raw = extract_request(client, said, question, [h["name"] for h in HOSPITALS], [a["name"] for a in AREAS],
                              asked if question else None)
        found, _ = settle(raw, HOSPITALS, AREAS)
        problems = []
        for key in KEYS:
            if key == "area" and (asked != "area" or found["hospital"]):
                continue  # filled in from the hospital
            got, want = found[key], expected.get(key)
            if want and not got:
                missed += 1
                problems.append(f"missed {key}")
            elif got and not (want and same(key, got, want)):
                made_up += 1
                group += key == "blood_group"
                problems.append(f"WRONG {key}: {got}")
        good += not problems
        print(f"{'ok  ' if not problems else 'LOOK'} {said[:60]:<62} {'; '.join(problems)}")
        if problems:
            print("     The model said:", " ".join((answers[-1] or "nothing").split())[:400])
    print(f"\n{good} of {len(SAID)} fully right. Missed, so the app asks: {missed}. Wrong or made up: {made_up}, "
          f"of which blood groups: {group}. The last two should be 0.")
