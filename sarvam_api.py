"""All calls to Sarvam live here: Saaras (speech to text), Sarvam 105B (LLM), Bulbul (text to speech)."""
import base64
import os

from dotenv import load_dotenv
from sarvamai import SarvamAI

from extract import SYSTEM_PROMPT, parse_reply

load_dotenv()

STT_MODEL = "saaras:v4"
LLM_MODEL = "sarvam-105b"
TTS_MODEL = "bulbul:v4-flash"

# Voices that speak each language. More: https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/voices
SPEAKERS = {
    "ta-IN": "gokul_ta_narration",
    "hi-IN": "ritu_hi_customer",
    "en-IN": "simran_en_customer",
}


def get_client() -> SarvamAI:
    key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not key or key == "paste_your_key_here":
        raise RuntimeError("SARVAM_API_KEY is missing. Copy .env.example to .env and paste your key.")
    return SarvamAI(api_subscription_key=key)


def transcribe(client, audio: bytes, filename: str = "voice.wav"):
    """Audio (30 seconds or less) -> (text, language code). The language is detected automatically."""
    r = client.speech_to_text.transcribe(
        file=(filename, audio), model=STT_MODEL, mode="codemix", language_code="unknown"
    )
    return r.transcript, (r.language_code or "en-IN")


def extract_request(client, text: str) -> dict:
    """Free text in any language -> checked request fields."""
    r = client.chat.completions_v2(
        model=LLM_MODEL,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
    )
    return parse_reply(r.choices[0].message.content)


def speak(client, text: str, language: str) -> bytes:
    """Text -> WAV bytes."""
    if language not in SPEAKERS:
        language = "en-IN"
    r = client.text_to_speech.convert(
        text=text,
        language_code=language,
        model=TTS_MODEL,
        speaker=SPEAKERS[language],
        output_audio_codec="wav",
    )
    return base64.b64decode(r.audios[0])
