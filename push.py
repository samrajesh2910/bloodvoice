"""Push alerts. PUSH_MODE=simulate only records them; PUSH_MODE=ntfy sends real ones through ntfy.sh.

A volunteer installs the free ntfy app and subscribes to their own private channel.
Alerts never include the patient's or the volunteer's name.
"""
import os

import httpx

import db
from rules import next_wave, plan
from texts import COMPONENT, t


def deliver(volunteer, request, km, token) -> str:
    """Return sent, simulated or failed."""
    if os.environ.get("PUSH_MODE", "simulate") != "ntfy" or not volunteer["topic"]:
        return "simulated"
    lang = volunteer["language"]
    try:
        httpx.post("https://ntfy.sh/", timeout=10, json={
            "topic": volunteer["topic"],
            "title": t(lang, "push_title").format(group=request["blood_group"]),
            "message": t(lang, "push_body").format(
                component=COMPONENT[lang][request["component"]], hospital=request["hospital"], km=km),
            "priority": 5,
            "actions": [{"action": "view", "label": t(lang, "push_button"),
                         "url": f"{os.environ.get('APP_URL', 'http://localhost:8501').rstrip('/')}/?r={token}"}],
        }).raise_for_status()
        return "sent"
    except httpx.HTTPError:
        return "failed"


def send_wave(request_id, hospitals) -> int:
    """Alert the next nearest group of eligible volunteers. Nobody is alerted twice for one request."""
    request = db.get_request(request_id)
    accepted = [a for a in db.alerts(request_id) if a["reply"] in ("yes", "donated")]
    if request["status"] != "open" or len(accepted) >= request["units"]:
        return 0
    place = next(h for h in hospitals if h["name"] == request["hospital"])
    ranked, _ = plan(db.volunteers(), request, place)
    wave = next_wave(ranked, {a["volunteer_id"] for a in db.alerts(request_id)}, request["units"])
    for v in wave:
        token = db.new_token()
        db.add_alert(request_id, v["id"], token, v["km"], deliver(v, request, v["km"], token))
    return len(wave)
