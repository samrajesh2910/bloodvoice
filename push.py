"""Sends messages. PUSH_MODE=simulate only records them; PUSH_MODE=ntfy sends real ones through ntfy.sh.

Messages never include anyone's name.
"""
import os

import httpx

import db
from rules import find_place, india_today, next_wave, plan
from texts import COMPONENT, day_words, t


def notify(kind, person, key, link="", *, volunteer_id=None, request_id=None, today=None, urgent=False, **words):
    """Send one message in the person's language and keep a record. Returns sent, simulated or failed."""
    lang = person["language"]
    title, body = (t(lang, f"{key}_{part}").format(**words) for part in ("title", "body"))
    if kind == "alert" and os.environ.get("DEMO_DATA") == "1":
        title = f"[Demo] {title}"  # people can name real hospitals, and nobody should set off for a demo
    delivery = "simulated"
    if os.environ.get("PUSH_MODE", "simulate") == "ntfy" and person["topic"]:
        data = {"topic": person["topic"], "title": title, "message": body, "priority": 5 if urgent else 3}
        if link:
            url = f"{os.environ.get('APP_URL', 'http://localhost:8501').rstrip('/')}/?{link}"
            data["actions"] = [{"action": "view", "label": t(lang, "open"), "url": url}]
        try:
            httpx.post("https://ntfy.sh/", timeout=10, json=data).raise_for_status()
            delivery = "sent"
        except httpx.HTTPError as e:
            print("ntfy message failed:", e)
            delivery = "failed"
    db.insert("messages", sent_on=(today or india_today()).isoformat(), kind=kind, volunteer_id=volunteer_id,
              request_id=request_id, title=title, body=body, delivery=delivery)
    return delivery


def send_wave(request_id, places) -> int:
    """Alert the next nearest group of eligible volunteers. Nobody is alerted twice for one request."""
    request = db.get_request(request_id)
    _, coming, donated = db.counts(request_id)
    if request["status"] != "open" or coming + donated >= request["units"]:
        return 0
    ranked, _ = plan(db.volunteers(), request, find_place(places, request))
    wave = next_wave(ranked, {a["volunteer_id"] for a in db.alerts(request_id)}, request["units"])
    if os.environ.get("DEMO_DATA") == "1":
        # Demo only: the made-up volunteers must not crowd out a real person trying the app. Real sign-ups have a topic.
        done = {a["volunteer_id"] for a in db.alerts(request_id)} | {v["id"] for v in wave}
        wave += [v for v in ranked if v["topic"] and v["id"] not in done]
    for v in wave:
        token = db.new_token()
        alert_id = db.insert("alerts", request_id=request_id, volunteer_id=v["id"], token=token, km=v["km"])
        delivery = notify("alert", v, "need", f"r={token}", volunteer_id=v["id"], request_id=request_id, urgent=True,
                          group=request["blood_group"], component=COMPONENT[v["language"]][request["component"]],
                          hospital=", ".join(x for x in (request["hospital"], request["area"]) if x), km=v["km"],
                          day=day_words(v["language"], request["needed"]))
        db.update("alerts", alert_id, delivery=delivery)
    return len(wave)
