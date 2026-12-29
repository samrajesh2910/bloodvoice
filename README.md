# BloodVoice

*A voice for all*

**Ask for blood in your own language, just by speaking.** BloodVoice finds eligible volunteers nearby and alerts the
nearest first. Built with Sarvam AI.

**Try it: https://bloodvoice-demo.streamlit.app** (demo only: the volunteers and hospitals are made up)

**Watch the demo (2 min 37 s): https://youtu.be/qK35KDCDdPo**

Sarvam AI Year-End Hackathon 2026 · Open Initiative · My first app

<img src="docs/before_after.png" width="480" alt="Today, a family is stuck in a loop of calls and forwards. With BloodVoice, one request reaches the right donor">

## What it looks like

<img src="docs/screens.png" width="100%" alt="Four screens: asking for blood, checking the details, a volunteer asked in Tamil, and the family following each step">

## Why I am building this

Around 2017-18, a few like-minded people started a small effort to help families find blood. We were the donors too, and
we still donate at least three times a year. WhatsApp was just becoming common, so we made groups, gathered the requests
and validated each one before pressing send.

Almost a decade later, it is still hard. Families wait longer than they should. Some requests were never fulfilled. And
scammers have added one more headache for people already in distress.

BloodVoice is my attempt to bring what we did by hand to anyone, in their own language.

## Try it in one minute

No sign-up, key or PIN is needed. Every person and hospital in the demo is made up.

1. Open the app and tap **Try an example**, or tap the green microphone and say what you need. The demo hospitals are
   Demo City, Demo North and Demo South Hospital. Name any other hospital, and the app asks which area it is in.
2. Listen to the reply, check the details, and confirm.
3. Follow the request on its own page.

**More to try**

| Try this | What you should see |
|---|---|
| Tap **Try a sample slip** | Document AI reads a made-up hospital slip and fills in the details |
| Say or type *"I need A positive, 3 units at Demo Hospital"* | It asks what kind of blood, which Demo hospital and which day, instead of guessing |
| When it reads the details back, say *"Yes, but make it 2 units"* | It changes the units and asks again. Nobody is alerted yet |
| Choose another language beside the logo | The screen, the voice and the messages all change |
| Tap **I will tap, not speak** | The same request with large buttons |

**Want a real alert on your phone?** Tap **I want to donate**, sign up with a made-up name, blood group O+ and area Adyar,
subscribe in the free ntfy app, tap **Accept alerts**, and then try the example again.

## What it solves

| Today | With BloodVoice |
|---|---|
| The family repeats the same details to everyone | They say it once, in their own language |
| Details go missing in forwarded messages | The app asks for what is missing, reads it back, and waits for a yes |
| Everyone gets the message, whether or not they can donate | Only eligible volunteers are alerted, nearest first |
| Patient names and phone numbers spread to strangers | Alerts show only what is needed, where, when and how far |
| Donors keep calling after the need is met | Everyone involved is told when the request is complete |
| Donors are forgotten afterwards | They get simple care messages for a week, and rest before the next alert |

## Four ways to ask

| For someone who | BloodVoice offers |
|---|---|
| can speak | Tap the microphone and talk |
| cannot see the screen, or finds it hard to tap | **Voice guide:** touch anywhere, say your language, and answer by voice. It listens by itself and sends the alert only after a spoken yes |
| cannot speak | **Tap only:** large buttons for each answer |
| has the hospital slip, or prefers to write | Photo of the slip, or typing |

The voice guide and tap-only mode are designed for people with disabilities. They have not been tested with them yet.

## How it works

```mermaid
flowchart TD
    A["Speak"] --> B["Saaras: speech to text"]
    T["Type"] --> C
    S["Photo of the slip"] --> V["Document AI: reads the details"]
    B --> C["Sarvam 105B: finds the details"]
    C --> D{"Anything missing?"}
    V --> D
    D -- Yes --> E["Bulbul asks one question aloud"]
    E -- "They answer" --> C
    D -- No --> F["Bulbul reads it all back"]
    F --> P{"A clear yes? By button, or by voice with Prism"}
    P -- "No, or not sure" --> E
    P -- Yes --> H["Fixed rules choose eligible volunteers"]
    H --> I["Alert within 5 km, then 10, then 25"]
    I --> J["A volunteer says yes, then donates"]
    J --> K["The family sees each step"]
    J --> N["The donor gets care messages for a week"]
```

