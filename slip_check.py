"""Tests slip reading with your key.

    python slip_check.py                    reads the made-up printed slip in samples/
    python slip_check.py samples/mine.jpg   reads your own photo or PDF (cover names and phone numbers)
"""
import sys
import time
from pathlib import Path

from sarvam_api import get_client, read_slip
from talk import reply

path = Path(sys.argv[1] if len(sys.argv) > 1 else "samples/demo_slip.png")
start = time.time()
found = read_slip(get_client(), path.read_bytes(), path.suffix.lower() == ".pdf",
                  hospitals=["Demo City Hospital", "Demo North Hospital", "Demo South Hospital"])
print(f"Read in {time.time() - start:.0f} seconds")
for field in ("blood_group", "units", "component", "hospital", "needed"):
    print(f"  {field:12} {found[field] or '(not found)'}")
print("The app would say:", reply(found, "en-IN", heard_nothing=not any(found.values()), slip=True)[0])
