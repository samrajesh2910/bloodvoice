# BloodVoice

BloodVoice connects people who need blood with donors nearby. Just speak in your own language. Built with Sarvam AI.

Built for the Sarvam Year-End Hackathon 2026. Track: Open Initiative.

**Status:** working prototype, in development 25-29 December 2026. All volunteers and hospitals are made up.
Messages are simulated by default.

## How it happens today

When a hospital asks a family to arrange blood, the search often falls on the family, at the worst possible time.

```mermaid
flowchart TD
    A[Hospital asks the family to arrange blood] --> B[Family calls friends and relatives]
    B --> C[Message is forwarded across WhatsApp groups]
    C --> D[Strangers call back, one by one]
    D --> E{Right group? Nearby?<br/>Donated recently? Healthy?}
    E -- No --> B
    E -- Yes --> F[Donor travels to the hospital]
    F --> G[The message keeps circulating<br/>after the need is met]
```

| Problem today | What BloodVoice does |
|---|---|
| The family has to type and explain the same details again and again | They say it once, in their own language |
| Details go missing or get mixed up in forwarded messages | The app asks for what is missing, reads it back, and waits for a yes |
| Everyone gets the message, whether or not they can donate | Only eligible volunteers get an alert, nearest first |
| Phone numbers and patient names spread to strangers | Alerts show only the blood group, hospital and distance |
| Donors keep calling or travelling after the need is met | Everyone is told as soon as the request is complete |
| Donors are forgotten once they have given | They get simple care messages for a week, and rest before the next alert |

## How BloodVoice works

```mermaid
flowchart TD
    A[Person speaks or types] --> B[Saaras: speech to text]
    S[Person scans the hospital slip] --> V[Document AI: reads the slip]
    V --> D
    B --> C[Sarvam 105B: finds the details]
    C --> D{Anything missing?}
    D -- Yes --> E[Bulbul asks one question aloud]
    E --> A
    D -- No --> F[Bulbul reads it back]
    F --> G[Person confirms]
    G --> H[Rules choose eligible volunteers]
    H --> I[Alert: within 5 km, then 10, then 25]
    I --> J[Volunteer says yes, donates, and taps 'I have donated']
    J --> K{Enough units?}
    K -- Not yet --> L[Family gets a progress update]
    K -- Yes --> M[Family and volunteers are told it is complete]
    J --> N[Donor gets care messages for a week]
```

**AI understands the person. Fixed rules make the safety checks.** Sarvam never decides who gets an alert.

| Sarvam product | Job |
|---|---|
| Saaras (`saaras:v4`) | Turns speech into text and detects the language |
| Sarvam 105B (`sarvam-105b`) | Finds the blood group, units, component and hospital, including in short answers such as "two" |
| Bulbul (`bulbul:v4-flash`, and `bulbul:v3` for Malayalam and Odia) | Speaks the questions and reads the details back |
| Document AI (Extract) | Reads a photo or PDF of the hospital slip: blood group, units, component and hospital only |
| Sarvam Translate | Translates health and privacy sentences back to English, so translations can be checked |

## Languages

English, Tamil, Hindi, Telugu, Kannada, Malayalam, Marathi, Bengali, Gujarati, Punjabi and Odia.

Choose a language from the list, say its name, or just start speaking: the screen, the voice and the messages all follow.
English, Tamil and Hindi are written by hand. The other eight are prepared by Sarvam 105B with `make_languages.py`,
which rejects any sentence that loses a detail such as the hospital name. Health and privacy sentences are translated
back to English in `data/languages/review.csv`. **They still need a native speaker's check before real use.**

## Hospital slips

The app asks people to cover names and phone numbers, removes hidden photo details such as location, and asks
Document AI for four fields only. What it reads is always shown and read back, because handwriting can be misread.

## Who gets an alert

A volunteer is alerted only after they **accept alerts** on their own page, and only if they pass every rule:

| Rule | Whole blood / red cells | Platelets |
|---|---|---|
| Since last donation | 90 days (men), 120 days (women, other) | same |
| Weight | 45 kg or more | 50 kg or more |
| Age | 18-65, first-time donors up to 60 | 18-60 |
| Health | no listed condition, or cleared by an organiser | same |
| Blood group | whole blood: same group; red cells: compatible | same group |

Plasma requests go to the blood bank. These rules follow the NBTC 2017 guidelines, simplified and sometimes stricter.
They are a first filter only: the blood bank makes the final decision.

## Messages

| When | Who | What |
|---|---|---|
| Someone needs blood nearby | Eligible volunteers | Alert, with yes or no |
| A volunteer says yes, or donates | Family | Progress update |
| Enough units are donated, or the family says so | Family, and volunteers who might still travel | Request complete |
| Straight after donating, then day 1, 3 and 7 | Donor | Fluids, rest, food, and when to call a doctor |
| Every 3 months | Volunteers | "Still happy to help?" No answer in 14 days pauses their alerts |

If a request was closed by mistake, the family can reopen it with one tap.
Care messages are general advice and do not replace a doctor.

## Privacy

- Details are used only to match blood requests with donors. They are never sold or used for anything else.
- Voice recordings and the person's words are not saved by the app. Only the confirmed details are.
- Sarvam AI processes voice, text and slips, and keeps uploaded slips for up to 45 days. The app does not save slips.
  If real alerts are on, ntfy.sh carries the messages, which contain no names.
- The app saves whether a health check is needed, never which condition.
- Volunteers can pause alerts or delete their details at any time from their own page.
- Closed requests are deleted after 30 days.
- The database is not committed to GitHub.

## Run it

```
python -m venv .venv
.venv\Scripts\activate          # Windows. On Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # Mac/Linux: cp .env.example .env
```

In `.env`, add your key from https://indus.sarvam.ai/key-management and choose an ORGANISER_PIN. Then:

```
python day1_check.py            # tests all three Sarvam products
python slip_check.py            # tests reading a hospital slip
python make_languages.py        # prepares the other 8 languages (run once, then commit data/languages)
python make_demo.py             # adds 150 made-up volunteers
streamlit run app.py
python updates.py               # sends follow-ups that are due (run daily)
pytest                          # tests the rules, uses no credits
```

For real phone messages, set `PUSH_MODE=ntfy`, register yourself, and subscribe to the channel shown using the
free ntfy app. Links in messages need `APP_URL` to be an address your phone can open.

## Fonts

Indian scripts use the Noto Sans family, included in `static/` under the SIL Open Font License.

## What's next

- Test with more voices, accents and background noise
- Telegram and WhatsApp alerts
- A public link anyone can try
