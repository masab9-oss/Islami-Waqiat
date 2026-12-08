"""Islami Waqiat Shorts: agla khali publish waqt (roz 15:43 aur 16:13 UTC = 8:43 / 9:13 PM PKT).

python next_slot.py          -> prints next free slot (at least 40 min from now)
python next_slot.py --take T -> records T as used in shorts_slots.json
python next_slot.py --days   -> prints how many days ahead are already filled (buffer)
"""
import json, os, sys
from datetime import datetime, timedelta, timezone

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shorts_slots.json")
TIMES = [(15, 43), (16, 13)]


def load():
    return json.load(open(F)) if os.path.exists(F) else []


def slots(start):
    d = start.date()
    while True:
        for h, m in TIMES:
            yield datetime(d.year, d.month, d.day, h, m, tzinfo=timezone.utc)
        d += timedelta(days=1)


def fmt(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    now = datetime.now(timezone.utc)
    used = set(load())
    if len(sys.argv) > 2 and sys.argv[1] == "--take":
        keep = sorted(u for u in used | {sys.argv[2]} if u >= fmt(now - timedelta(days=3)))
        json.dump(keep, open(F, "w"), indent=0)
        return
    if len(sys.argv) > 1 and sys.argv[1] == "--days":
        free = next(t for t in slots(now) if t > now and fmt(t) not in used)
        print(max(0, (free.date() - now.date()).days))
        return
    print(fmt(next(t for t in slots(now) if t > now + timedelta(minutes=40) and fmt(t) not in used)))


if __name__ == "__main__":
    main()
