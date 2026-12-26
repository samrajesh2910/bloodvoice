"""Day 1 goal: prove all three Sarvam products work with your key.

    python day1_check.py                     Bulbul makes a Tamil request, Saaras reads it, 105B extracts it
    python day1_check.py samples/mine.wav    the same, with your own recording (30 seconds or less)
"""
import sys
from pathlib import Path

from sarvam_api import extract_request, get_client, speak, transcribe
from talk import reply as talk_reply

SAMPLE = "அவசரம். என் அப்பாவுக்கு ஓ பாசிட்டிவ் இரத்தம் இரண்டு யூனிட் வேண்டும். டெமோ சிட்டி ஹாஸ்பிடல்."


def main():
    client = get_client()
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
        audio, name = path.read_bytes(), path.name
    else:
        audio, name = speak(client, SAMPLE, "ta-IN"), "sample.wav"
        Path("samples/sample.wav").write_bytes(audio)
        print("1. Bulbul OK   -> samples/sample.wav")

    text, language = transcribe(client, audio, name)
    print(f"2. Saaras OK   -> [{language}] {text}")
    request = extract_request(client, text)
    print(f"3. 105B OK     -> {request}")
    reply, _ = talk_reply(request, language)
    Path("samples/reply.wav").write_bytes(speak(client, reply, language))
    print(f"4. Reply       -> {reply}\n                  (samples/reply.wav)")


if __name__ == "__main__":
    main()
