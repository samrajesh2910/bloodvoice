from datetime import date, timedelta

import pytest

import db
import push
from extract import BLOOD_GROUPS, COMPONENTS, missing_fields, parse_reply, reply_text
from rules import can_match, next_wave, plan, why_not
from texts import COMPONENT, T

TODAY = date.today()
PLACE = {"name": "H", "lat": 13.0, "lon": 80.2}
RED_CELLS = {  # patient -> donors they can receive red cells from
    "O-": {"O-"}, "O+": {"O-", "O+"}, "A-": {"O-", "A-"}, "A+": {"O-", "O+", "A-", "A+"},
    "B-": {"O-", "B-"}, "B+": {"O-", "O+", "B-", "B+"},
    "AB-": {"O-", "A-", "B-", "AB-"}, "AB+": set(BLOOD_GROUPS)}


def person(**kw):
    return {"id": 1, "name": "x", "sex": "M", "age": 30, "weight_kg": 60, "blood_group": "O+", "last_donation": None,
            "medical_ok": 1, "active": 1, "lat": 13.0, "lon": 80.2, "language": "en-IN", "topic": None, "area": "A", **kw}


def ago(days):
    return (TODAY - timedelta(days=days)).isoformat()


@pytest.mark.parametrize("patient", BLOOD_GROUPS)
def test_blood_groups(patient):
    assert {d for d in BLOOD_GROUPS if can_match(d, patient, "red_cells")} == RED_CELLS[patient]
    for c in ("whole_blood", "platelets"):
        assert {d for d in BLOOD_GROUPS if can_match(d, patient, c)} == {patient}


@pytest.mark.parametrize("component", ["whole_blood", "platelets"])
@pytest.mark.parametrize("sex,days,ok", [("M", 89, False), ("M", 90, True), ("F", 119, False),
                                         ("F", 120, True), ("O", 119, False), ("O", 120, True)])
def test_no_alert_after_recent_donation(sex, days, ok, component):
    assert (why_not(person(sex=sex, last_donation=ago(days)), "O+", component, TODAY) is None) == ok


@pytest.mark.parametrize("change,component,ok", [
    ({"weight_kg": 44}, "whole_blood", False), ({"weight_kg": 45}, "whole_blood", True),
    ({"weight_kg": 49}, "platelets", False), ({"weight_kg": 50}, "platelets", True),
    ({"age": 17}, "whole_blood", False), ({"age": 65, "last_donation": ago(400)}, "whole_blood", True),
    ({"age": 61}, "whole_blood", False), ({"age": 61, "last_donation": ago(400)}, "platelets", False),
    ({"medical_ok": 0}, "whole_blood", False), ({"active": 0}, "whole_blood", False), ({}, "plasma", False)])
def test_limits(change, component, ok):
    assert (why_not(person(**change), "O+", component, TODAY) is None) == ok


def test_location_priority():
    req = {"blood_group": "O+", "component": "red_cells"}
    people = [person(id=1, lat=13.08), person(id=2, blood_group="O-", lat=13.01), person(id=3, lat=13.03),
              person(id=4, lat=13.5)]
    ranked, skipped = plan(people, req, PLACE, TODAY)
    assert [v["id"] for v in ranked] == [3, 2, 1]  # near ring first, same group first inside it
    assert "km away" in skipped[0]["reason"]
    assert [v["id"] for v in next_wave(ranked, set(), 1)] == [3, 2]
    assert [v["id"] for v in next_wave(ranked, {2, 3}, 1)] == [1]
    assert next_wave(ranked, {1, 2, 3}, 1) == []


def test_full_cycle(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("PUSH_MODE", "simulate")
    row = {k: v for k, v in person().items() if k != "id"}
    db.add_volunteer(**row)
    db.add_volunteer(**{**row, "last_donation": ago(20)})
    rid = db.add_request("O+", 1, "whole_blood", "H")
    assert push.send_wave(rid, [PLACE]) == 1 and push.send_wave(rid, [PLACE]) == 0  # never twice
    db.mark_donated(db.alerts(rid)[0])
    assert db.get_request(rid)["status"] == "closed"
    assert push.send_wave(db.add_request("O+", 1, "whole_blood", "H"), [PLACE]) == 0  # just donated


def test_real_push_has_no_names(monkeypatch):
    sent = {}

    class Ok:
        def raise_for_status(self): pass
    monkeypatch.setenv("PUSH_MODE", "ntfy")
    monkeypatch.setattr(push.httpx, "post", lambda url, **kw: sent.update(kw["json"]) or Ok())
    v = person(name="Secret Name", topic="abc", language="ta-IN")
    req = {"blood_group": "O+", "component": "platelets", "hospital": "H"}
    assert push.deliver(v, req, 2.1, "tok") == "sent"
    assert "Secret" not in str(sent) and sent["actions"][0]["url"].endswith("/?r=tok")


def test_every_text_exists_in_three_languages():
    assert T["en-IN"].keys() == T["ta-IN"].keys() == T["hi-IN"].keys()
    assert all(set(COMPONENT[lang]) == set(COMPONENTS) for lang in T)


def test_bad_ai_output_is_asked_again():
    for bad in (None, "", "sorry", "{broken}", '{"blood_group":"O","units":0}'):
        assert missing_fields(parse_reply(bad)) == ["blood_group", "units", "component", "hospital"]
    good = parse_reply('```json\n{"blood_group":"o +","units":"2","component":"platelets","hospital":"H"}\n```')
    for lang in T:
        assert COMPONENT[lang]["platelets"] in reply_text(good, lang)
