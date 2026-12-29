import base64
import csv
import hmac
import json
import os
import secrets
import time
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import streamlit as st

import db
import updates
from extract import BLOOD_GROUPS, COMPONENTS, KEYS, clean, group_parts, match_name, merge, missing_fields, plain_hospital, settle
from make_demo import add_demo_volunteers
from push import notify, send_wave
from rules import find_place, india_today, next_date, plan
from sarvam_api import extract_request, get_client, read_slip, speak, spoken_language, transcribe, which_way, yes_or_no
from sound import LISTEN, WELCOME
from talk import GREET, SAY, WHICH_LANGUAGE, reply, written_in
from texts import ALL_LANGUAGES, COMPONENT, LANGUAGES, day_words, t


def load(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


HOSPITALS, AREAS = load("data/hospitals.csv"), load("data/areas.csv")
PLACES = HOSPITALS + AREAS
NAMES, AREA_NAMES = [h["name"] for h in HOSPITALS], [a["name"] for a in AREAS]
DEMO = os.environ.get("DEMO_DATA", "") == "1"
st.set_page_config(page_title="BloodVoice", page_icon="static/logo.png", initial_sidebar_state="collapsed")
LOGO = "data:image/svg+xml;base64," + base64.b64encode(Path("static/logo.svg").read_bytes()).decode()
st.html("""<style>
.block-container {max-width: 560px; padding-top: 4.4rem; padding-bottom: 3rem;}
.brand {display: flex; align-items: center; gap: .45rem; font-size: 1.6rem; font-weight: 700; white-space: nowrap;}
.st-key-logo {position: relative; gap: 0;}
.st-key-logo .st-key-logo_home {position: absolute; inset: 0; width: 100% !important; height: 100%; z-index: 2;}
.st-key-logo_home :is(div, button) {width: 100% !important; height: 100% !important; min-height: 0;}
.st-key-logo_home button, .st-key-logo_home button:is(:hover, :active) {background: none; border: 0; padding: 0; color: transparent !important; overflow: hidden; box-shadow: none;}
.st-key-logo_home button:focus-visible {outline: 3px solid #34704F; outline-offset: 2px;} .st-key-logo_home button * {opacity: 0;}
.brand img {width: 2.6rem; height: 2.6rem;}
.brand > div {line-height: 1.15;}
.brand small {display: block; width: min-content; min-width: 100%; white-space: normal; font-size: .82rem; font-weight: 500; line-height: 1.2; color: #40564A;}
@media (max-width: 480px) {.brand {font-size: 1.2rem; gap: .25rem;} .brand img {width: 2rem; height: 2rem;} .brand small {font-size: .66rem;}}
@media (max-width: 440px) {.st-key-headbar .stElementContainer[class*="st-key-lang"] {width: 8.8rem; flex: 0 0 8.8rem;}
  .st-key-headbar [data-testid="stSelectbox"] {width: 100% !important;}}
@media (max-width: 375px) {.st-key-headbar .stElementContainer[class*="st-key-lang"] {width: 8.1rem; flex-basis: 8.1rem;} .st-key-headbar [data-testid="stSelectbox"] * {font-size: .8rem !important;}}
[data-testid="stPopover"] button div[aria-hidden="true"] {display: none;}
.hello {background: linear-gradient(135deg, #DDEEE2, #F2F8F1); border-radius: 22px; padding: 1.2rem 1.4rem;}
.hello b {font-size: 1.45rem; display: block; margin-bottom: .3rem; line-height: 1.35;}
.welcome {text-align: center; padding: .6rem .5rem 0;}
.welcome b {font-size: 1.65rem; display: block; line-height: 1.35; margin-bottom: .4rem;}
.tap {text-align: center; margin-top: -.4rem;}
.tap b {font-size: 1.2rem; display: block;}
.tap span {color: #566A5E; font-size: .95rem;}
.stButton button, .stFormSubmitButton button, .stLinkButton a {min-height: 3rem; font-weight: 600;}
.stButton button[kind="tertiary"] {min-height: 2rem; font-weight: 400;}

/* The big microphone */
.st-key-bigmic [data-testid="stWidgetLabel"], .st-key-bigmic [data-testid="stElementToolbar"] {display: none;}
.st-key-bigmic [data-testid="stAudioInput"] > div:last-of-type {flex-direction: column; height: auto; background: none;
  border: none; box-shadow: none; padding: 1.1rem 0 .6rem; gap: .8rem; overflow: visible;}
.st-key-bigmic [data-testid="stAudioInput"] div:has(> [data-testid="stAudioInputActionButton"]) {width: 8.5rem; min-width: 8.5rem; height: 8.5rem; margin: 0; padding: 0; flex: none;}
.st-key-bigmic [data-testid="stAudioInputActionButton"] {width: 8.5rem; min-width: 8.5rem; height: 8.5rem; border-radius: 50%; flex: none; color: #fff;
  background: linear-gradient(160deg, #5A9A76, #34704F); box-shadow: 0 0 0 .8rem #DDEEE2, 0 .9rem 1.8rem rgba(52, 112, 79, .28);
  display: flex; align-items: center; justify-content: center;}
.st-key-bigmic [data-testid="stAudioInputActionButton"] svg {width: 3.6rem; height: 3.6rem; color: #fff; fill: #fff;}
.st-key-bigmic [data-testid="stAudioInputActionButton"]:focus-visible {outline: 4px solid #22332A; outline-offset: .9rem;}
.st-key-bigmic [data-testid="stAudioInput"] > div:last-of-type:has([aria-label="Record"]) > div:has([data-testid="stAudioInputWaveSurfer"]),
.st-key-bigmic [data-testid="stAudioInput"] > div:last-of-type:has([aria-label="Record"]) > [data-testid="stAudioInputWaveformTimeCode"] {display: none;}
.st-key-bigmic [data-testid="stAudioInput"] > div:last-of-type > div:has([data-testid="stAudioInputWaveSurfer"]) {width: 80%; flex: none; margin-top: .8rem;}
/* Once something is recorded, keep one button: the recording is already being read. */
.st-key-bigmic [data-testid="stAudioInput"]:has([aria-label="Play"]) [data-testid="stAudioInputActionButton"]:not([aria-label="Record"]) {display: none;}
.st-key-bigmic [data-testid="stAudioInput"]:has([aria-label="Play"]) [aria-label="Record"] {pointer-events: none; opacity: .55;}
/* If a recording does not reach us, say so in the person's language, not Streamlit's English. */
.retry {display: none;}
.st-key-bigmic:has([aria-label="Reset"]) .tap {display: none;}
.st-key-bigmic:has([aria-label="Reset"]) .retry {display: block; margin-top: .6rem;}
.st-key-bigmic [data-testid="stAudioInput"] > div:last-of-type:has([aria-label="Reset"]) > div:has([data-testid="stAudioInputWaveSurfer"]),
.st-key-bigmic [data-testid="stAudioInput"] > div:last-of-type:has([aria-label="Reset"]) > [data-testid="stAudioInputWaveformTimeCode"] {display: none;}

/* Four ways to ask, two by two */
.st-key-ways {display: grid !important; grid-template-columns: 1fr 1fr; gap: .6rem;}
.st-key-ways > * {width: 100% !important; min-width: 0;}
.st-key-ways .stButton, .st-key-ways button {width: 100%; height: 100%; min-height: 3.6rem;}
.st-key-ways button, .st-key-ways button * {white-space: normal !important; overflow: visible; text-overflow: clip; line-height: 1.3;}
.st-key-nomic, .st-key-guide_off {display: none;}
.st-key-choices button {min-height: 4rem; border: 2px solid #A9CDB6;}
.st-key-choices button p {font-size: 1.35rem; font-weight: 700;}
.hear {text-align: center;}
.hear button {border: 1px solid #A9CDB6; background: #fff; color: #34704F; font: inherit; font-weight: 600;
  border-radius: 2rem; padding: .55rem 1.2rem; cursor: pointer;}
.hear.on button {background: #34704F; color: #fff;}

/* The voice guide: a bar at the bottom of the normal page */
.bv-bar {position: fixed; left: 0; right: 0; bottom: 0; z-index: 999999; display: flex; align-items: stretch; justify-content: center;
  box-shadow: 0 -6px 24px rgba(34, 51, 42, .18); border-radius: 1.4rem 1.4rem 0 0; overflow: hidden;}
.bv-bar button {border: 0; font: inherit; font-family: inherit; cursor: pointer;}
.bv-all {flex: 1; background: #34704F; color: #fff; display: flex; align-items: center; justify-content: center; gap: .8rem;
  min-height: 5.6rem; padding: .8rem 1rem;}
.bv-all i {font-style: normal; font-size: 2.1rem; line-height: 1;} .bv-all b {font-size: 1.15rem; line-height: 1.4; text-align: left;}
.bv-stop {width: 6.4rem; padding: .5rem; background: #EAF4EC; color: #22332A; font-size: .92rem !important; font-weight: 700; line-height: 1.35;}
[data-state="listening"] .bv-all {background: #B4483B;} [data-state="thinking"] .bv-all {background: #4A5A50;}
[data-state="listening"] .bv-all i {animation: bv 1.2s ease-in-out infinite;} @keyframes bv {50% {transform: scale(1.22);}}
.bv-on body {cursor: pointer;} .bv-on [data-testid="stMainBlockContainer"], body:has(.bv-offer) [data-testid="stMainBlockContainer"] {padding-bottom: 8rem;}
.st-key-headbar [data-testid="stSelectbox"] * {font-size: .88rem;}

/* The donate card */
.st-key-donate button {justify-content: flex-start; text-align: left; padding: 1rem 1.2rem; border-radius: 20px;
  background: #fff; border: 1.5px solid #C5DFCD;}
.st-key-donate button p {line-height: 1.5;}
.st-key-donate button strong {font-size: 1.1rem; font-weight: 700; color: #34704F;}
.st-key-donate button strong:first-child {font-size: 1.3rem; color: #22332A;}
.st-key-donate button [data-testid="stIconMaterial"] {font-size: 2rem; width: 2rem; height: 2rem; color: #34704F; margin-right: .5rem;}

/* The private alert channel */
.channel {user-select: all; -webkit-user-select: all; overflow-wrap: anywhere; text-align: center; font-size: 1.15rem; font-weight: 700;
  padding: .9rem 1rem; border-radius: 16px; background: #EAF4EC; border: 1.5px dashed #34704F;}

/* Progress of a request */
.steps {margin: .4rem 0 .6rem !important; padding: 0 0 0 .3rem !important; list-style: none;}
.steps li {margin: 0 !important; display: flex; gap: .9rem; align-items: flex-start; padding-bottom: 1.1rem; position: relative; color: #65796D;}
.steps li:not(:last-child)::before {content: ""; position: absolute; left: .85rem; top: 1.7rem; bottom: 0; width: 3px; margin-left: -1.5px; background: #D3E6D9;}
.steps li.done:not(:last-child)::before {background: #34704F;}
.steps i {flex: none; width: 1.7rem; height: 1.7rem; border-radius: 50%; border: 3px solid #D3E6D9; background: #FBFCF8;
  font-style: normal; color: #fff; display: flex; align-items: center; justify-content: center; font-size: .95rem; font-weight: 700;}
.steps .done i {background: #34704F; border-color: #34704F;}
.steps .now i {border-color: #34704F; box-shadow: 0 0 0 .3rem #DDEEE2;}
.steps .done, .steps .now {color: #22332A;}
.steps .now {font-weight: 700;}
</style>""")


def hello(title, text):
    st.html(f'<div class="hello"><b>{title}</b>{text}</div>')


def channel(lang, person, **ids):
    """The private alert channel, and a test message so people can see that it works."""
    s = st.session_state
    # Plain HTML needs no extra download; one tap selects it all for copying.
    st.html(f'<div class="channel" translate="no">{person["topic"]}</div>')
    with st.container(horizontal=True):
        st.link_button(t(lang, "open_ntfy"), f"https://ntfy.sh/{person['topic']}", icon=":material/open_in_new:")
        if st.button(t(lang, "test_btn"), icon=":material/notifications:", key=f"test_{person['topic']}"):
            s.tests = s.get("tests", 0) + 1
            result = notify("test", person, "test", **ids) if s.tests <= 5 else "failed"
            s.test_result = {"sent": "test_ok", "simulated": "test_off"}.get(result, "test_fail")
    if s.get("test_result"):
        st.info(t(lang, s.pop("test_result")))


def privacy(lang):
    st.caption("🔒 " + t(lang, "privacy"))
    with st.expander(t(lang, "privacy_more")):
        st.markdown(t(lang, "privacy_list"))


@st.cache_resource
def usage():
    return Counter()


def within_limit():
    """Protects the Sarvam credits on a public link: 40 turns per visit, DAILY_LIMIT for everyone together."""
    s = st.session_state
    s.calls = s.get("calls", 0) + 1
    usage()[india_today()] += 1
    return s.calls <= 40 and usage()[india_today()] <= int(os.environ.get("DAILY_LIMIT", "300"))


def both_names(code):
    """தமிழ் - Tamil: people find their language in their own script or in English."""
    english, own = ALL_LANGUAGES[code]
    return own if own == english else f"{own} - {english}"


def language_bar(key, current="en-IN"):
    """Choose a language from the list, or by saying it. Everything on the page follows."""
    s = st.session_state
    if f"switch_{key}" in s:
        s[key] = s.pop(f"switch_{key}")
    s.setdefault(key, current if current in LANGUAGES else "en-IN")

    def chosen():
        s[f"chosen_{key}"] = True

    with st.container(horizontal=True, vertical_alignment="center", horizontal_alignment="distribute", gap="xxsmall",
                      key="headbar"):
        with st.container(key="logo", width="content"):
            st.html(f'<div class="brand"><img src="{LOGO}" alt=""><div>BloodVoice'
                    f'<small>{t(s[key], "tagline")}</small></div></div>', width="content")
            # An invisible button over the logo: the way home, on every page.
            st.button(t(s[key], "home"), key="logo_home", on_click=_start_over, args=(s[key],))
        with st.container(horizontal=True, vertical_alignment="center", gap="xxsmall", width="content"):
            lang = st.selectbox("🌐", list(LANGUAGES), key=key, format_func=both_names, on_change=chosen,
                                label_visibility="collapsed", width=178)
            turn = s.setdefault(f"turn_{key}", 0)
            # The key changes after each recording, so the box closes by itself.
            with st.popover("🎤", help=t(lang, "say_lang"), key=f"say_{key}{turn}", on_change="rerun"):
                st.write(t(lang, "say_lang"))
                audio = st.audio_input(t(lang, "say_lang_help"), key=f"mic_{key}{turn}")
    if audio:
        with st.spinner(t(lang, "thinking")):
            try:
                found = spoken_language(get_client(), audio.getvalue(), audio.name) if within_limit() else None
            except Exception as e:
                print("Language not recognised:", e)
                found = None
        s[f"turn_{key}"] += 1
        if found:
            s[f"switch_{key}"] = found
            chosen()
        else:
            s.lang_problem = True
        st.rerun()
    if s.pop("lang_problem", None):
        st.warning(t(lang, "lang_unclear"))
    return lang


def saved_language(table, row):
    """The language bar on a private page. A change is saved, so later messages use it too."""
    lang = language_bar(f"lang_{table}{row['id']}", row["language"])
    if lang != row["language"]:
        db.update(table, row["id"], language=lang)
        st.rerun()
    home(lang)
    return lang


def go(**params):
    st.query_params.clear()
    st.query_params.update(params)
    st.rerun()


def bad_link():
    lang = language_bar("language", browser_language())
    st.error(t(lang, "bad_link"))
    home(lang)


def _to_start(lang):
    st.query_params.clear()
    st.session_state.update(page="need", language=lang, speak_news=False)


def _start_over(lang):
    """The logo: back to the first page, from anywhere, with a fresh start."""
    _to_start(lang)
    for k in TALK:
        st.session_state.pop(k, None)
    st.session_state.turn = st.session_state.get("turn", 0) + 1


def home(lang, place="top"):
    """The way back, on every page. A callback, so it also works on pages that show only once."""
    st.button(t(lang, "home"), type="tertiary", icon=":material/arrow_back:", key=f"home_{place}",
              on_click=_to_start, args=(lang,))


# ---------- Asking for blood ----------

TALK = ("chat", "req", "question", "asking", "voice", "voices", "shown", "stage", "quiet", "unclear", "mode", "open", "lost", "half", "panel")


@st.cache_resource
def unfinished():
    return {}


def keep_going():
    """A phone call, or a look at another app, can cut the connection, and then Streamlit forgets the conversation.
    So for 30 minutes we remember the details so far (never the words), only in memory, and carry on from there.
    The link holds a secret code. It works only in the same kind of browser, in case the link is shared."""
    s, kept, now = st.session_state, unfinished(), time.time()
    for code in [c for c, x in list(kept.items()) if now - x["at"] > 1800]:
        kept.pop(code, None)
    browser, code = st.context.headers.get("User-Agent"), st.query_params.get("c")
    if s.get("chat"):
        if any((s.get("req") or {}).values()) and not s.get("stage"):
            if "code" not in s:
                s.code = st.query_params["c"] = secrets.token_urlsafe(12)
            kept[s.code] = {"at": now, "browser": browser, "language": s.chat_language, "turn": s.turn,
                            "req": dict(s.req), "half": s.get("half"), "mode": s.get("mode")}
    elif "code" in s:  # finished, or started again
        kept.pop(s.pop("code"), None)
        st.query_params.pop("c", None)
    elif code and (old := kept.get(code)) and old["browser"] == browser:
        lang, half = old["language"], old["half"] or (None, None)
        words, asking = reply(old["req"], lang, first=False, guided=old["mode"] == "voice", half=half)
        s.update(code=code, req=dict(old["req"]), half=half, turn=old["turn"], switch_language=lang, chosen_language=True,
                 chat_language=lang, chat=[("assistant", words)], asking=asking, question=words if asking else "")
        if old["mode"]:
            s.mode = old["mode"]
        if old["mode"] == "voice":  # ask again aloud, and listen
            s.turn += 1
            try:
                s.voice = spoken(lang, words)
            except Exception as e:
                print("Voice failed:", e)
    elif code:
        st.query_params.pop("c", None)


@st.cache_data(ttl=86400, max_entries=300, show_spinner=False)
def spoken(lang, words):
    """The same sentence is made only once in each voice, so common questions are answered without waiting."""
    return speak(get_client(), words, lang, "mp3")


def say(lang, words, asking=None, question=None, said=None):
    """BloodVoice speaks. `question` is what we now wait for an answer to; empty when we have everything."""
    s = st.session_state
    try:
        s.voices, s.voice = None, spoken(lang, words)
    except Exception as e:
        print("Voice failed:", e)
        s.voice = None  # the written words are enough to carry on
    s.asking, s.question = asking, words if question is None else question
    s.chat = s.get("chat", []) + ([("user", said)] if said else []) + [("assistant", words)]
    s.chat_language = lang


def ask_language():
    """The voice guide starts here: which language? Asked in three, as we do not know yet."""
    s = st.session_state
    s.stage, s.asking = "language", None
    s.question = "\n\n".join(WHICH_LANGUAGE.values())
    s.chat = [("assistant", s.question)]
    s.voice, s.voices = None, []
    for code, words in WHICH_LANGUAGE.items():
        try:
            s.voices.append(spoken(code, words))
        except Exception as e:
            print("Voice failed:", e)


def other_way(lang, way, said=None):
    """They would rather type, or show the slip: leave the voice guide and open that box."""
    s = st.session_state
    for k in ("mode", "stage", "req", "unclear", "quiet"):
        s.pop(k, None)
    s.open = way
    s.chat = []
    say(lang, SAY[lang]["type_here" if way == "type" else "photo_here"], said=said)


def hear_language(lang, audio):
    s = st.session_state
    try:
        found = spoken_language(get_client(), audio.getvalue(), audio.name)
    except Exception as e:
        print("Language not recognised:", e)
        found = None
    s.unclear = 0 if found else s.get("unclear", 0) + 1
    if not found and s.unclear < 2:
        s.chat_language = lang
        return ask_language()
    if found:
        s.switch_language, s.chosen_language = found, True
    s.stage, s.chat, s.unclear = "ask", [], 0
    say(found or lang, SAY[found or lang]["ask_request"])


def take_turn(lang, audio=None, typed="", slip=None, choice=None):
    """One turn of the conversation: understand what was said or shown, then reply aloud."""
    s = st.session_state
    old = s.get("req") or {}
    if old and not s.get("question"):  # keep changes made on the screen before speaking
        old = dict(s.get("shown") or old)
    if not within_limit():
        s.problem = t(lang, "busy")
        return
    if s.get("stage") == "language" and audio:
        return hear_language(lang, audio)
    try:
        client = get_client()
        ready, meant = bool(old) and not s.get("question"), None
        if choice:  # tapped, not spoken: nothing to work out
            said, new = choice
        elif slip:
            said = "📄 " + t(lang, "slip_sent")
            try:
                new = read_slip(client, slip.getvalue(), slip.type == "application/pdf", hospitals=NAMES)
            except Exception as e:
                print("Slip not read:", e)
                new = clean({})
        else:
            # In the middle of a conversation we know the language, unless it is only the browser's default.
            known = lang if s.get("chat") and (s.get("chosen_language") or old or lang != "en-IN") else "unknown"
            said, heard = (typed, written_in(typed, lang)) if typed else transcribe(client, audio.getvalue(), audio.name, known)
            print(f"Heard {len(said.split())} words in {heard}")  # never the words themselves
            # Follow the language of the first message, unless they have already picked one.
            if typed:  # the letters show it, so follow them at any time
                if heard != lang:
                    lang = s.switch_language = heard
            elif not old and heard in LANGUAGES and not s.get("chosen_language") \
                    and (heard != "en-IN" or len(said.split()) > 2):  # "yes" or "OK" alone does not mean English
                lang = s.switch_language = heard
            if ready and said.strip():  # first of all: is it a yes?
                meant = yes_or_no(client, s.chat[-1][1], said, "They agree that the details are right",
                                  "They disagree, are unsure, or want to change something")
            # A short yes has no details to look for. "Yes, but make it 3 units" does.
            only_yes = meant and len(said.split()) <= 3 and not any(c.isdigit() for c in said)
            new = extract_request(client, said, s.get("question", ""), NAMES, AREA_NAMES, s.get("asking")) \
                if said.strip() and not only_yes else clean({})
        half, heard_half = s.get("half") or (None, None), (None, None)
        if not old:
            half = (None, None)
        if not (choice or slip or new["blood_group"] or old.get("blood_group")):  # "O group", or only "Positive"
            heard_half = group_parts(said, s.get("asking") == "blood_group")
            half = tuple(now or before for now, before in zip(heard_half, half))
            if all(half):
                new = {**new, "blood_group": "".join(half)}
        s.half = (None, None) if new["blood_group"] else half
        if s.get("asking") == "area" and new["hospital"] and not new["area"] and match_name(new["hospital"], AREA_NAMES):
            new = {**new, "area": new["hospital"], "hospital": None}
        if s.get("asking") == "hospital" and typed and not new["hospital"]:
            new = {**new, "hospital": plain_hospital(typed, AREAS)}
        s.req, unclear = settle(merge(old, new), HOSPITALS, AREAS)
        nothing = not any(new[k] for k in KEYS) and not any(heard_half)
        if ready and any(s.req[k] != old[k] for k in KEYS):
            meant = None  # something changed, so read it back and ask again
        if not ready and s.get("stage") == "ask" and nothing and said.strip():
            way = which_way(client, s.question, said)
            if way in ("type", "photo"):
                return other_way(lang, way, said)
            meant = None if way is None else way == "speak"
        guided = s.get("mode") == "voice"
        again = {"hospital": SAY[lang]["no_hospital"].format(names=", ".join(NAMES)),
                 "area": SAY[lang]["no_area"].format(names=", ".join(AREA_NAMES))}.get(unclear, "")
        if again and missing_fields(s.req)[0] != unclear:
            again = ""  # another detail comes first
        just = {k: s.req[k] if new[k] else None for k in new} if guided else None
        words, asking = reply(s.req, lang, not old, nothing and not meant, bool(slip), guided, just, again, s.half)
    except Exception as e:
        print("Turn failed:", e)
        s.problem = str(e) if "SARVAM_API_KEY" in str(e) else t(lang, "sorry")
        return
    guided, phrase = s.get("mode") == "voice", SAY[lang]
    s.unclear = s.get("unclear", 0) + 1 if nothing and meant is None else 0
    s.quiet = s.get("quiet", 0) + 1 if not said.strip() else 0
    said = said.strip() or "…"
    if ready and not slip and meant:
        shown = s.get("shown") or {}  # what is on the screen, with any changes made there
        if not missing_fields(shown) and shown["component"] != "plasma":
            s.place = shown
            return
    if guided and (s.quiet >= 2 or s.unclear >= 4):  # do not keep listening to an empty room
        return say(lang, phrase["waiting"], s.get("asking"), s.get("question", ""), said)
    if ready and nothing and meant is not True:
        return say(lang, phrase["change_what" if meant is False else "unsure"], None,
                   phrase["change_what"] if meant is False else "", said)
    if s.get("stage") == "ask":
        if nothing and meant is None:
            return say(lang, f"{phrase['again']} {phrase['ask_request']}", said=said)
        s.stage = None
        if meant is False:
            s.pop("mode", None)
            s.pop("req", None)
            return say(lang, phrase["no_request"], said=said)
    s.lost = s.get("lost", 0) + 1 if again else 0
    if guided and s.lost >= 3:  # we are not getting anywhere: stop listening, and wait for a touch
        s.lost, s.quiet = 0, 2
        return say(lang, phrase["waiting"], asking, s.get("question", ""), said)
    say(lang, words, asking, None if asking else "", said)


@st.cache_data(ttl=3600, show_spinner=False)
def welcome_voice(lang, words):
    """Made once an hour for each language and voice, not for every visitor. None if there is no sound."""
    try:
        return base64.b64encode(spoken(lang, words)).decode()
    except Exception as e:
        print("Welcome voice failed:", e)


def welcome(lang):
    """Say hello and what to do. Phones allow sound only after a first tap, so there is a button as well."""
    # Until someone picks a language we do not know what they understand, so greet in three.
    greeting = lang == "en-IN" and not st.session_state.get("chosen_language")
    sounds = [welcome_voice(*x) for x in (GREET.items() if greeting else [(lang, SAY[lang]["welcome"])])]
    if sounds := [x for x in sounds if x]:
        data = {"lang": lang, "sounds": sounds, "greeting": greeting,
                "touch": t(lang, "guide_touch"), "no": t(lang, "guide_no")}
        st.html(WELCOME.replace("LABEL", "🔊 " + t(lang, "listen")).replace("DATA", as_script(data)),
                unsafe_allow_javascript=True)


def as_script(data):
    return json.dumps(data).replace("<", "\\u003c")


class SampleSlip:
    """The made-up slip in samples/, in the shape of an uploaded file."""
    type = "image/png"

    @staticmethod
    def getvalue():
        return Path("samples/demo_slip.png").read_bytes()


def need_page(lang):
    s = st.session_state
    s.setdefault("turn", 0)
    chat = s.get("chat", [])
    if chat and s.chat_language != lang:  # language changed part-way: say the last thing again in the new one
        words, asking = reply(s.get("req") or {}, lang, first=False, guided=s.get("mode") == "voice",
                              half=s.get("half") or (None, None))
        if s.get("stage") in ("language", "ask"):  # picked from the list: no need to ask for the language
            s.stage, words = "ask", SAY[lang]["ask_request"]
            asking = words
        chat[-1], s.voice, s.voices, s.chat_language = ("assistant", words), None, None, lang
        s.question = words if asking else ""
        if s.get("mode") == "voice":
            s.turn += 1
            try:
                s.voice = spoken(lang, words)
            except Exception as e:
                print("Voice failed:", e)
    if not chat:
        st.html(f'<div class="welcome"><b>{t(lang, "hello")}</b>{t(lang, "hello_sub")}</div>')
        hear = st.container(key="hear")  # filled last, so nobody waits for the sound
    ready = chat and not s.question
    for who, words in chat[-2:] if ready else chat[-4:]:
        st.chat_message(who, avatar="static/logo.png" if who == "assistant" else "🙂").write(words)
    if chat and s.get("voice") and s.get("mode") != "voice":
        st.audio(s.voice, format="audio/mpeg", autoplay=True)
    if s.get("problem"):
        st.error(s.pop("problem"))

    if ready:
        confirm_request(lang)
    if placed := s.pop("place", None):  # they said yes to exactly what the screen showed
        place_request(lang, placed)
    if s.get("mode") == "tap" and s.get("asking"):
        tap_answer(lang, s.asking)

    # Big while we need the person to speak, small once the button to confirm matters more.
    with st.container(key="nomic" if s.get("mode") == "tap" or s.get("open") else "smallmic" if ready else "bigmic"):
        audio = st.audio_input(t(lang, "answer" if chat else "speak"), key=f"mic{s.turn}")
        under_mic = st.empty()  # the hint, then "one moment" while we work
        if not ready:
            under_mic.html(f'<div class="tap"><b>{t(lang, "answer" if chat else "speak")}</b>'
                           f'<span>{t(lang, "speak_sub")}</span></div>'
                           f'<div class="tap retry"><b>{t(lang, "sorry")}</b></div>')
    if s.get("mode") == "voice":
        paused = s.get("quiet", 0) >= 2 or s.get("unclear", 0) >= 4
        data = {"turn": f"{s.turn} {lang}", "auto": not paused, "stage": s.get("stage"), "stop": t(lang, "guide_off"),
                "sounds": [base64.b64encode(x).decode() for x in s.get("voices") or [s.get("voice")] if x],
                **{k: t(lang, f"guide_{k}") for k in ("speaking", "listening", "thinking", "idle")}}
        st.html(LISTEN.replace("DATA", as_script(data)), unsafe_allow_javascript=True)
        if st.button(t(lang, "guide_off"), type="tertiary", key="guide_off"):
            s.pop("mode")
            st.rerun()
    if not chat:
        other_ways(lang)
    if s.get("mode") == "voice":  # the same page, with only what matters for a conversation
        if audio:
            take_turn(lang, audio)
            s.turn += 1
            st.rerun()
        if not ready:
            with st.container(horizontal=True, horizontal_alignment="center", key="skips"):
                for way, label, icon in (("type", "rather_type", "keyboard"), ("photo", "scan", "photo_camera")):
                    if st.button(t(lang, label), icon=f":material/{icon}:", key=f"skip_{way}"):
                        other_way(lang, way)
                        s.turn += 1
                        st.rerun()
        return privacy(lang)
    # On the first page these open from the four buttons. Later they fold away under the conversation.
    sent = read = False
    if chat or s.get("panel") == "type":
        with st.expander(t(lang, "rather_type"), icon=":material/keyboard:", expanded="type" in (s.get("open"), s.get("panel"))), \
                st.form(f"typing{s.turn}", border=False):
            typed = st.text_input(t(lang, "type"))
            sent = st.form_submit_button(t(lang, "send"))
    if chat or s.get("panel") == "photo":
        with st.expander(t(lang, "scan"), icon=":material/description:", expanded="photo" in (s.get("open"), s.get("panel"))):
            st.caption(t(lang, "scan_help"))
            slip = st.file_uploader(t(lang, "scan_file"), type=["jpg", "jpeg", "png", "pdf"], key=f"slip{s.turn}")
            read = st.button(t(lang, "scan_send"), type="primary", disabled=not slip, key=f"read{s.turn}")
    example = sample = False
    if DEMO and not chat:
        with st.container(key="try", horizontal_alignment="center"):
            st.caption(t(lang, "try_it"), text_alignment="center")
            with st.container(horizontal=True, horizontal_alignment="center"):
                example = st.button(t(lang, "try_example"), icon=":material/play_arrow:")
                sample = st.button(t(lang, "try_slip"), icon=":material/description:")
        if example:
            typed = t(lang, "example")
        if sample:
            slip = SampleSlip
    read, sent = read or sample, sent or example
    if audio or (sent and typed.strip()) or read:
        hidden = s.get("open") or s.get("mode") == "tap"
        with (st if hidden else under_mic).container(horizontal_alignment="center"), st.spinner(t(lang, "reading" if read else "thinking")):
            s.pop("open", None)
            take_turn(lang, None if read else audio, typed.strip() if sent and not read else "", slip if read else None)
        s.turn += 1  # a fresh microphone, so the same recording is not sent twice
        st.rerun()
    if chat and st.button(t(lang, "restart")):
        for k in TALK:
            s.pop(k, None)
        s.turn += 1
        st.rerun()
    if not chat:
        with st.container(key="donate"):
            if st.button(f"**{t(lang, 'give')}**  \n**{t(lang, 'donate_sub')}**", icon=":material/volunteer_activism:",
                         width="stretch"):
                open_page("give")
    privacy(lang)
    if not chat and st.button(t(lang, "organiser"), type="tertiary", icon=":material/lock:"):
        open_page("organiser")
    if not chat:
        with hear:
            welcome(lang)


def other_ways(lang):
    """For people who cannot see the screen, cannot speak, or find it hard to tap."""
    s = st.session_state
    with st.container(horizontal=True, horizontal_alignment="center", key="ways"):
        if st.button(t(lang, "guide"), icon=":material/hearing:", key="guide", width="stretch"):
            s.mode = "voice"
            if s.get("chosen_language"):
                s.stage = "ask"
                say(lang, SAY[lang]["ask_request"])
            else:
                s.chat_language = lang
                ask_language()
            s.turn += 1
            st.rerun()
        if st.button(t(lang, "tap_mode"), icon=":material/touch_app:", key="tapping", width="stretch"):
            s.mode, s.req = "tap", clean({})
            say(lang, *reply(s.req, lang))
            s.turn += 1
            st.rerun()
        for way, label, icon in (("type", "rather_type", "keyboard"), ("photo", "scan", "description")):
            if st.button(t(lang, label), icon=f":material/{icon}:", key=f"way_{way}", width="stretch"):
                s.panel = None if s.get("panel") == way else way
                st.rerun()


def tap_answer(lang, asking):
    """Large buttons in place of speaking."""
    choices = {"blood_group": [(g, g) for g in BLOOD_GROUPS], "units": [(n, str(n)) for n in range(1, 9)],
               "component": [(c, COMPONENT[lang][c]) for c in COMPONENTS if c != "plasma"],
               "hospital": [(n, n) for n in NAMES], "area": [(n, n) for n in AREA_NAMES],
               "needed": [((india_today() + timedelta(days=n)).isoformat(), t(lang, key).capitalize())
                          for n, key in enumerate(("today", "tomorrow"))]}[asking]
    small = asking in ("blood_group", "units")

    def answer(label, value):
        take_turn(lang, choice=(label, clean({asking: value})))
        st.session_state.turn += 1
        st.rerun()

    with st.container(horizontal=small, horizontal_alignment="center", gap="small", key="choices"):
        for value, label in choices:
            if st.button(label, key=f"pick_{value}", width=76 if small else "stretch"):
                answer(label, value)
    if asking == "hospital":
        with st.form(f"other{st.session_state.turn}"):
            name = st.text_input(t(lang, "other_hospital"), max_chars=60)
            if st.form_submit_button(t(lang, "send")) and name.strip():
                answer(name.strip(), name)
    if asking == "needed":
        with st.form(f"day{st.session_state.turn}"):
            day = pick_day(lang, None)
            if st.form_submit_button(t(lang, "send")) and day:
                answer(day_words(lang, day.isoformat()), day.isoformat())


def pick_day(lang, value):
    return st.date_input(t(lang, "needed") if value else t(lang, "pick_day"), value=value, min_value=india_today(),
                         max_value=india_today() + timedelta(days=180), format="DD/MM/YYYY",
                         key=f"day_needed{st.session_state.turn}")


def open_page(name):
    st.session_state.page = name
    st.rerun()


def confirm_request(lang):
    s = st.session_state
    names = list(dict.fromkeys([*NAMES, s.req["hospital"]]))
    card = st.container(border=True)

    def pick(label, options, value, **kw):
        return st.selectbox(t(lang, label), options, index=options.index(value) if value else None,
                            placeholder=t(lang, "type_or_choose" if label == "hospital" else "choose"),
                            key=f"{label}{s.turn}{hospital if label == 'hospital_area' else ''}", **kw)

    with st.expander(t(lang, "change"), expanded=False):
        group = pick("group", BLOOD_GROUPS, s.req["blood_group"])
        units = st.number_input(t(lang, "units"), 1, 20, value=s.req["units"], key=f"units{s.turn}")
        component = pick("component", COMPONENTS, s.req["component"], format_func=COMPONENT[lang].get)
        hospital = pick("hospital", names, s.req["hospital"], accept_new_options=True)
        known = next((h for h in HOSPITALS if h["name"] == match_name(hospital, NAMES)), None)
        same = hospital == s.req["hospital"]
        area = known["area"] if known else pick("hospital_area", AREA_NAMES, s.req["area"] if same else None)
        day = pick_day(lang, date.fromisoformat(max(s.req["needed"], india_today().isoformat())))
    s.shown = clean({"blood_group": group, "units": units, "component": component,
                     "hospital": known["name"] if known else hospital, "area": area, "needed": day and day.isoformat()})
    with card:
        st.markdown(f"**{t(lang, 'your_request')}**")
        st.markdown(f"### {group or '?'} · {units or '?'} × {COMPONENT[lang].get(component, '?')}")
        st.markdown(f"📍 {s.shown['hospital'] or t(lang, 'choose') + ': ' + t(lang, 'hospital')}, "
                    f"{area or t(lang, 'choose') + ': ' + t(lang, 'hospital_area')}")
        st.markdown(f"🗓️ {t(lang, 'needed')}: **{day_words(lang, s.shown['needed']) or '?'}**")
        if component == "plasma":
            st.error(t(lang, "plasma"))
        elif s.get("mode") == "voice":
            pass  # they answer by voice, and must not press anything by accident
        elif st.button(t(lang, "alert"), type="primary", width="stretch",
                       disabled=bool(missing_fields(s.shown))):
            place_request(lang, s.shown)


def place_request(lang, req):
    s = st.session_state
    request_id = db.add_request(req["blood_group"], req["units"], req["component"], req["hospital"], lang,
                                req["area"], req["needed"])
    send_wave(request_id, PLACES)
    s.speak_news = s.get("mode") == "voice"
    unfinished().pop(s.pop("code", None), None)
    for k in (*TALK, "news"):
        s.pop(k, None)
    s.turn += 1
    go(q=db.get_request(request_id)["token"])


def tell_news(lang, event):
    """For someone who started by voice: say aloud what has changed."""
    s = st.session_state
    if s.get("news", (None,))[0] != event:
        try:
            s.news = event, spoken(lang, SAY[lang][event])
        except Exception as e:
            print("Voice failed:", e)
            s.news = event, None
    if s.news[1]:
        st.audio(s.news[1], format="audio/mpeg", autoplay=True)


@st.fragment(run_every=15)
def live_counts(request_id, lang):
    with st.container(horizontal=True):
        for label, n in zip(("alerted", "coming", "donated"), db.counts(request_id)):
            st.metric(t(lang, label), n)


@st.fragment(run_every=15)
def progress(request_id, was_open, lang):
    """Where the request has got to, refreshed by itself."""
    req = db.get_request(request_id)
    if not req or (req["status"] == "open") != was_open:
        st.rerun()
    alerted, coming, donated = db.counts(request_id)
    helped = coming + donated
    if st.session_state.get("speak_news"):
        tell_news(lang, "told_done" if not was_open else "told_coming" if helped else
                  "told_sent" if alerted else "told_nobody")
    steps = [(True, t(lang, "p_sent")),
             (alerted > 0, t(lang, "p_alerted").format(n=alerted)),
             (helped > 0, t(lang, "p_coming").format(n=helped) if helped else t(lang, "p_waiting")),
             (donated >= req["units"], t(lang, "p_donated").format(done=donated, units=req["units"])),
             (not was_open, t(lang, "p_complete"))]
    if not was_open:  # the family may close it because blood came from somewhere else
        steps = [step for step in steps if step[0]]
    current = next((i for i, (done, _) in enumerate(steps) if not done), None)
    st.html('<ul class="steps">' + "".join(
        f'<li class="{"done" if done else "now" if i == current else ""}"><i>{"✓" if done else ""}</i>'
        f'<span>{words}</span></li>' for i, (done, words) in enumerate(steps)) + "</ul>")


def place_line(req):
    return ", ".join(x for x in (req["hospital"], req["area"]) if x)


def track_page(token):
    """The family's private page for one request."""
    req = db.one("requests", "token", token)
    if not req:
        return bad_link()
    lang = saved_language("requests", req)
    is_open = req["status"] == "open"
    n = db.counts(req["id"])[0]
    hello(t(lang, "track"), t(lang, "closed_q") if not is_open else
          t(lang, "sent_ok").format(n=n) if n else t(lang, "nobody"))
    st.markdown(f"### {req['blood_group']} · {req['units']} × {COMPONENT[lang][req['component']]}")
    st.markdown(f"📍 {place_line(req)}")
    if req["needed"]:
        st.markdown(f"🗓️ {t(lang, 'needed')}: **{day_words(lang, req['needed'])}**")
    progress(req["id"], is_open, lang)
    if is_open:
        if st.button(t(lang, "solved"), type="primary", width="stretch"):
            updates.close(req)
            st.rerun()
        if st.button(t(lang, "more"), width="stretch"):
            if send_wave(req["id"], PLACES):
                st.rerun()
            st.info(t(lang, "more_none"))
        st.info(t(lang, "keep_page"))
        with st.expander(t(lang, "phone_updates")):
            st.write(t(lang, "ntfy"))
            channel(lang, req, request_id=req["id"])
    else:
        more = st.number_input(t(lang, "how_many"), 1, 20, value=1)
        if st.button(t(lang, "still"), width="stretch"):
            updates.reopen(req, more)
            send_wave(req["id"], PLACES)
            st.rerun()
    home(lang, "bottom")


# ---------- Volunteers ----------

def give_page(lang):
    hello(t(lang, "give_hello"), t(lang, "give_sub"))
    before = st.checkbox(t(lang, "before"))
    with st.form("register"):
        name = st.text_input(t(lang, "name"))
        sex = st.selectbox(t(lang, "sex"), ["M", "F", "O"], index=None, placeholder=t(lang, "choose"),
                           format_func=lambda x: t(lang, x))
        age = st.number_input(t(lang, "age"), 18, 65, value=None)
        weight = st.number_input(t(lang, "weight"), 30, 200, value=None)
        group = st.selectbox(t(lang, "my_group"), BLOOD_GROUPS, index=None, placeholder=t(lang, "choose"))
        area = st.selectbox(t(lang, "area"), [a["name"] for a in AREAS], index=None, placeholder=t(lang, "choose"))
        last = st.date_input(t(lang, "last"), value=None, max_value=india_today()) if before else None
        health = st.radio(t(lang, "health"), ["no", "yes"], index=None, format_func=lambda x: t(lang, x))
        st.caption(t(lang, "health_list"))
        consent = st.checkbox(t(lang, "consent"))
        done = st.form_submit_button(t(lang, "register"), type="primary", width="stretch")
    missing = st.empty()  # right under the button, where it will be seen
    home(lang, "bottom")
    privacy(lang)
    if not done:
        return
    if not all([name.strip(), sex, age, weight, group, area, health, consent]) or (before and not last):
        missing.error(t(lang, "fill"))
        return
    place = next(a for a in AREAS if a["name"] == area)
    # Only "clear" or "needs a check" is saved, never which condition.
    new_id = db.add_volunteer(name=name.strip(), sex=sex, age=age, weight_kg=weight, blood_group=group,
                              last_donation=last.isoformat() if last else None, medical_ok=int(health == "no"),
                              area=area, lat=float(place["lat"]), lon=float(place["lon"]), language=lang,
                              topic=db.new_topic())
    go(v=db.one("volunteers", "id", new_id)["token"])


def volunteer_page(token):
    """A volunteer's private page: accept, pause, or delete everything."""
    v = db.one("volunteers", "token", token)
    if st.session_state.pop("deleted", None):
        gone = st.session_state.get("deleted_lang", "en-IN")
        st.success(t(gone, "deleted"))
        return home(gone)
    if not v:
        return bad_link()
    lang = saved_language("volunteers", v)

    if v["status"] == "pending":
        hello(t(lang, "setup"), t(lang, "setup_sub"))
        st.markdown(t(lang, "setup_list"))
        st.write(t(lang, "ntfy"))
        channel(lang, v, volunteer_id=v["id"])
        if st.button(t(lang, "accept"), type="primary", width="stretch"):
            updates.accept(v)
            st.rerun()
        if st.button(t(lang, "not_now"), width="stretch"):
            updates.pause(v)
            st.rerun()
    elif v["status"] == "on":
        hello("BloodVoice", t(lang, "still_happy" if v["asked_on"] else "on"))
        if v["asked_on"] and st.button(t(lang, "still_yes"), type="primary", width="stretch"):
            updates.accept(v)
            st.rerun()
        if v["topic"]:
            channel(lang, v, volunteer_id=v["id"])
        if st.button(t(lang, "pause"), width="stretch"):
            updates.pause(v)
            st.rerun()
    else:
        hello("BloodVoice", t(lang, "off"))
        if st.button(t(lang, "resume"), type="primary", width="stretch"):
            updates.accept(v)
            st.rerun()

    if not v["medical_ok"]:
        st.warning(t(lang, "hold"))
    free = next_date(v)
    if free and free > india_today():
        st.info(t(lang, "rest_until").format(date=free.strftime("%d-%m-%Y")))
    st.info(t(lang, "keep_page"))
    privacy(lang)
    with st.expander(t(lang, "delete")):
        if st.button(t(lang, "delete_sure")):
            db.delete_volunteer(v["id"])
            st.session_state.update(deleted=True, deleted_lang=lang)
            st.rerun()


def reply_page(token):
    """Opened from the button inside an alert."""
    alert = db.one("alerts", "token", token)
    v = alert and db.one("volunteers", "id", alert["volunteer_id"])
    if not v:
        return bad_link()
    lang, req = saved_language("volunteers", v), db.get_request(alert["request_id"])
    _, coming, donated = db.counts(req["id"])

    def button(label, action, **kw):
        if st.button(t(lang, label), width="stretch", **kw):
            action(alert)
            st.rerun()

    if alert["reply"] == "donated":
        hello(t(lang, "care0_title"), t(lang, "care0_body"))
    elif alert["reply"] == "yes" and req["status"] == "open":
        hello(req["blood_group"], t(lang, "thanks_yes").format(hospital=place_line(req)))
        if req["needed"]:
            st.markdown(f"🗓️ {t(lang, 'needed')}: **{day_words(lang, req['needed'])}**")
        st.write(t(lang, "after_gave"))
        button("gave", updates.donated, type="primary")
        button("cannot_now", updates.say_no)
    elif req["status"] != "open" or coming + donated >= req["units"]:
        hello("BloodVoice", t(lang, "closed"))
        if alert["reply"] == "yes":
            st.write(t(lang, "already_gave"))
            button("gave", updates.donated)
    else:
        hello(t(lang, "need_title").format(group=req["blood_group"]), t(lang, "need_body").format(
            component=COMPONENT[lang][req["component"]], hospital=place_line(req), km=alert["km"],
            day=day_words(lang, req["needed"])))
        button("can", updates.say_yes, type="primary")
        if alert["reply"] == "no":
            st.info(t(lang, "thanks_no"))
        else:
            button("cannot", updates.say_no)
    st.link_button(t(lang, "pause"), f"/?v={v['token']}")


# ---------- Organiser ----------

def organiser_page(lang):
    pin = os.environ.get("ORGANISER_PIN", "").strip()
    if not pin:
        return st.info(t(lang, "pin_set"))
    entered = st.text_input(t(lang, "pin"), type="password", key="pin")
    if not hmac.compare_digest(entered.encode(), pin.encode()):
        if entered:
            st.error(t(lang, "pin_wrong"))
        return
    requests_tab, health_tab, messages_tab = st.tabs([t(lang, k) for k in ("tab_requests", "tab_health", "tab_messages")])
    with requests_tab:
        organiser_requests(lang)
    with health_tab:
        waiting = [v for v in db.volunteers() if not v["medical_ok"]]
        st.caption(t(lang, "health_note"))
        for v in waiting[:20]:
            if st.button(t(lang, "clear_one").format(name=v["name"], group=v["blood_group"]), key=f"clear{v['id']}"):
                db.update("volunteers", v["id"], medical_ok=1)
                st.rerun()
        if len(waiting) > 20:
            st.caption(t(lang, "and_more").format(n=len(waiting) - 20))
    with messages_tab:
        day = india_today()
        if os.environ.get("PUSH_MODE", "simulate") != "ntfy":
            day = st.date_input(t(lang, "test_day"), value=day, key="test_day")
        if st.button(t(lang, "run_due"), key="run_due"):
            st.success(t(lang, "run_done").format(n=updates.run_due(day)))
        rows = db.run("SELECT * FROM messages ORDER BY id DESC LIMIT 100")
        table(lang, [{"date": m["sent_on"], "kind": t(lang, "k_" + m["kind"].replace(" ", "_").replace("-", "_")),
                      "title": m["title"], "message": m["body"], "alert": t(lang, "d_" + m["delivery"])} for m in rows])


def table(lang, rows):
    st.dataframe([{t(lang, f"col_{k}"): v for k, v in row.items()} for row in rows], hide_index=True)


def organiser_requests(lang):
    reqs = db.requests()
    if not reqs:
        return st.caption(t(lang, "no_requests"))
    req = st.selectbox(t(lang, "request"), reqs, key="organiser_request", format_func=lambda r: (
        f"#{r['id']}  {r['blood_group']}  {r['units']} × {COMPONENT[lang][r['component']]}  "
        f"{place_line(r)}  {day_words(lang, r['needed'])}  ({t(lang, 's_' + r['status'])})"))
    if req["status"] == "open" and st.button(t(lang, "next_group")):
        n = send_wave(req["id"], PLACES)
        st.toast(t(lang, "n_more").format(n=n) if n else t(lang, "more_none"))
    live_counts(req["id"], lang)
    sent = db.alerts(req["id"])
    table(lang, [{"volunteer": a["name"] or t(lang, "removed"), "group": a["blood_group"], "km": a["km"],
                  "alert": t(lang, f"d_{a['delivery']}"), "reply": t(lang, f"r_{a['reply'] or 'waiting'}")} for a in sent])
    for a in (a for a in sent if a["reply"] == "yes"):
        if st.button(t(lang, "has_donated").format(name=a["name"]), key=a["token"]):
            updates.donated(a)
            st.rerun()
    _, skipped = plan(db.volunteers(), req, find_place(PLACES, req))
    with st.expander(t(lang, "skipped").format(n=len(skipped))):
        table(lang, [{"reason": t(lang, f"why_{reason}").format(n=n), "people": people}
                     for (reason, n), people in Counter(v["reason"] for v in skipped).most_common()])


# ---------- Start ----------

@st.cache_data(ttl=3600, show_spinner=False)
def hourly_follow_ups():
    """Runs at most once an hour, when someone has the app open."""
    return updates.run_due()


def browser_language():
    """Start in the language of the person's phone or computer, if the app has it."""
    return next((c for c in LANGUAGES if c[:2] == (st.context.locale or "")[:2].replace("or", "od")), "en-IN")


if DEMO:
    add_demo_volunteers()
hourly_follow_ups()
params = st.query_params
if "r" in params:
    reply_page(params["r"])
elif "q" in params:
    track_page(params["q"])
elif "v" in params:
    volunteer_page(params["v"])
else:
    page = st.session_state.get("page", "need")
    if page == "need":
        keep_going()
    lang = language_bar("language", browser_language())
    if page != "need":
        home(lang)
    if DEMO:
        st.caption(t(lang, "demo_note" if page == "give" else "demo_short"), text_alignment="center")
    {"need": need_page, "give": give_page, "organiser": organiser_page}[page](lang)
