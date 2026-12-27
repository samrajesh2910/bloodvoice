"""See how sure Prism is about real answers. Run: python prism_check.py"""
from sarvam_api import SURE, get_client, which_way, yes_or_no
from talk import SAY

ANSWERS = {
    "en-IN": [("yes", True), ("yes that's right", True), ("no", False), ("no, change the hospital", False), ("umm wait", None)],
    "ta-IN": [("ஆமா", True), ("சரிதான்", True), ("இல்லை", False), ("இல்ல, ஹாஸ்பிடல் மாத்தணும்", False), ("இருங்க ஒரு நிமிஷம்", None)],
    "hi-IN": [("हाँ", True), ("जी सही है", True), ("नहीं", False), ("नहीं, अस्पताल बदलना है", False), ("एक मिनट रुकिए", None)],
}
WAYS = {
    "en-IN": [("speak", "speak"), ("I'll type", "type"), ("take a photo", "photo"), ("nothing, I'm fine", "no")],
    "ta-IN": [("பேசுறேன்", "speak"), ("டைப் பண்றேன்", "type"), ("ஃபோட்டோ எடுக்கிறேன்", "photo"), ("எதுவும் வேண்டாம்", "no")],
    "hi-IN": [("बोलकर", "speak"), ("टाइप करूँगा", "type"), ("फ़ोटो लूँगा", "photo"), ("कुछ नहीं चाहिए", "no")],
}
WORDS = {True: "yes", False: "no", None: "not sure, asks again"}

if __name__ == "__main__":
    client, right, wrong, total = get_client(), 0, 0, 0
    for lang, answers in ANSWERS.items():
        question = SAY[lang]["confirm"].format(amount="O+ 2", hospital="Demo City Hospital")
        for words, expected in answers:
            got = yes_or_no(client, question, words, "They agree that the details are right",
                            "They disagree, are unsure, or want to change something")
            total += 1
            right += got is expected
            wrong += got is True and expected is not True
            print(f"{lang[:2]}  {words:<32} -> {WORDS[got]}")
    print()
    for lang, answers in WAYS.items():
        for words, expected in answers:
            got = which_way(client, SAY[lang]["ask_request"], words)
            total += 1
            right += got == expected
            print(f"{lang[:2]}  {words:<32} -> {got or 'not sure, asks again'}")
    print(f"\n{right} of {total} as expected (sure at {SURE:.0%}). Wrongly taken as yes: {wrong}, which must be 0.")
