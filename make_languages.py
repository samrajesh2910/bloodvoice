"""Prepares the other 8 Indian languages with Sarvam. Run it once, then commit data/languages.

    python make_languages.py            all languages (a few minutes)
    python make_languages.py te-IN      just one

Sarvam 105B writes the translations. Sarvam Translate then turns the health and privacy sentences back into
English, so you can check them in data/languages/review.csv even if you don't read the language.
Run it again at any time: it only redoes sentences that are missing or whose English has changed.
"""
import csv
import json
import string
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from sarvam_api import ask_json, get_client
from talk import SAY
from texts import ALL_LANGUAGES, COMPONENT, T

FOLDER = Path("data/languages")
BUILT_IN = ("en-IN", "ta-IN", "hi-IN")
SCRIPTS = {"te-IN": (0x0C00, 0x0C7F), "kn-IN": (0x0C80, 0x0CFF), "ml-IN": (0x0D00, 0x0D7F), "mr-IN": (0x0900, 0x097F),
           "bn-IN": (0x0980, 0x09FF), "gu-IN": (0x0A80, 0x0AFF), "pa-IN": (0x0A00, 0x0A7F), "od-IN": (0x0B00, 0x0B7F)}
CHECK = ["ui.health", "ui.health_list", "ui.no", "ui.yes", "ui.consent", "ui.privacy", "ui.privacy_list", "ui.scan_help",
         "ui.thanks_yes", "ui.closed", "ui.care0_body", "ui.care1_body", "ui.care3_body", "ui.care7_body",
         "say.blood_group", "say.confirm", "say.+", "say.-"]

PROMPT = """Translate an Indian blood donation app from English into {language}, in {language} script.
The input is JSON: each key has "en" and a Hindi version, "hi", to show the meaning and tone.
Return one JSON object with exactly the same keys, each with only the {language} text.
Rules:
- Write warm, simple, everyday {language} that a worried family would understand. Not formal or literary.
- Keys starting with "say." are spoken aloud: write them the way people talk.
- Keep every placeholder such as {{hospital}} or {{n}} exactly as it is, in English letters.
- Keep line breaks and the "- " at the start of list lines.
- Keep Sarvam AI, ntfy, PIN, .env, ORGANISER_PIN, HIV and digits as they are.
- Medical meaning must stay exact: leave nothing out and add nothing.
- Do not assume whether the speaker or the listener is a man or a woman."""


def sentences(lang):
    return {**{f"ui.{k}": v for k, v in T[lang].items()}, **{f"say.{k}": v for k, v in SAY[lang].items()},
            **{f"component.{k}": v for k, v in COMPONENT[lang].items()}}


def blanks(text):
    return sorted(name for _, name, _, _ in string.Formatter().parse(text) if name)


def good(english, translated, code):
    """The right script, the same placeholders, and the same number of lines."""
    if not isinstance(translated, str) or not translated.strip():
        return False
    try:
        same_blanks = blanks(translated) == blanks(english)
    except ValueError:
        return False
    low, high = SCRIPTS[code]
    in_script = english in ("PIN",) or any(low <= ord(c) <= high for c in translated)
    return same_blanks and in_script and translated.count("\n") == english.count("\n")


def patiently(action):
    """Try up to 4 times, waiting longer each time (for rate limits and short failures)."""
    for wait in (3, 10, 25, None):
        try:
            return action()
        except Exception as e:
            if wait is None:
                print("   gave up on one step:", str(e)[:150])
                return None
            time.sleep(wait)


def translate(client, code, todo, english, hindi):
    """Translate in small groups, then retry whatever did not pass the checks one by one."""
    done, prompt = {}, PROMPT.format(language=ALL_LANGUAGES[code][0])

    def group(keys):
        text = json.dumps({k: {"en": english[k], "hi": hindi[k]} for k in keys}, ensure_ascii=False)
        answer = patiently(lambda: ask_json(client, prompt, text, reasoning_effort="low", max_tokens=4096)) or {}
        return {k: answer[k].strip() for k in keys if good(english[k], answer.get(k), code)}

    for size in (8, 1):
        left = [k for k in todo if k not in done]
        with ThreadPoolExecutor(4) as pool:
            for part in pool.map(group, [left[i:i + size] for i in range(0, len(left), size)]):
                done.update(part)
    return done


def main():
    codes = sys.argv[1:] or [c for c in ALL_LANGUAGES if c not in BUILT_IN]
    if unknown := [c for c in codes if c not in SCRIPTS]:
        raise SystemExit(f"Not available: {unknown}. Choose from {', '.join(SCRIPTS)}")
    client, english, hindi = get_client(), sentences("en-IN"), sentences("hi-IN")
    FOLDER.mkdir(parents=True, exist_ok=True)
    review_path = FOLDER / "review.csv"
    review = []
    if review_path.exists():
        with open(review_path, encoding="utf-8-sig", newline="") as f:
            review = [r for r in csv.reader(f)][1:]
    for code in codes:
        name, path = ALL_LANGUAGES[code][0], FOLDER / f"{code}.json"
        old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"words": {}, "english": {}}
        words = {k: v for k, v in old["words"].items() if old["english"].get(k) == english.get(k)}
        todo = [k for k in english if k not in words]
        print(f"{name}: {len(todo)} sentences to translate...")
        words.update(translate(client, code, todo, english, hindi))
        path.write_text(json.dumps({"words": words, "english": {k: english[k] for k in words}},
                                   ensure_ascii=False, indent=1), encoding="utf-8")
        missing = [k for k in english if k not in words]
        print(f"   {len(words)} of {len(english)} ready" + (f"; still in English: {', '.join(missing)}" if missing else ""))

        to_check = [k for k in CHECK if k in words and k in todo]

        def back(key):
            r = patiently(lambda: client.text.translate(input=words[key], source_language_code=code,
                                                        target_language_code="en-IN", model="sarvam-translate:v1"))
            return [name, key, english[key], words[key], r.translated_text if r else "(could not check)"]
        with ThreadPoolExecutor(4) as pool:
            rows = list(pool.map(back, to_check))
        review = [r for r in review if not (r[0] == name and r[1] in to_check)] + rows
        with open(review_path, "w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([["Language", "Key", "English", "Translation", "Translated back to English"], *review])
    print("\nDone. Open data/languages/review.csv and check that the last column means the same as the English.")


if __name__ == "__main__":
    main()
