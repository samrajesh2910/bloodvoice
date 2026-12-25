import os

from dotenv import load_dotenv
from sarvamai import SarvamAI

load_dotenv()
key = os.environ.get("SARVAM_API_KEY", "").strip()
if not key or key == "paste_your_key_here":
    raise SystemExit("Paste your key into .env first: SARVAM_API_KEY=...")

client = SarvamAI(api_subscription_key=key)
response = client.chat.completions_v2(
    model="sarvam-105b-conversations",
    messages=[{"role": "user", "content": "Say hello in English, Tamil and Hindi."}],
)
print(response.choices[0].message.content)
