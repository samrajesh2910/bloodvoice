"""Accuracy test with real recordings and slips. Run: streamlit run accuracy_test.py --server.port 8502

It uses the same steps as the app, but alerts nobody. Recordings and slips are never saved.
Only what was understood is kept, in accuracy_results.json on this computer."""
import csv
import hashlib
import json
from collections import Counter
from datetime import timedelta
from difflib import SequenceMatcher
from pathlib import Path

import streamlit as st

from extract import BLOOD_GROUPS, COMPONENTS, KEYS, clean, read_day, settle
from rules import india_today
from sarvam_api import extract_request, get_client, read_slip, transcribe, yes_or_no
from talk import SAY

RESULTS = Path("accuracy_results.json")


def load(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


HOSPITALS, AREAS = load("data/hospitals.csv"), load("data/areas.csv")
# language, what the app asked, the sentence to say, the details really in it, and is it a yes?
SENTENCES = [
    ("en-IN", "", "My father needs two units of O positive whole blood at Demo City Hospital today.",
     dict(blood_group="O+", units=2, component="whole_blood", hospital="Demo City Hospital", needed="today"), None),
    ("en-IN", "", "We need three units of A negative red cells at Demo North Hospital tomorrow.",
     dict(blood_group="A-", units=3, component="red_cells", hospital="Demo North Hospital", needed="tomorrow"), None),
    ("en-IN", "", "Please help, four units of B positive platelets, Demo South Hospital, in three days.",
     dict(blood_group="B+", units=4, component="platelets", hospital="Demo South Hospital", needed="in 3 days"), None),
    ("en-IN", "", "One unit of AB negative whole blood at Sunrise Hospital in Porur, on fifth January.",
     dict(blood_group="AB-", units=1, component="whole_blood", hospital="Sunrise Hospital", area="Porur", needed="5 january"), None),
    ("en-IN", "units", "Two", dict(units=2), None),
    ("en-IN", "confirm", "Yes, that's right", {}, True),
    ("en-IN", "confirm", "No, it should be B negative", dict(blood_group="B-"), False),
    ("ta-IN", "", "அம்மாவுக்கு ஓ பாசிட்டிவ் ஹோல் ப்ளட் ரெண்டு யூனிட் வேணும், டெமோ சிட்டி ஹாஸ்பிடல், இன்னைக்கு.",
     dict(blood_group="O+", units=2, component="whole_blood", hospital="Demo City Hospital", needed="today"), None),
    ("ta-IN", "", "ஏ நெகட்டிவ் ரெட் செல்ஸ் மூணு யூனிட், டெமோ நார்த் ஹாஸ்பிடல், நாளைக்கு வேணும்.",
     dict(blood_group="A-", units=3, component="red_cells", hospital="Demo North Hospital", needed="tomorrow"), None),
    ("ta-IN", "", "பி பாசிட்டிவ் பிளேட்லெட்ஸ் நாலு யூனிட் வேணும், டெமோ சவுத் ஹாஸ்பிடல், மூணு நாள் கழிச்சு.",
     dict(blood_group="B+", units=4, component="platelets", hospital="Demo South Hospital", needed="in 3 days"), None),
    ("ta-IN", "units", "ரெண்டு", dict(units=2), None),
    ("ta-IN", "area", "வேளச்சேரி", dict(area="Velachery"), None),
    ("ta-IN", "confirm", "ஆமா, சரிதான்", {}, True),
    ("ta-IN", "confirm", "இல்ல, மூணு யூனிட் வேணும்", dict(units=3), False),
    ("hi-IN", "", "मेरे पिताजी को ओ पॉजिटिव खून के दो यूनिट चाहिए, डेमो सिटी हॉस्पिटल में, आज।",
     dict(blood_group="O+", units=2, hospital="Demo City Hospital", needed="today"), None),
    ("hi-IN", "confirm", "हाँ, सही है", {}, True),
]
SHOWN = dict(blood_group="A+", units=2, component="whole_blood", hospital="Demo City Hospital", needed="today")
# Made-up slips in samples/, one for each way a request reaches people.
SLIP_TYPES = ("Handwritten in English", "Handwritten in Tamil, not fully clear", "Typed message, forwarded in a chat",
              "Hospital form filled in by hand (units left blank)", "Typed hospital letter",
              "Real handwriting, English sentence, photo sideways", "Real handwriting, Tamil", "Real handwriting, English list")
SLIPS = [
    dict(blood_group="AB+", units=1, component="whole_blood", hospital="Demo South Hospital", needed="05-01-2027"),
    dict(blood_group="O+", units=2, component="whole_blood", hospital="Demo City Hospital", needed="06-01-2027"),
    dict(blood_group="B-", units=2, component="platelets", hospital="Demo North Hospital", needed="today"),
    dict(blood_group="A+", component="red_cells", hospital="Sunrise Sample Hospital", needed="12-01-2027"),
    dict(blood_group="O-", units=3, component="red_cells", hospital="Demo City Hospital", needed="08-01-2027"),
    # Written on paper by Rajesh. These photos stay in test_slips/, which is not published.
    dict(blood_group="O+", units=5, component="platelets", hospital="Demo South Hospital", needed="30-12-2026"),
    dict(blood_group="B+", units=3, hospital=("noyal", "patient", "நோயாளி"), needed="16-01-2027"),  # any of these spellings
    dict(blood_group="O+", units=5, needed="29-12-2026"),
]
LANGUAGE = {"en-IN": "English", "ta-IN": "Tamil", "hi-IN": "Hindi"}


def same(key, got, want):
    if key == "area" or key == "hospital" and want in [h["name"] for h in HOSPITALS]:
        return got == want  # one of ours: "Demo North" is not "Demo South"
    if isinstance(want, tuple):
        return any(w in str(got).lower() for w in want)
    if key == "hospital":
        a, b = str(got).lower(), str(want).lower()
        return a in b or b in a or SequenceMatcher(None, a, b).ratio() >= 0.85
    return got == want


def score(found, expected):
    """Each detail: right, missed (the app would ask) or WRONG (the app understood something else)."""
    expected = {**expected, "needed": read_day(expected.get("needed"))}
    result = {}
    for key in KEYS:
        got, want = found.get(key), expected.get(key)
        if key == "area" and not want:
            continue  # filled in from our own list of hospitals
        if want:
            result[key] = "right" if got and same(key, got, want) else "WRONG" if got else "missed"
        elif got:
            result[key] = "WRONG"
    return result


def listen(audio, name, item):
    """The same steps as the app: hear it, check for a yes, then find the details."""
    lang, asked, _, expected, yes = item
    client = get_client()
    said, _ = transcribe(client, audio, name, lang if asked else "unknown")
    question, meant, only_yes = "" if asked in ("", "confirm") else SAY[lang][asked], None, False
    if asked == "confirm":
        shown = {**SHOWN, "amount": "2 units of A positive whole blood", "day": SAY[lang]["today"]}
        meant = yes_or_no(client, SAY[lang]["confirm"].format(**shown), said, "They agree that the details are right",
                          "They disagree, are unsure, or want to change something")
        only_yes = meant and len(said.split()) <= 3 and not any(c.isdigit() for c in said)
    raw = extract_request(client, said, question, [h["name"] for h in HOSPITALS], [a["name"] for a in AREAS],
                          asked if question else None) if said.strip() and not only_yes else clean({})
    found, _ = settle(raw, HOSPITALS, AREAS)
    result = score(found, expected)
    if yes is not None:
        result["yes or no"] = "right" if meant is yes else "missed" if meant is None or yes else "WRONG"
    return {"heard": said, "found": {k: v for k, v in found.items() if v}, "score": result, "wanted": expected}


def summary(saved):
    lines = []
    for kind, title in (("voice", "Voice recordings"), ("slip", "Hospital slips")):
        rows = {k: v for k, v in sorted(saved.items()) if k.startswith(kind)}
        if not rows:
            continue
        total = Counter(x for r in rows.values() for x in r["score"].values())
        group = Counter(r["score"]["blood_group"] for r in rows.values() if "blood_group" in r["score"])
        perfect = sum(set(r["score"].values()) <= {"right"} for r in rows.values())
        lines += [f"{title}: {perfect} of {len(rows)} fully right",
                  f"  Details: {total['right']} right, {total['missed']} missed (the app asks), {total['WRONG']} wrong",
                  f"  Blood group: {group['right']} right, {group['missed']} missed, {group['WRONG']} wrong"]
        for name, r in rows.items():
            wanted = r.get("wanted", {})
            bad = [f"{k} {v}" + (f" (read {r['found'][k]}, should be {wanted.get(k) or 'empty'})"
                                 if v == "WRONG" and k in r["found"] else "")
                   for k, v in r["score"].items() if v != "right"]
            tries = f" [try {r['tries']}]" if r["tries"] > 1 else ""
            if bad or tries:
                heard = f" | heard: {r['heard']}" if r["heard"] else f" | Document AI said: {r['raw'][:700]}" if r.get("raw") else ""
                lines.append(f"  - {name}{tries}: {', '.join(bad) or 'all right'}{heard}")
    return "\n".join(lines)


def show(result):
    icon = {"right": "✅", "missed": "🟡", "WRONG": "🔴"}
    if result["heard"]:
        st.write("Heard:", result["heard"])
    for key, how in result["score"].items():
        value = result["found"].get(key)
        st.write(f"{icon[how]} {key.replace('_', ' ')}: {how}" + (f" ({value})" if value else ""))
    if not result["score"]:
        st.write("✅ Nothing to find, and nothing was made up")


def check(name, data, action):
    """Run once for each new recording or slip, and keep the result."""
    s, mark = st.session_state, hashlib.md5(data).hexdigest()
    if s.get("seen", {}).get(name) == mark:
        return
    try:
        with st.spinner("Checking with Sarvam..."):
            result = action()
    except Exception as e:
        st.error(f"It did not work, so this try is not counted. {str(e)[:200]}")
        return
    s.setdefault("seen", {})[name] = mark
    result["tries"] = s.saved.get(name, {}).get("tries", 0) + 1
    s.saved[name] = result
    RESULTS.write_text(json.dumps(s.saved, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    st.set_page_config(page_title="BloodVoice accuracy test", page_icon="🩸")
    s = st.session_state
    if "saved" not in s:
        s.saved = json.loads(RESULTS.read_text(encoding="utf-8")) if RESULTS.exists() else {}
        for n, item in enumerate(SENTENCES, 1):  # score again, in case the scoring has been corrected
            if r := s.saved.get(f"voice {n:02}"):
                answer = {k: v for k, v in r["score"].items() if k == "yes or no"}
                r["wanted"], r["score"] = item[3], {**score(r["found"], item[3]), **answer}
    st.title("Accuracy test")
    voice, slips, results = st.tabs(["🎤 Voice", "📄 Slips", "📊 Results"])

    with voice:
        names = [f"voice {n:02}" for n in range(1, len(SENTENCES) + 1)]
        s.setdefault("at", next((n for n, name in enumerate(names) if name not in s.saved), 0))
        item, name = SENTENCES[s.at], names[s.at]
        st.progress(sum(n in s.saved for n in names) / len(names), f"{sum(n in s.saved for n in names)} of {len(names)} done")
        st.caption(f"{s.at + 1} of {len(names)} · {LANGUAGE[item[0]]}" +
                   (" · a short answer to the app's question" if item[1] else ""))
        st.subheader(item[2])
        audio = st.audio_input("Record the sentence", key=f"mic{s.at}")
        with st.expander("The microphone doesn't work? Upload a recording"):
            audio = st.file_uploader("Recording", key=f"file{s.at}", type=["wav", "mp3", "m4a", "ogg", "aac", "webm"]) or audio
        if audio:
            check(name, audio.getvalue(), lambda: listen(audio.getvalue(), audio.name, item))
        if name in s.saved:
            show(s.saved[name])
        back, following = st.columns(2)
        if back.button("Back", disabled=s.at == 0, width="stretch"):
            s.at -= 1
            st.rerun()
        if following.button("Next", type="primary", disabled=s.at == len(names) - 1, width="stretch"):
            s.at += 1
            st.rerun()

    with slips:
        if st.button("Read all the made-up slips", type="primary", key="all_slips"):
            s.saved = {k: v for k, v in s.saved.items() if not k.startswith("slip")}  # start the slips afresh
            s.seen = {k: v for k, v in s.get("seen", {}).items() if not k.startswith("slip")}
            for n, truth in enumerate(SLIPS, 1):
                path = next((p for p in (Path(f"{d}/test_slip_{n}.webp") for d in ("samples", "test_slips")) if p.exists()), None)
                if not path:
                    continue
                data = path.read_bytes()

                def read_sample():
                    log = []
                    found, _ = settle(read_slip(get_client(), data, hospitals=[h["name"] for h in HOSPITALS], log=log), HOSPITALS, AREAS)
                    return {"heard": "", "raw": json.dumps(log, ensure_ascii=False), "found": {k: v for k, v in found.items() if v}, "score": score(found, truth), "wanted": truth}
                st.write(f"**Slip {n}: {SLIP_TYPES[n - 1]}**")
                check(f"slip {n:02}", data, read_sample)
                if f"slip {n:02}" in s.saved:
                    show(s.saved[f"slip {n:02}"])
        st.divider()
        st.write("**Or test your own.** Use made-up slips only. First enter what is written on the slip, then add the photo.")
        number = st.selectbox("Slip", range(9, 15), format_func=lambda n: f"Slip {n}" + (" ✓" if f"slip {n:02}" in s.saved else ""))
        none = "Not on the slip"
        a, b = st.columns(2)
        group = a.selectbox("Blood group", [none, *BLOOD_GROUPS], key=f"g{number}")
        units = b.selectbox("Units", [none, *range(1, 11)], key=f"u{number}")
        component = a.selectbox("What is needed", [none, *COMPONENTS], key=f"c{number}",
                                help="If the slip only says 'blood', choose 'Not on the slip'")
        hospital = b.text_input("Hospital (empty if not on the slip)", key=f"h{number}")
        needed = st.date_input("Date needed (empty if not on the slip)", value=None, min_value=india_today(),
                               max_value=india_today() + timedelta(days=180), format="DD/MM/YYYY", key=f"d{number}")
        photo = st.file_uploader("Photo or PDF of the slip", type=["jpg", "jpeg", "png", "webp", "pdf"], key=f"slip{number}")
        truth = {"blood_group": group, "units": units, "component": component, "hospital": hospital.strip(),
                 "needed": needed and needed.isoformat()}
        truth = {k: v for k, v in truth.items() if v and v != none}
        slip_name = f"slip {number:02}"
        if photo and st.button("Read this slip", type="primary"):
            def read():
                found, _ = settle(read_slip(get_client(), photo.getvalue(), photo.type == "application/pdf",
                                             hospitals=[h["name"] for h in HOSPITALS]), HOSPITALS, AREAS)
                return {"heard": "", "found": {k: v for k, v in found.items() if v}, "score": score(found, truth), "wanted": truth}
            check(slip_name, photo.getvalue() + json.dumps(truth).encode(), read)
        if slip_name in s.saved:
            show(s.saved[slip_name])

    with results:
        if s.saved:
            st.write("Copy this and paste it in the chat:")
            st.code(summary(s.saved), language=None, wrap_lines=True)
        else:
            st.write("Nothing tested yet.")


if __name__ == "__main__":
    main()
