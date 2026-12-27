"""Everything that happens after an alert: replies, donations, closing a request, and follow-ups."""
from datetime import date, timedelta

import db
from push import notify
from rules import india_today, next_date

CHECK_IN_DAYS = 90      # ask volunteers this often whether they still want alerts
NO_ANSWER_DAYS = 14     # pause alerts if they do not answer
CARE_DAYS = (1, 3, 7)   # recovery messages after a donation, as well as one straight away
KEEP_DAYS = 30          # delete closed requests after this


def accept(volunteer, today=None):
    db.update("volunteers", volunteer["id"], status="on", asked_on=None,
              checked_in=(today or india_today()).isoformat())


def pause(volunteer):
    db.update("volunteers", volunteer["id"], status="off", asked_on=None)


def _tell_requester(request, key, today=None, **words):
    notify("requester update", request, key, f"q={request['token']}", request_id=request["id"], today=today, **words)


def say_yes(alert):
    """Returns False if enough people were already coming."""
    request = db.get_request(alert["request_id"])
    _, coming, donated = db.counts(request["id"])
    if request["status"] != "open" or coming + donated >= request["units"]:
        return False
    db.update("alerts", alert["id"], reply="yes")
    _tell_requester(request, "coming", coming=coming + 1, units=request["units"])
    return True


def say_no(alert):
    db.update("alerts", alert["id"], reply="no")


def donated(alert, today=None):
    """A volunteer (or an organiser) reports a donation. Closes the request once enough units are given."""
    today = today or india_today()
    alert = db.one("alerts", "id", alert["id"])
    volunteer = db.one("volunteers", "id", alert["volunteer_id"])
    if alert["reply"] == "donated" or not volunteer:
        return
    db.update("alerts", alert["id"], reply="donated", donated_on=today.isoformat(), care_day=0)
    db.update("volunteers", volunteer["id"], last_donation=today.isoformat())
    _care(volunteer, alert["request_id"], 0, today)
    request = db.get_request(alert["request_id"])
    if request["status"] == "open":
        done = db.counts(request["id"])[2]
        if done >= request["units"]:
            close(request, today)
        else:
            _tell_requester(request, "progress", today, done=done, units=request["units"])


def close(request, today=None):
    """Mark the need as met, then tell the family and every volunteer who might still travel."""
    if db.get_request(request["id"])["status"] != "open":
        return
    db.update("requests", request["id"], status="closed", closed_on=(today or india_today()).isoformat())
    _tell_requester(request, "met", today)
    for a in db.alerts(request["id"]):
        volunteer = db.one("volunteers", "id", a["volunteer_id"])
        if not volunteer or a["reply"] == "no" or (a["reply"] is None and volunteer["status"] != "on"):
            continue
        notify("request met", volunteer, "met_thanks" if a["reply"] == "donated" else "met_stop",
               volunteer_id=volunteer["id"], request_id=request["id"], today=today,
               group=request["blood_group"], hospital=request["hospital"])


def reopen(request, more):
    """The family still needs `more` units."""
    done = db.counts(request["id"])[2]
    db.run("UPDATE alerts SET reply = NULL WHERE request_id = ? AND reply = 'yes'", (request["id"],))
    db.update("requests", request["id"], status="open", closed_on=None, units=done + more)


def _care(volunteer, request_id, day, today):
    notify("donor care", volunteer, f"care{day}", f"v={volunteer['token']}", volunteer_id=volunteer["id"],
           request_id=request_id, today=today, date=next_date({**volunteer, "last_donation": today.isoformat()}
                                                              if day == 0 else volunteer).strftime("%d-%m-%Y"))


def run_due(today=None) -> int:
    """Send every follow-up that is due. Safe to run many times a day. Returns how many were sent."""
    today, sent = today or india_today(), 0
    for a in db.run("SELECT * FROM alerts WHERE reply = 'donated' AND care_day < ?", (CARE_DAYS[-1],)):
        volunteer = db.one("volunteers", "id", a["volunteer_id"])
        days = (today - date.fromisoformat(a["donated_on"])).days
        due = [d for d in CARE_DAYS if a["care_day"] < d <= days]
        if due and volunteer and volunteer["status"] == "on" and days <= CARE_DAYS[-1] + 7:
            _care(volunteer, a["request_id"], due[-1], today)  # only the latest, if some were missed
            db.update("alerts", a["id"], care_day=due[-1])
            sent += 1
    for v in db.volunteers():
        if v["status"] != "on":
            continue
        if v["asked_on"]:
            if (today - date.fromisoformat(v["asked_on"])).days >= NO_ANSWER_DAYS:
                pause(v)
        elif (today - date.fromisoformat(v["checked_in"])).days >= CHECK_IN_DAYS:
            notify("check-in", v, "checkin", f"v={v['token']}", volunteer_id=v["id"], today=today)
            db.update("volunteers", v["id"], asked_on=today.isoformat())
            sent += 1
    db.delete_closed_before((today - timedelta(days=KEEP_DAYS)).isoformat())
    return sent


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    print(f"{run_due()} follow-ups sent")