**AI understands the person. Fixed rules choose who is alerted.** The rules are plain Python, so every decision can be
explained and tested.

## The Sarvam products, and why each one is here

<img src="docs/sarvam_products.png" width="100%" alt="Which Sarvam product does what: Saaras hears, 105B understands, Bulbul speaks, Prism checks the yes, Document AI reads the slip, Translate and Mayura prepare the languages. Fixed rules choose the donors">

| Product | What it does in BloodVoice | Why we use it | Where |
|---|---|---|---|
| **Saaras** `saaras:v4` | Turns speech into text and recognises the language | A worried person should not have to type. People mix English into their own language, and Saaras is built for that | `transcribe` |
| **Sarvam 105B** `sarvam-105b` | Finds the blood group, units, component, hospital, area and day, even in short answers such as "two" | People do not speak in form fields. It finds the facts and must show the words each one came from. Our code drops anything the person did not say | `extract_request` |
| **Bulbul** `bulbul:v4-flash`, a voice made for each of the 11 languages | Welcomes the person, asks for what is missing, and reads the details back | A calm voice helps someone under stress, and makes the app usable without reading | `speak` |
| **Sarvam Prism** `sarvam-prism` | Decides whether a spoken answer was really a yes, and whether the person wants to speak, type or take a photo | It gives a probability, not just a word. If it is less than 80% sure of a yes, the app asks again and alerts nobody | `yes_or_no`, `which_way` |
| **Document AI** | Reads a photo or PDF of the hospital slip | The slip already has the answer, so the family need not explain medical words | `read_slip` |
| **Sarvam Translate and Mayura** | Help prepare the app's languages, and turn health and privacy sentences back into English | So a wrong health sentence can be noticed even by someone who cannot read that language | `make_languages.py` |

The first five are called from `sarvam_api.py` while someone uses the app. Translation is done beforehand.

**Where we chose not to use AI:** matching donors, distance, and the waiting time between donations.

**Keeping it light:** sentences already spoken are reused, simple answers skip the model's long thinking, and there is a
daily limit on the public link.

## Languages

English, Tamil, Hindi, Telugu, Kannada, Malayalam, Marathi, Bengali, Gujarati, Punjabi and Odia.

Choose from the list, or say the language's name: the screen, the voice and the messages all follow. Eight languages are
prepared by Sarvam 105B with `make_languages.py`, which rejects any sentence that loses a detail such as the hospital
name, or that is mixed with another language. Health and privacy sentences are translated back to English in `data/languages/review.csv`.
**All languages still need a native speaker's check before real use.**

## What has been tested

| Test | Result |
|---|---|
| Two real phones, 27 December: one asked for blood, the other got the alert, said yes and marked "I have donated" | Worked from start to finish. The family's page showed every step |
| Does it keep to what people say? 28 typed sentences in English, Tamil and Hindi, checked with Sarvam 105B (`detail_check.py`), 27 December | 28 of 28 right after fixes. The first run was 18 of 26, with **nothing made up** in either run |
| Is it a yes? 15 typed answers in English, Tamil and Hindi, checked with Prism | 12 as expected. **None was wrongly taken as a yes.** The 3 others were "wait a moment", taken as no |
| 16 spoken requests in one person's voice, checked with real Sarvam AI (`accuracy_test.py`), 28 December | 12 of 16 fully right. 44 of 50 details right, 5 missed, 1 wrong. **The blood group was right all 9 times it was said** |
| 8 slips, typed and handwritten, one photographed sideways, 28 December | 5 of 8 fully right. 32 of 37 details right, 4 missed, 1 wrong. **The blood group was right on all 8** |
| Rules, texts and browser scripts (`pytest`) | 154 automatic tests pass |

These are small tests of our own, so they show where we are, not how it will do for everyone. This is why the app reads
everything back, and a person always confirms before anyone is alerted.

**What is still weak:** Tamil or Hindi typed in English letters is sometimes missed, and the app asks again. No fluent
speaker has checked all the languages. It has not been tested with real patients, hospitals or people with disabilities.

## What people told us

We asked friends to try it, and swapped apps with fellow developers. Their feedback changed the app:

