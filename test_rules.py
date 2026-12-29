from datetime import date, timedelta

import pytest

import db
import push
import updates
from rules import india_today
from extract import BLOOD_GROUPS, COMPONENTS, SLIP_SCHEMA, clean, merge, missing_fields, parse_reply
from rules import can_match, next_wave, plan, why_not
from talk import SAY, reply, written_in
from texts import COMPONENT, T

TODAY = india_today()
PLACE = {"name": "H", "lat": 13.0, "lon": 80.2}
RED_CELLS = {  # patient -> donors they can receive red cells from
    "O-": {"O-"}, "O+": {"O-", "O+"}, "A-": {"O-", "A-"}, "A+": {"O-", "O+", "A-", "A+"},
    "B-": {"O-", "B-"}, "B+": {"O-", "O+", "B-", "B+"},
    "AB-": {"O-", "A-", "B-", "AB-"}, "AB+": set(BLOOD_GROUPS)}


def person(**kw):
    return {"id": 1, "name": "x", "sex": "M", "age": 30, "weight_kg": 60, "blood_group": "O+", "last_donation": None,
            "medical_ok": 1, "status": "on", "checked_in": TODAY.isoformat(), "lat": 13.0, "lon": 80.2, "language": "en-IN", "topic": None, "area": "A", **kw}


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
    ({"medical_ok": 0}, "whole_blood", False), ({"status": "off"}, "whole_blood", False), ({"status": "pending"}, "whole_blood", False), ({}, "plasma", False)])
def test_limits(change, component, ok):
    assert (why_not(person(**change), "O+", component, TODAY) is None) == ok


def test_location_priority():
    req = {"blood_group": "O+", "component": "red_cells"}
    people = [person(id=1, lat=13.08), person(id=2, blood_group="O-", lat=13.01), person(id=3, lat=13.03),
              person(id=4, lat=13.5)]
    ranked, skipped = plan(people, req, PLACE, TODAY)
    assert [v["id"] for v in ranked] == [3, 2, 1]  # near ring first, same group first inside it
    assert skipped[0]["reason"] == ("far", 25)
    assert [v["id"] for v in next_wave(ranked, set(), 1)] == [3, 2]
    assert [v["id"] for v in next_wave(ranked, {2, 3}, 1)] == [1]
    assert next_wave(ranked, {1, 2, 3}, 1) == []


