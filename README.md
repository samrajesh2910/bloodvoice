# BloodVoice

BloodVoice is an app that connects people who need blood with donors nearby.

I have wanted to build this for a long time, and AI has finally helped me start. I'm using Sarvam AI products to turn my idea into reality.

Many people find it hard to type or write, especially in an emergency. With BloodVoice, they can simply speak in English, Tamil or Hindi, and the app understands what they need and helps them find a donor.

Built for the Sarvam Year-End Hackathon 2026.

## Flow
1. **Volunteers register**: blood group, age, weight, area, last donation, health check and consent.
2. **Someone asks for blood** by voice or text. **Saaras** (`saaras:v4`) turns speech into text,
   **Sarvam 105B** (`sarvam-105b`) picks out the details, and **Bulbul** (`bulbul:v4-flash`) reads them back.
3. The person confirms the details.
4. **Rules, not AI, choose who is alerted.** Nearest volunteers first: 5 km, then 10 km, then 25 km.
5. Volunteers reply from the alert. Once a donation is recorded, their alerts stop until the gap has passed.

## Who is never alerted
| Rule | Whole blood / red cells | Platelets |
|---|---|---|
| Last donation | under 90 days (men), 120 days (women, other) | same |
| Weight | under 45 kg | under 50 kg |
| Age | outside 18-65, or first-time over 60 | outside 18-60 |
| Health | any listed condition, until an organiser checks | same |
| Blood group | whole blood: not the same group; red cells: not compatible | not the same group |

Plasma requests go to the blood bank. These rules follow the NBTC 2017 guidelines, simplified and sometimes stricter.
They are a first filter only: the blood bank makes the final decision.

## Run it
```
python -m venv .venv
.venv\Scripts\activate          # Windows. On Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # Mac/Linux: cp .env.example .env
```
In `.env`, add your key from https://indus.sarvam.ai/key-management and choose an ORGANISER_PIN. Then:
```
python hello_sarvam.py          # one quick call to check your key
python day1_check.py            # tests all three Sarvam products
python make_demo.py             # adds 150 made-up volunteers
streamlit run app.py
pytest                          # tests the rules, uses no credits
```
For real phone alerts, set `PUSH_MODE=ntfy`, register yourself, and subscribe to the channel shown using the
free ntfy app. The Reply button needs `APP_URL` to be a link your phone can open.

## Privacy
- Alerts contain no names. Volunteers' names appear only on the organiser page.
- The app saves whether a health check is needed, never which condition.
- The database (`data/app.db`) is not committed to GitHub. Demo volunteers and hospitals are made up.
