"""Hear a few voices side by side and choose. Run: python voice_samples.py
The files go to voices/. To change a voice, edit VOICES in sarvam_api.py.
"""
from pathlib import Path

from sarvam_api import OTHER_PACE, PACE, get_client, speak
from talk import reply

V4, V3 = "bulbul:v4-flash", "bulbul:v3"
CHOICES = {
    "ta-IN": [(V3, "roopa"), (V3, "suhani"), (V3, "ishita"), (V4, "gokul_ta_narration")],
    "en-IN": [(V4, "aparna_en_companion"), (V4, "sanchita_en_companion"), (V4, "simran_en_therapist")],
    "hi-IN": [(V4, "roopa_hi_companion"), (V4, "suman_hi_companion"), (V4, "ritu_hi_customer_warm")],
}

if __name__ == "__main__":
    folder, client = Path("voices"), get_client()
    folder.mkdir(exist_ok=True)
    print("Pace:", PACE, "others:", OTHER_PACE)
    for lang, voices in CHOICES.items():
        words = reply({"blood_group": "O+", "units": 2, "component": "whole_blood"}, lang)[0]
        for n, voice in enumerate(voices, 1):
            file = folder / f"{lang[:2]}_{n}_{voice[1]}.mp3"
            try:
                file.write_bytes(speak(client, words, lang, "mp3", voice))
                print("Saved", file)
            except Exception as e:
                print("Skipped", voice[1], str(e)[:150])
