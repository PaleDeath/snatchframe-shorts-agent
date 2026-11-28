# Posting schedule: hourly slots on the half hour (IST), each Short takes the next free one at least 45 min ahead.
# Hourly (owner, 2026-11-19): volume matters and the streamers we clip are live late IST, so never hold Shorts for "peak" slots.
# Slots aim at US evening + India evening, where GTA 6 Shorts audiences are (assumption: re-check in Analytics
# > Audience > "When your viewers are on YouTube" once the channel has enough data).
#   python next_slot.py            -> prints the next free slot, e.g. "2026-11-20 07:30"
#   python next_slot.py --take ID  -> prints it AND records it as used by ID in work/post/slots.json
import json, sys
from datetime import datetime, timedelta
from pathlib import Path

SLOTS = [f"{h:02d}:30" for h in range(24)]
LOG = Path(__file__).resolve().parents[1] / "work/post/slots.json"


def next_free(now=None):
    now = now or datetime.now()
    used = json.loads(LOG.read_text()) if LOG.exists() else {}
    day = now.date()
    while True:
        for s in SLOTS:
            t = datetime.fromisoformat(f"{day} {s}")
            key = t.strftime("%Y-%m-%d %H:%M")
            if t >= now + timedelta(minutes=45) and key not in used:
                return key, used
        day += timedelta(days=1)


if __name__ == "__main__":
    key, used = next_free()
    if "--take" in sys.argv:
        used[key] = sys.argv[sys.argv.index("--take") + 1]
        LOG.write_text(json.dumps(used, indent=1))
    print(key)
    # self-check: a slot already taken is never returned twice
    assert next_free(datetime.fromisoformat("2030-01-01 00:00"))[0] == "2030-01-01 01:30"