| What happened | What we changed |
|---|---|
| A friend said "Yes", and the app read back a different blood group. Nobody was alerted, because it asked again | It checks for a yes first, and keeps only the details the person really said |
| In Gujarati, the app kept asking for the blood group after "Positive" | It remembers half an answer, and asks only for the other half |
| A tester typed in Tamil and was answered in English | It replies in the language you type, at any point in the conversation |
| "I'm sorry you're going through this" did not give confidence | It now starts with "Got it. I'm here to help you reach volunteers nearby" |
| The ways to ask were hard to take in at a glance | They are laid out two by two |
| A phone call came in the middle of a request, and the app forgot everything | It carries on from the details so far, for up to 30 minutes |
| "Porur Ramachandra" was missed as a hospital, and then the app asked for its area | It takes the area from the hospital's name |

The idea for this section came from [Baxi](https://github.com/afreenorbit/baxi), a fellow hackathon project that listens
well to its users.

## Who gets an alert

A volunteer is alerted only after they **accept alerts** on their own page, and only if they pass every rule:

| Rule | Whole blood / red cells | Platelets |
|---|---|---|
| Since last donation | 90 days (men), 120 days (women, other) | same |
| Weight | 45 kg or more | 50 kg or more |
| Age | 18-65, first-time donors up to 60 | 18-60 |
| Health | no listed condition, or cleared by an organiser | same |
| Blood group | whole blood: same group; red cells: compatible | same group |

The rest period is checked for **the day the blood is needed**: today, or a later date for a planned surgery.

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
- The app does not save voice recordings, photos or the person's words. Only the confirmed details are saved.
- If the connection drops, for example during a phone call, the details so far (never the words) stay in memory for up to
  30 minutes, so the person can carry on.
- Sarvam AI processes voice, text and slips, and keeps uploaded slips for up to 45 days. The app asks people to cover
  names and phone numbers, and removes hidden photo details such as location.
- Alerts travel through ntfy.sh and contain no names. Anyone who knows a private channel name can read its alerts, so
  the name should not be shared.
- The app saves whether a health check is needed, never which condition.
- Volunteers can pause alerts or delete their details at any time. Closed requests are deleted after 30 days.

**Before any real use**, this needs a proper review of data protection and government guidelines, real hospital and
volunteer checks, and a permanent database.

## How it grew

| Day | What changed |
|---|---|
| **Day 1**, 25 Dec | Voice request, reply and matching in English, Tamil and Hindi |
| **Day 2**, 26 Dec | Hospital slips, 8 more languages, privacy, donor care messages, the leaf green design, and the live link |
| **Day 3**, 27 Dec | Real phone alerts, voice guide, tap-only mode, yes by voice with Prism, calmer voices, one-tap examples, the day blood is needed, any hospital by name and area, and fixes found by testing on real phones and by a friend |
| **Day 4**, 28 Dec | Accuracy tests with real recordings and handwritten slips, a voice made for each language, replies in the language you type, and fixes from testers |
| **Day 5**, 29 Dec | Carrying on after a phone call, a check that no language is mixed with another, blood group words in every language, and the demo video |

## Run it yourself

```
python -m venv .venv
.venv\Scripts\activate          # Windows. On Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # Mac/Linux: cp .env.example .env
```

In `.env`, add your key from https://indus.sarvam.ai/key-management and choose an ORGANISER_PIN. Then:

```
python make_demo.py             # adds 150 made-up volunteers
streamlit run app.py
```

| Command | What it does |
|---|---|
| `python day1_check.py` | Tests speech, understanding and voice |
| `python slip_check.py` | Tests reading a hospital slip |
| `streamlit run accuracy_test.py` | Accuracy test with real recordings and made-up slips |
| `python detail_check.py` | Checks that Sarvam 105B keeps to what people really said |
| `python prism_check.py` | Shows how Prism judges real answers |
| `python voice_samples.py` | Makes voice samples to compare |
| `python make_languages.py` | Prepares the other 8 languages |
| `python updates.py` | Sends follow-ups that are due |
| `pytest` | Runs the automatic tests, without using credits |

Messages are only simulated until you set `PUSH_MODE=ntfy`. Links in messages need `APP_URL` to be an address your phone
can open.

## What's next

- Phone calls for volunteers without internet, with Sarvam Voice Agents
- WhatsApp alerts, with consent
- Checks to keep out false and scam requests
- Testing with people who cannot see, speak or tap easily
- Working with blood banks and existing volunteer groups

## Fonts

Indian scripts use the Noto Sans family, included in `static/` under the SIL Open Font License.