@pytest.fixture
def store(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("PUSH_MODE", "simulate")

    def add(**kw):
        row = {k: v for k, v in person(**kw).items() if k != "id"}
        return db.one("volunteers", "id", db.add_volunteer(**row))
    return add


def kinds(volunteer_id=None):
    return [m["kind"] for m in db.run("SELECT * FROM messages") if m["volunteer_id"] == volunteer_id]


def test_no_alert_until_accepted(store):
    v = store(status="pending")
    rid = db.add_request("O+", 1, "whole_blood", "H")
    assert push.send_wave(rid, [PLACE]) == 0
    updates.accept(v)
    assert push.send_wave(rid, [PLACE]) == 1 and push.send_wave(rid, [PLACE]) == 0  # never twice


def test_donation_closes_request_and_tells_everyone(store):
    a, b, c = store(), store(), store()
    rid = db.add_request("O+", 1, "whole_blood", "H")
    assert push.send_wave(rid, [PLACE]) == 3
    alert = {x["volunteer_id"]: x for x in db.alerts(rid)}
    assert updates.say_yes(alert[a["id"]])
    assert not updates.say_yes(alert[b["id"]])  # one unit needed and someone is coming
    updates.say_no(alert[c["id"]])
    updates.donated(alert[a["id"]])
    updates.donated(alert[a["id"]])  # tapping twice changes nothing
    assert db.get_request(rid)["status"] == "closed"
    assert kinds(a["id"]) == ["alert", "donor care", "request met"]
    assert kinds(b["id"]) == ["alert", "request met"]
    assert kinds(c["id"]) == ["alert"]  # said no, so left in peace
    assert kinds() == ["requester update", "requester update"]  # someone is coming, then complete
    assert push.send_wave(db.add_request("O+", 1, "whole_blood", "H"), [PLACE]) == 2  # a has just donated


def test_partial_then_family_closes_then_reopens(store):
    a, b = store(), store()
    rid = db.add_request("O+", 2, "whole_blood", "H")
    push.send_wave(rid, [PLACE])
    first, second = db.alerts(rid)
    updates.say_yes(first), updates.say_yes(second)
    updates.donated(first)
    assert db.get_request(rid)["status"] == "open"
    updates.close(db.get_request(rid))
    assert kinds(second["volunteer_id"])[-1] == "request met"
    updates.reopen(db.get_request(rid), 1)
    r = db.get_request(rid)
    assert (r["status"], r["units"], db.counts(rid)) == ("open", 2, (2, 0, 1))


def test_care_messages_for_a_week(store):
    v = store()
    rid = db.add_request("O+", 1, "whole_blood", "H")
    push.send_wave(rid, [PLACE])
    updates.donated(db.alerts(rid)[0], TODAY)
    sent = [d for d in range(0, 12) if updates.run_due(TODAY + timedelta(days=d))]
    assert sent == [1, 3, 7]
    assert kinds(v["id"]).count("donor care") == 4


def test_check_in_and_pause(store):
    v = store()

    def status():
        return db.one("volunteers", "id", v["id"])["status"]
    assert updates.run_due(TODAY + timedelta(days=89)) == 0
    assert updates.run_due(TODAY + timedelta(days=90)) == 1
    assert updates.run_due(TODAY + timedelta(days=91)) == 0 and status() == "on"
    updates.run_due(TODAY + timedelta(days=104))
    assert status() == "off"


def test_check_in_answered_stays_on(store):
    v = store()
    updates.run_due(TODAY + timedelta(days=90))
    updates.accept(v, TODAY + timedelta(days=95))
    assert updates.run_due(TODAY + timedelta(days=120)) == 0
    assert db.one("volunteers", "id", v["id"])["status"] == "on"


def test_deletion(store):
    v = store()
    rid = db.add_request("O+", 1, "whole_blood", "H")
    push.send_wave(rid, [PLACE])
    updates.say_yes(db.alerts(rid)[0])
    db.delete_volunteer(v["id"])
    assert db.volunteers() == [] and db.counts(rid) == (1, 0, 0) and kinds(v["id"]) == []
    updates.close(db.get_request(rid), TODAY)
    updates.run_due(TODAY + timedelta(days=30))
    assert db.requests()
    updates.run_due(TODAY + timedelta(days=31))
    assert not db.requests() and not db.run("SELECT * FROM messages")


def test_real_push_has_no_names(store, monkeypatch):
    sent = []

    class Ok:
        def raise_for_status(self): pass
    monkeypatch.setenv("PUSH_MODE", "ntfy")
    monkeypatch.setattr(push.httpx, "post", lambda url, **kw: sent.append(kw["json"]) or Ok())
    store(name="Secret Name", topic="abc", language="ta-IN")
    rid = db.add_request("O+", 1, "whole_blood", "H")
    push.send_wave(rid, [PLACE])
    updates.donated(db.alerts(rid)[0])
    assert len(sent) == 4 and "Secret" not in str(sent)
    assert "/?r=" in sent[0]["actions"][0]["url"]


def test_every_text_exists_and_fits():
    import string
    for table in (T, SAY):
        assert all(table[lang].keys() == table["en-IN"].keys() for lang in table)
        for key, english in table["en-IN"].items():
            blanks = {f for _, f, _, _ in string.Formatter().parse(english) if f}
            for lang in table:
                assert {f for _, f, _, _ in string.Formatter().parse(table[lang][key]) if f} == blanks, (lang, key)
    assert all(set(COMPONENT[lang]) == set(COMPONENTS) for lang in T)


def test_conversation():
    empty = parse_reply(None)
    for bad in ("", "sorry", "{broken}", '{"blood_group":"O","units":0}'):
        assert missing_fields(parse_reply(bad)) == ["blood_group", "units", "component", "hospital", "area", "needed"]
    r = merge(empty, parse_reply('{"blood_group":"o +","component":"whole_blood"}'))
    assert reply(r, "en-IN")[1] == "units"
    r = merge(r, parse_reply('{"units":"1"}'))
    assert r["blood_group"] == "O+" and reply(r, "en-IN", first=False)[1] == "hospital"
    r = merge(r, parse_reply('{"hospital":"MIOT Hospital","blood_group":"O-"}'))  # a correction
    assert reply(r, "en-IN")[1] == "area"
    r = merge(r, parse_reply('{"hospital":"Demo City Hospital","area":"T Nagar"}'))
    assert reply(r, "en-IN")[1] == "needed"
    r = merge(r, parse_reply('{"needed":"today"}'))
    for lang in T:
        words, asking = reply(r, lang, first=False)
        assert asking is None and SAY[lang]["-"] in words and "Demo City Hospital" in words
    assert "1 unit of O negative whole blood at Demo City Hospital, T Nagar, today." in reply(r, "en-IN")[0]


@pytest.mark.parametrize("written,group", [("B +ve", "B+"), ("O Positive", "O+"), ("AB Rh Negative", "AB-"), ("A1", None),
                                           ("a-ve", "A-"), ("0+", "O+"), ("O", None), ("B−", "B-"), (None, None)])
def test_blood_group_as_written_on_slips(written, group):
    assert clean({"blood_group": written})["blood_group"] == group


def test_slip():
    assert set(SLIP_SCHEMA["properties"]) == {"blood_group", "units", "component", "hospital", "needed", "other_date"}  # no personal details
    r = clean({"blood_group": "B +ve", "units": 2.0, "component": "red_cells", "hospital": "H", "area": "Porur", "needed": "today"})
    words, asking = reply(r, "en-IN", slip=True)
    assert asking is None and "I've read the slip." in words and "check these details against your slip" in words
    assert reply(clean({}), "en-IN", heard_nothing=True, slip=True)[1] == "blood_group"


def test_every_reason_has_words():
    import re
    from pathlib import Path
    reasons = set(re.findall(r'\("([a-z0-9_]+)", ', Path("rules.py").read_text())) | {"pending", "paused"}
    assert all(f"why_{r}" in T["en-IN"] for r in reasons - {"whole_blood"})


def test_language_files_are_checked():
    from make_languages import good, sentences
    assert good("Go to {hospital}.", "{hospital} కి వెళ్ళండి.", "te-IN")
    assert not good("Go to {hospital}.", "ఆసుపత్రికి వెళ్ళండి.", "te-IN")  # lost the hospital
    assert not good("Go home.", "Go home.", "te-IN")  # not translated
    assert not good("- a\n- b", "- అ", "te-IN")  # lost a line
    assert sentences("en-IN").keys() == sentences("ta-IN").keys() == sentences("hi-IN").keys()


def test_translations_are_never_swapped():
    from make_languages import pick
    assert pick({"1": "అవును", "2": "కాదు"}, 2, "No", "te-IN", alone=False) == "కాదు"
    assert pick({"1": {"en": "Yes", "te": "అవును"}}, 1, "Yes", "te-IN", alone=False) == "అవును"
    assert pick({"2": "కాదు"}, 1, "Yes", "te-IN", alone=False) is None
    assert pick({"te": "అవును"}, 1, "Yes", "te-IN", alone=True) == "అవును"


def test_demo_always_alerts_a_real_sign_up(store, monkeypatch):
    for _ in range(6):
        store(topic=None)  # made-up volunteers, all nearer
    real = store(topic="real", lat=13.07)
    monkeypatch.setenv("DEMO_DATA", "1")
    rid = db.add_request("O+", 1, "whole_blood", "H")
    assert push.send_wave(rid, [PLACE]) == 6
    assert real["id"] in {a["volunteer_id"] for a in db.alerts(rid)}


def test_yes_must_be_clear():
    from types import SimpleNamespace as N

    from sarvam_api import yes_or_no

    def ask(chance):
        client = N(decisions=N(create=lambda **k: N(answers={"yes": N(noul=chance)})))
        return yes_or_no(client, "Is that right?", "yes", "agrees", "disagrees")
    assert ask(0.95) is True and ask(0.05) is False
    assert ask(0.6) is None  # not sure: ask again, alert nobody
    assert yes_or_no(N(), "Is that right?", "yes", "agrees", "disagrees") is None  # no connection


def test_browser_scripts_are_not_dropped():
    """Streamlit silently removes a script that contains anything like an HTML tag."""
    import re

    import sound
    for page in (sound.WELCOME, sound.LISTEN):
        script = re.search(r"<script>(.*)</script>", page, re.S)[1]
        assert not re.search(r"<[/\w!]", script)


def test_hospital_names_as_people_say_them():
    from extract import match_name
    names = ["Demo City Hospital", "Demo North Hospital", "Demo South Hospital"]
    for said in ("Demo South Hospital", "Demo South", "demo south hospital", "South", "south hospital", "Demo Sowth Hospitals"):
        assert match_name(said, names) == "Demo South Hospital", said
    for said in ("Apollo", "Demo Hospital", "Demo", "hospital", "", None):
        assert match_name(said, names) is None, said


LISTED = [{"name": n, "area": a} for n, a in (("Demo City Hospital", "T Nagar"), ("Demo North Hospital", "Perambur"),
                                              ("Demo South Hospital", "Velachery"))]
AREAS = [{"name": n} for n in ("Adyar", "Anna Nagar", "Porur", "T Nagar")]


def test_yes_can_never_change_the_details():
    """Found by a friend on 27 December: "Yes" turned 3 units of A+ into 1 unit of O-."""
    import json
    names = [h["name"] for h in LISTED]
    made_up = {"blood_group": "O-", "units": 1, "component": "red_cells", "hospital": "Demo City Hospital", "needed": "today"}
    proofs = ({}, None, {"blood_group": "O negative", "units": "1 unit", "hospital": "Demo City"}, dict.fromkeys(made_up, "Yes"),
              {"blood_group": "Yes."})
    for said in ("Yes.", "yes please", "ஆமா", "हाँ", "சரி", "okay go ahead"):
        for words in proofs:
            assert not any(parse_reply(json.dumps({**made_up, "words": words}), said, names).values()), (said, words)


@pytest.mark.parametrize("said,answer,expected", [
    ("I need A positive, 3 units at demo hospital.",
     {"blood_group": "A+", "units": 3, "component": "whole_blood", "hospital": "Demo City Hospital",
      "words": {"blood_group": "A positive", "units": "3 units", "hospital": "demo hospital"}},
     {"blood_group": "A+", "units": 3, "hospital": "demo hospital"}),
    ("We need a A+Ve blood 2 units, at Miot hospital by today",
     {"blood_group": "A+", "units": 2, "component": "whole_blood", "hospital": "MIOT Hospital", "needed": "today",
      "words": {"blood_group": "A+Ve", "units": "2 units", "component": "blood", "hospital": "Miot hospital", "needed": "today"}},
     {"blood_group": "A+", "units": 2, "hospital": "MIOT Hospital", "needed": TODAY.isoformat()}),
    ("ஓ பாசிட்டிவ் இரத்தம் இரண்டு யூனிட்", {"blood_group": "O+", "units": 2, "component": "whole_blood",
     "words": {"blood_group": "ஓ பாசிட்டிவ்", "units": "இரண்டு யூனிட்", "component": "இரத்தம்"}},
     {"blood_group": "O+", "units": 2}),  # plain "blood" may mean red cells, so the app asks
    ("two", {"units": 2, "words": {"units": "two"}}, {"units": 2}),
    ("O group", {"blood_group": "O+", "words": {"blood_group": "O group"}}, {}),  # the sign was not said
    ("O negative", {"blood_group": "O+", "words": {"blood_group": "O negative"}}, {}),
    ("make it 3 units", {"units": 4, "words": {"units": "3 units"}}, {})])
def test_only_what_was_said_is_kept(said, answer, expected):
    import json
    found = parse_reply(json.dumps(answer), said, [h["name"] for h in LISTED])
    assert {k: v for k, v in found.items() if v} == expected


def test_any_hospital_with_its_area():
    from extract import settle
    empty = clean({})

    def look(hospital, area=None):
        r, unclear = settle({**empty, "hospital": hospital, "area": area}, LISTED, AREAS)
        return r["hospital"], r["area"], unclear
    assert look("demo south", "Porur") == ("Demo South Hospital", "Velachery", None)
    assert look("Demo Hospital") == (None, None, "hospital")
    assert look("MIOT Hospital") == ("MIOT Hospital", None, None)
    assert look("MIOT Hospital", "porur") == ("MIOT Hospital", "Porur", None)
    assert look("MIOT Hospital", "Mars") == ("MIOT Hospital", None, "area")
    assert look("MIOT Hospital", "Nagar") == ("MIOT Hospital", None, "area")
    first = {**empty, "hospital": "MIOT Hospital", "area": "Porur"}
    assert merge(first, {**empty, "hospital": "Rainbow Hospital"})["area"] is None  # the area belonged to the other one
    assert clean({"hospital": "<b>City</b> [x](http://a.b) 9876543210"})["hospital"] == "b City b x (http a.b)"


@pytest.mark.parametrize("words,expected", [
    ("today", "2026-12-27"), ("Urgent", "2026-12-27"), ("tomorrow", "2026-12-28"), ("in 3 days", "2026-12-30"),
    ("friday", "2027-01-01"), ("next monday", "2026-12-28"), ("sunday", "2027-01-03"), ("30-12", "2026-12-30"),
    ("5/1", "2027-01-05"), ("30 December", "2026-12-30"), ("2nd Jan 2027", "2027-01-02"), ("2026-12-26", None),
    ("26-12-2026", None), ("31-02", None), ("soon", None), ("2028-01-01", None), (None, None)])
def test_day_needed(words, expected):
    from extract import read_day
    assert read_day(words, date(2026, 12, 27)) == expected


def test_donors_must_be_free_on_the_day_needed(store):
    from texts import day_words
    store(last_donation=ago(85))  # may donate again in 5 days
    near = {"name": "Porur", "lat": 13.0, "lon": 80.2}

    def ask(days):
        return db.add_request("O+", 1, "whole_blood", "MIOT Hospital", area="Porur",
                              needed=(TODAY + timedelta(days=days)).isoformat())
    assert push.send_wave(ask(1), [PLACE, near]) == 0
    assert push.send_wave(ask(6), [PLACE, near]) == 1
    message = db.run("SELECT * FROM messages")[0]["body"]
    assert "MIOT Hospital, Porur" in message and day_words("en-IN", ago(-6)) in message
    assert day_words("ta-IN", ago(-1)) == "நாளை" and day_words("en-IN", None) == ""


def test_demo_alerts_say_so(store, monkeypatch):
    monkeypatch.setenv("DEMO_DATA", "1")
    store(topic="real")
    push.send_wave(db.add_request("O+", 1, "whole_blood", "H"), [PLACE])
    assert db.run("SELECT * FROM messages")[0]["title"].startswith("[Demo]")


def test_database_from_an_earlier_version(tmp_path, monkeypatch):
    import sqlite3
    path = str(tmp_path / "old.db")
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE requests (id INTEGER PRIMARY KEY, token TEXT, topic TEXT, language TEXT, blood_group TEXT,"
                " units INTEGER, component TEXT, hospital TEXT, status TEXT DEFAULT 'open', closed_on TEXT)")
    con.execute("INSERT INTO requests (token, hospital) VALUES ('a', 'H')")
    con.commit(), con.close()
    monkeypatch.setenv("DB_PATH", path)
    assert db.requests()[0]["needed"] is None


@pytest.mark.parametrize("said,units", [("two", 2), ("Two.", 2), ("2 units please", 2), ("ரெண்டு", 2), ("இரண்டு யூனிட்", 2), ("तीन", 3),
                                        ("మూడు", 3), ("one minute please", None), ("ஒரு நிமிஷம்", None), ("एक मिनट", None),
                                        ("two or three", None), ("yes", None), ("50", None), ("", None)])
def test_short_answer_for_units(said, units):
    for model in ("{}", '{"units": "two", "words": {"units": "two units"}}'):  # even when the model does not help
        assert parse_reply(model, said, asked="units")["units"] == units
        assert parse_reply(model, said)["units"] in (None, units)


def test_dates_inside_a_sentence():
    from extract import read_date, read_day
    for said in ("surgery is on 5th January", "on January 5", "the 5th of January please"):
        assert read_date(said) == read_day("5-1") == parse_reply("{}", said)["needed"], said
    added_year = '{"needed": "05-01-2024", "words": {"needed": "5/1"}}'
    assert parse_reply(added_year, "we need it on 5/1")["needed"] == read_day("5-1")
    assert read_date("may be 2 units") is None and read_date("I need 2 mars") is None


def test_accuracy_scores():
    from accuracy_test import SENTENCES, score, summary
    assert score(clean({}), {}) == {}
    assert score(clean({"blood_group": "O-"}), {}) == {"blood_group": "WRONG"}  # made up
    assert score(clean({"blood_group": "O+", "units": 3, "hospital": "sunrise hospital", "needed": "today"}),
                 {"blood_group": "O+", "units": 2, "component": "red_cells", "hospital": "Sunrise Hospital", "needed": "today"}) == {
        "blood_group": "right", "units": "WRONG", "component": "missed", "hospital": "right", "needed": "right"}
    north, south = clean({"hospital": "Demo North Hospital"}), {"hospital": "Demo South Hospital"}
    assert score(north, south) == {"hospital": "WRONG"}
    for lang, asked, _, expected, _ in SENTENCES:  # the right answers must score as right
        assert set(score(clean(expected), expected).values()) <= {"right"}
    text = summary({"voice 01": {"heard": "x", "found": {"units": 3}, "score": {"blood_group": "right", "units": "WRONG"}, "tries": 2}})
    assert "0 of 1 fully right" in text and "units WRONG (read 3, should be empty)" in text and "[try 2]" in text


def test_dates_written_by_hand():
    from make_languages import BY_HAND, good
    assert all(good("on {date}", text, code) for code, text in BY_HAND.items())


@pytest.mark.parametrize("said,day", [
    ("அம்மாவுக்கு O positive whole blood 2 unit வேணும். O positive Democetal Hospital இன்னைக்கு வேணும்.", "today"),
    ("Platelets B positive 4 unit வேணும். Demo South Hospital. 3 நாளுக்கு கழிச்சு.", "in 3 days"),
    ("டெமோ சவுத் ஹாஸ்பிடல், மூணு நாள் கழிச்சு வேணும்", "in 3 days"), ("2 unit, आज चाहिए", "today"), ("तीन दिन बाद", "in 3 days"),
    ("அப்பாவை இன்னைக்கு அட்மிட் பண்ணோம், 2 யூனிட் வேணும்", None), ("he was admitted today and we need 2 units", None),
    ("today, or tomorrow", None), ("ஆமா", None), ("I last gave 3 days ago", None)])
def test_day_said_in_everyday_words(said, day):
    """The first three lines are what Saaras heard in the accuracy test on 28 December."""
    from extract import read_day
    assert parse_reply("{}", said)["needed"] == read_day(day)


def test_slip_is_read_again_when_little_is_found():
    from types import SimpleNamespace as N
    from sarvam_api import read_slip
    from pathlib import Path
    photo = Path("samples/demo_slip.png").read_bytes()

    def fake(*answers):
        seen = []
        ai = N(extract=lambda **k: seen.append(k) or N(status="completed", job_id=len(seen) - 1),
               get_results=lambda job_id: N(result=answers[job_id]))
        return N(doc_ai=ai), seen
    client, seen = fake({"units": 2}, {"units": 3, "blood_group": "O+", "component": "whole_blood"})
    found = read_slip(client, photo)
    assert (found["units"], found["blood_group"], len(seen)) == (2, "O+", 2)
    client, seen = fake({"blood_group": "A+", "component": "red_cells", "hospital": "Sunrise"})
    assert read_slip(client, photo)["units"] is None and len(seen) == 1


def test_forwarded_message():
    import json
    said = ("URGENT BLOOD REQUIRED Blood group: B -ve Need: Platelets, 2 units Patient: Test Hospital: Demo North Hospital, "
            "3rd floor Required: today Contact: 00000 00000")
    answer = {"blood_group": "B-", "units": 2, "component": "platelets", "hospital": "Demo North Hospital", "needed": "today",
              "words": {"blood_group": "B -ve", "units": "2 units", "component": "Platelets", "hospital": "Demo North Hospital", "needed": "today"}}
    assert parse_reply(json.dumps(answer), said)["blood_group"] == "B-" and parse_reply(json.dumps(answer), said)["units"] == 2


def test_a_plain_date_on_a_slip():
    from types import SimpleNamespace as N
    from pathlib import Path
    from sarvam_api import read_slip

    def read(day):
        result = {"blood_group": "O+", "units": 5, "component": "platelets", "other_date": (TODAY + timedelta(days=day)).strftime("%d-%m-%Y")}
        ai = N(extract=lambda **k: N(status="completed", job_id=1), get_results=lambda job_id: N(result=result))
        return read_slip(N(doc_ai=ai), Path("samples/demo_slip.png").read_bytes())["needed"]
    assert read(3) == ago(-3)  # in the future: it must be the day blood is needed
    assert read(0) is None and read(-1) is None  # probably the day the slip was written, so the app asks


def test_second_round_of_the_accuracy_test():
    """What was missed on 28 December: these dates, and hospital names in Tamil."""
    from types import SimpleNamespace as N
    from extract import read_day
    from pathlib import Path
    from sarvam_api import read_slip
    now = date(2026, 12, 28)
    for text, day in (("16:01:2027", "2027-01-16"), ("29, 12 2026", "2026-12-29"), ("Thursday 30 December 2026", "2026-12-30"),
                      ("3 days later", "2026-12-31"), ("after 3 days", "2026-12-31"), ("2027-01-16", "2027-01-16"), ("2", None)):
        assert read_day(text, now) == day, text
    said = "4 unit B positive platelets வேணும். 3 நாள் கழிச்சு Demo South Hospital-ல வேணும்."
    assert parse_reply("{}", said)["needed"] == read_day("in 3 days")
    result = {"blood_group": "O+", "units": 2, "component": "whole_blood", "hospital": "டெமோ சிட்டி மருத்துவமனை"}
    ai = N(extract=lambda **k: N(status="completed", job_id=1), get_results=lambda job_id: N(result=result))
    for reply_, expected in (('{"hospital": "Demo City Hospital"}', "Demo City Hospital"), ("sorry", "டெமோ சிட்டி மருத்துவமனை")):
        chat = N(completions_v2=lambda **k: N(choices=[N(message=N(content=reply_))]))
        found = read_slip(N(doc_ai=ai, chat=chat), Path("samples/demo_slip.png").read_bytes(), hospitals=["Demo City Hospital"])
        assert found["hospital"] == expected


def test_welcome_mentions_the_skip_button():
    from talk import GREET
    from texts import T
    for code, words in GREET.items():
        assert "Skip" in words and T[code]["guide_no"].startswith("Skip")


@pytest.mark.parametrize("said,parts", [
    ("Positive.", (None, "+")), ("negative", (None, "-")), ("O group", ("O", None)), ("A", ("A", None)), ("AB.", ("AB", None)),
    ("A B", ("AB", None)), ("O positive", ("O", "+")), ("B +ve", ("B", "+")), ("O+", ("O", "+")), ("It's A", ("A", None)),
    ("a minute please", (None, None)), ("yes", (None, None)), ("positive or negative", (None, None)), ("A or B", (None, None)),
    ("O group, I think", ("O", None)), ("પોઝિટિવ", (None, "+")), ("ઓ પોઝિટિવ", ("O", "+")), ("ஓ பாசிட்டிவ்", ("O", "+")),
    ("நெகட்டிவ்", (None, "-")), ("बी नेगेटिव", ("B", "-")), ("पॉज़िटिव", (None, "+")), ("ఏబి పాజిటివ్", ("AB", "+"))])
def test_half_a_blood_group(said, parts):
    """Found by a tester in Gujarati on 28 December: "Positive" alone was forgotten, and the same question came again."""
    from extract import group_parts
    assert group_parts(said, asked=True) == parts


def test_a_blood_group_is_never_completed_by_the_model():
    import json
    from extract import group_parts
    for quote, value in (("Positive", "O+"), ("O", "O+"), ("O group", "O-"), ("પોઝિટિવ", "O+"), ("ஓ", "O+")):
        assert parse_reply(json.dumps({"blood_group": value, "words": {"blood_group": quote}}), quote, asked="blood_group")["blood_group"] is None
    for quote, value in (("O group positive", "O+"), ("ஓ பாசிட்டிவ்", "O+"), ("બી નેગેટિવ", "B-"), ("AB Rh negative", "AB-")):
        assert parse_reply(json.dumps({"blood_group": value, "words": {"blood_group": quote}}), quote)["blood_group"] == value, quote
    assert group_parts("I need 2 units of O blood for a friend") == ("O", None)
    assert group_parts("Hello, I am positive it is a hospital") == (None, None)


def test_asks_for_the_other_half():
    empty = clean({})
    assert "A, B, AB or O" in reply(empty, "en-IN")[0]
    assert "O positive, or O negative" in reply(empty, "en-IN", half=("O", None))[0]
    assert "which group" in reply(empty, "en-IN", half=(None, "+"))[0]


def test_the_welcome_never_silences_the_voice_guide():
    """Tapping "Guide me by voice" during the welcome used to stop the guide's own voice, and it waited for ever."""
    from sound import WELCOME
    leaving = WELCOME.split("const gone = setInterval")[1].split("}, 250)")[0]
    assert "greeting?.pause()" in leaving and "bvPlaying" not in leaving


def test_every_language_has_a_voice_made_for_it():
    import base64
    from types import SimpleNamespace as N
    from sarvam_api import SPARE_VOICE, VOICES, speak
    for code, (model, speaker) in VOICES.items():
        assert model == "bulbul:v4-flash" and f"_{'or' if code == 'od-IN' else code[:2]}_" in speaker, code
    used = []

    def convert(**k):
        used.append(k["speaker"])
        if k["speaker"] != SPARE_VOICE[1]:
            raise RuntimeError("unknown speaker")
        return N(audios=[base64.b64encode(b"sound").decode()])
    assert speak(N(text_to_speech=N(convert=convert)), "வணக்கம்", "ta-IN") == b"sound" and used == ["nila_ta_customer", "roopa"]


def test_a_typed_message_is_answered_in_its_own_language():
    """A tester typed in Tamil and was answered in English."""
    for text, code in {"இரண்டு யூனிட் O பாஸிட்டிவ் இரத்தம் தேவை": "ta-IN", "ஆமா": "ta-IN",
                       "எனக்கு 2 unit B negative blood வேணும், Demo South Hospital": "ta-IN",
                       "मुझे दो यूनिट खून चाहिए": "hi-IN", "मला दोन युनिट रक्त पाहिजे.": "mr-IN",
                       "నాకు రక్తం కావాలి": "te-IN", "ನನಗೆ ರಕ್ತ ಬೇಕು": "kn-IN", "എനിക്ക് രക്തം വേണം": "ml-IN",
                       "আমার রক্ত দরকার": "bn-IN", "મને લોહી જોઈએ છે": "gu-IN", "ਮੈਨੂੰ ਖੂਨ ਚਾਹੀਦਾ ਹੈ": "pa-IN",
                       "ମୋର ରକ୍ତ ଦରକାର": "od-IN"}.items():
        assert written_in(text, "en-IN") == code, text
    assert written_in("खून चाहिए", "mr-IN") == "mr-IN"
    for keep in ("I need 2 units", "enakku O positive venum", "yes", "2", "👍", "",
                 "We need two units of O positive blood at the hospital near தி நகர் today please help us quickly"):
        assert written_in(keep, "ta-IN") == "ta-IN" and written_in(keep, "en-IN") == "en-IN", keep


def test_the_reply_starts_with_confidence_and_only_when_it_understood():
    empty = {k: None for k in ("blood_group", "units", "component", "hospital", "area", "needed")}
    words, _ = reply({**empty, "units": 2, "blood_group": "O+"}, "en-IN")
    assert words.startswith("Got it.") and "sorry" not in words.lower()
    assert "Got it" not in reply(empty, "en-IN", heard_nothing=True)[0]


def test_blood_group_with_the_short_or_long_vowel():
    """Phone keyboards easily give the short Tamil letter for A, and the app used to ask again."""
    from extract import group_parts, only_said
    for text, group in {"எ பாசிட்டிவ்": "A+", "ஏ பாசிட்டிவ்": "A+", "எ பொஸிடிவ்": "A+", "எபி நெகட்டிவ்": "AB-", "ஒ பாஸிட்டிவ்": "O+",
                        "பீ நேகடிவ்": "B-", "ऐ पॉजिटिव": "A+", "ఎ పాజిటివ్": "A+", "ಏ ಪಾಸಿಟಿವ್": "A+", "ഏ പോസിറ്റീവ്": "A+"}.items():
        assert "".join(x or "?" for x in group_parts(text, True)) == group, text
        assert only_said({"blood_group": group, "words": {"blood_group": text}}, text)["blood_group"] == group, text
        wrong = "O-" if group != "O-" else "A+"
        assert only_said({"blood_group": wrong, "words": {"blood_group": text}}, text)["blood_group"] is None, text


def test_no_language_is_mixed_with_another():
    """Some Punjabi, Kannada, Bengali and Gujarati sentences had come back in Hindi."""
    import json
    from pathlib import Path
    from make_languages import SCRIPTS, good
    assert not good("Can you help?", "क्या आप मदद कर ਸਕਦੇ हैं?", "pa-IN") and good("Can you help?", "ਕੀ ਤੁਸੀਂ ਮਦਦ ਕਰ ਸਕਦੇ ਹੋ?", "pa-IN")
    assert not good("Can you help?", "क्या आप मदद कर सकते हैं?", "mr-IN") and good("Can you help?", "तुम्ही मदत करू शकता का?", "mr-IN")
    for code in SCRIPTS:
        path = Path(f"data/languages/{code}.json")
        if path.exists():
            d = json.loads(path.read_text(encoding="utf-8"))
            assert [k for k, v in d["words"].items() if not good(d["english"][k], v, code)] == [], code


def test_every_language_understands_its_own_words_for_the_blood_group():
    """In Marathi, "positive" was not recognised, so nobody could get past the blood group."""
    from extract import group_parts
    from texts import T
    for code, say in SAY.items():
        assert group_parts(f"O {say['+']}", True) == ("O", "+"), code
        assert group_parts(f"O {say['-']}", True) == ("O", "-"), code
        assert group_parts(T[code]["example"]) == ("O", "+"), code  # the "Try an example" button
    for text in ("A पॉझिटिव्ह", "ए पॉझिटिव", "ਏ ਪਾਜ਼ੇਟਿਵ", "A પોઝીટીવ", "এ পজেটিভ", "ಎ ಪಾಸಿಟೀವ್", "എ പോസിറ്റീവ്", "ఏ పాజిటివ్", "ଏ ପଜିଟିଭ"):
        assert group_parts(text, True) == ("A", "+"), text
    for text in ("B निगेटिव्ह", "B নেগেটিভ", "બી નેગેટિવ", "ਬੀ ਨੈਗੇਟਿਵ", "B ನೆಗೆಟಿವ್", "B നെഗറ്റീവ്", "బి నెగటివ్", "B ନେଗେଟିଭ"):
        assert group_parts(text, True) == ("B", "-"), text


def test_a_hospital_name_can_say_the_area_too():
    from extract import plain_hospital, settle
    areas, hospitals = [{"name": "Porur"}, {"name": "T Nagar"}, {"name": "Adyar"}], [{"name": "Demo City Hospital", "area": "T Nagar"}]
    req = {"blood_group": "A+", "units": 2, "component": "platelets", "hospital": "Porur Ramachandra", "area": None, "needed": None}
    assert settle(req, hospitals, areas)[0]["area"] == "Porur"
    assert settle({**req, "hospital": "Ramachandra Hospital"}, hospitals, areas)[0]["area"] is None
    assert settle({**req, "hospital": "Demo City Hospital"}, hospitals, areas)[0]["area"] == "T Nagar"
    assert plain_hospital("porur ramachandra", areas) == "Porur Ramachandra"
    for other in ("porur", "yes", "hello there", "2 units near porur", "I do not know yet where they are in porur"):
        assert plain_hospital(other, areas) is None, other


def test_the_logo_leads_home_on_every_page():
    from pathlib import Path
    app = Path("app.py").read_text(encoding="utf-8")
    bar = app.split("def language_bar")[1].split("\ndef ")[0]
    assert 'key="logo_home"' in bar and "on_click=_start_over" in bar
    for page in ("reply_page", "track_page", "volunteer_page"):
        assert "saved_language(" in app.split(f"def {page}")[1].split("\ndef ")[0], page
