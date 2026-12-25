import csv
import hashlib
import hmac
import os
import secrets
from collections import Counter
from datetime import date

import streamlit as st

import db
from extract import BLOOD_GROUPS, COMPONENTS, reply_text
from push import send_wave
from rules import plan
from sarvam_api import extract_request, get_client, speak, transcribe
from texts import COMPONENT, LANGUAGES, t


def load(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


HOSPITALS, AREAS = load("data/hospitals.csv"), load("data/areas.csv")
st.set_page_config(page_title="BloodVoice", page_icon="🩸")


def reply_page(token):
    """Opened from the button inside an alert."""
    alert = db.get_alert(token)
    if not alert:
        st.error(t("en-IN", "bad_link"))
        return
    lang, req = alert["language"], db.get_request(alert["request_id"])
    st.title("🩸 " + t(lang, "push_title").format(group=req["blood_group"]))
    if alert["reply"] in ("yes", "donated"):
        st.success(t(lang, "thanks_yes").format(hospital=req["hospital"]))
        return
    coming = sum(a["reply"] in ("yes", "donated") for a in db.alerts(req["id"]))
    if req["status"] != "open" or coming >= req["units"]:
        st.info(t(lang, "closed"))
        return
    if alert["reply"] == "no":
        st.info(t(lang, "thanks_no"))
    st.write(t(lang, "push_body").format(
        component=COMPONENT[lang][req["component"]], hospital=req["hospital"], km=alert["km"]))
    if st.button(t(lang, "can"), type="primary"):
        db.set_reply(token, "yes")
        st.rerun()
    if st.button(t(lang, "cannot")):
        db.set_reply(token, "no")
        st.rerun()


def need_page(lang):
    audio = st.audio_input(t(lang, "record"))
    typed = st.text_area(t(lang, "type"))
    if st.button(t(lang, "send"), type="primary", disabled=not (audio or typed.strip())):
        try:
            with st.spinner("..."):
                client = get_client()
                text, spoken = (typed, lang) if typed.strip() else transcribe(client, audio.getvalue(), audio.name)
                req = extract_request(client, text)
                reply = reply_text(req, spoken)
        except Exception as e:
            st.error(f"That didn't work: {e}")
            return
        try:
            voice = speak(client, reply, spoken)
        except Exception:
            voice = None  # the written reply is enough to carry on
        st.session_state.update(req=req, text=text, reply=reply, voice=voice, sent=None,
                                key=hashlib.sha256(os.urandom(8)).hexdigest())
    s = st.session_state
    if "req" not in s:
        return

    st.subheader(t(lang, "heard"))
    st.write(s.text)
    st.info(s.reply)
    if s.voice:
        st.audio(s.voice, format="audio/wav")

    st.subheader(t(lang, "check"))
    names = [h["name"] for h in HOSPITALS]
    heard = next((n for n in names if n.lower() == (s.req["hospital"] or "").lower()), None)

    def pick(label, options, value, **kw):
        return st.selectbox(t(lang, label), options, index=options.index(value) if value else None,
                            placeholder=t(lang, "choose"), key=label + s.key, disabled=s.sent is not None, **kw)

    group = pick("group", BLOOD_GROUPS, s.req["blood_group"])
    units = st.number_input(t(lang, "units"), 1, 20, value=s.req["units"], key="units" + s.key,
                            disabled=s.sent is not None)
    component = pick("component", COMPONENTS, s.req["component"], format_func=COMPONENT[lang].get)
    hospital = pick("hospital", names, heard)
    if component == "plasma":
        st.error(t(lang, "plasma"))
        return
    if s.sent is None:
        ready = all([group, units, component, hospital])
        sure = st.checkbox(t(lang, "confirm"), key=f"ok{s.key}{group}{units}{component}{hospital}", disabled=not ready)
        if st.button(t(lang, "alert"), type="primary", disabled=not (ready and sure)):
            s.sent = send_wave(db.add_request(group, units, component, hospital), HOSPITALS)
            st.rerun()
    elif s.sent:
        st.success(t(lang, "alerted").format(n=s.sent))
    else:
        st.warning(t(lang, "nobody"))


def give_page(lang):
    before = st.checkbox(t(lang, "before"))
    with st.form("register"):
        name = st.text_input(t(lang, "name"))
        sex = st.selectbox(t(lang, "sex"), ["M", "F", "O"], index=None, placeholder=t(lang, "choose"),
                           format_func=lambda x: t(lang, x))
        age = st.number_input(t(lang, "age"), 18, 65, value=None)
        weight = st.number_input(t(lang, "weight"), 30, 200, value=None)
        group = st.selectbox(t(lang, "my_group"), BLOOD_GROUPS, index=None, placeholder=t(lang, "choose"))
        area = st.selectbox(t(lang, "area"), [a["name"] for a in AREAS], index=None, placeholder=t(lang, "choose"))
        last = st.date_input(t(lang, "last"), value=None, max_value=date.today()) if before else None
        health = st.radio(t(lang, "health"), ["no", "yes"], index=None, format_func=lambda x: t(lang, x))
        st.caption(t(lang, "health_list"))
        consent = st.checkbox(t(lang, "consent"))
        done = st.form_submit_button(t(lang, "register"), type="primary")
    if not done:
        return
    if not all([name.strip(), sex, age, weight, group, area, health, consent]) or (before and not last):
        st.error(t(lang, "fill"))
        return
    place = next(a for a in AREAS if a["name"] == area)
    topic = "bloodvoice-" + secrets.token_hex(10)
    # Only "clear" or "needs a check" is saved, never which condition.
    db.add_volunteer(name=name.strip(), sex=sex, age=age, weight_kg=weight, blood_group=group,
                     last_donation=last.isoformat() if last else None, medical_ok=int(health == "no"),
                     area=area, lat=float(place["lat"]), lon=float(place["lon"]), language=lang, topic=topic)
    st.success(t(lang, "ok")) if health == "no" else st.warning(t(lang, "hold"))
    st.write(t(lang, "ntfy"))
    st.code(topic, language=None)


def organiser_page():
    pin = os.environ.get("ORGANISER_PIN", "").strip()
    if not pin:
        st.info("Set ORGANISER_PIN in .env to use this page.")
        return
    entered = st.text_input("PIN", type="password")
    if not hmac.compare_digest(entered.encode(), pin.encode()):
        if entered:
            st.error("Wrong PIN")
        return
    reqs = db.requests()
    if not reqs:
        st.caption("No requests yet.")
        return
    req = st.selectbox("Request", reqs, format_func=lambda r: (
        f"#{r['id']}  {r['blood_group']}  {r['units']} x {r['component'].replace('_', ' ')}  "
        f"{r['hospital']}  ({r['status']})"))
    sent = db.alerts(req["id"])
    cols = st.columns(3)
    cols[0].metric("Alerted", len(sent))
    cols[1].metric("Coming", sum(a["reply"] == "yes" for a in sent))
    cols[2].metric("Donated", sum(a["reply"] == "donated" for a in sent))
    if req["status"] == "open" and st.button("Alert the next nearest group"):
        n = send_wave(req["id"], HOSPITALS)
        st.toast(f"{n} more alerted" if n else "Nobody left to alert, or enough people are coming")
        sent = db.alerts(req["id"])
    st.dataframe([{"Volunteer": a["name"], "Group": a["blood_group"], "Distance (km)": a["km"],
                   "Alert": a["delivery"], "Reply": a["reply"] or "waiting"} for a in sent], hide_index=True)
    for a in (a for a in sent if a["reply"] == "yes"):
        if st.button(f"{a['name']} has donated", key=a["token"]):
            db.mark_donated(a)
            st.rerun()
    place = next(h for h in HOSPITALS if h["name"] == req["hospital"])
    _, skipped = plan(db.volunteers(), req, place)
    with st.expander(f"{len(skipped)} volunteers not eligible right now, and why"):
        st.dataframe([{"Reason": r, "People": n} for r, n in Counter(v["reason"] for v in skipped).most_common()],
                     hide_index=True)


if token := st.query_params.get("r"):
    reply_page(token)
else:
    lang = LANGUAGES[st.sidebar.selectbox("Language / மொழி / भाषा", list(LANGUAGES))]
    page = st.sidebar.radio("Menu", ["need", "give", "organiser"], format_func=lambda p: t(lang, p),
                            label_visibility="collapsed")
    st.title("🩸 BloodVoice")
    {"need": lambda: need_page(lang), "give": lambda: give_page(lang), "organiser": organiser_page}[page]()
