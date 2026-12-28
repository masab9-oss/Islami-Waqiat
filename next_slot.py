"""Shorts publish slots for every channel (17 Dec Masab: Shorts banao pehle, schedule rakho, 2 din ka buffer).

Each channel has fixed daily UTC slots. A build run takes the EARLIEST FREE slot (at least 40 min away),
uploads private with publishAt = that slot, then records it here. When the next free slot is more than
--ahead hours away the buffer is full and the run skips. So a dropped/late GitHub cron never misses a slot.

python next_slot.py [--ch C] [--ahead H]   -> next free slot, or FULL
python next_slot.py [--ch C] --take T [ID] -> record slot T (video id ID) as used
python next_slot.py [--ch C] --days        -> whole days ahead already filled
python next_slot.py [--ch C] --hours       -> hours until the next free slot (buffer size)
python next_slot.py [--ch C] --list H      -> scheduled slots within the next H hours (T id)
"""
import json, os, sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.abspath(__file__))
CH = {  # channel -> (slot file, daily UTC slots)
    "islami": ("shorts_slots.json", [(15, 43), (17, 43)]),          # 8:43 PM + 10:43 PM PKT (27 Dec Masab: Pakistan/India evening), max 2/day
    "islami_anbiya": ("shorts_slots.json", [(15, 43)]),             # Anbiya qissa fills 15:43; Seerah Short then gets 17:43
    "animal": ("animalfacts/slots.json", [(19, 30), (23, 30)]),     # Wild Fact Zoo: 2:30 PM + 6:30 PM US Eastern (27 Dec Masab: US time)
    "space": ("spacefacts/slots.json", [(19, 0)]),  # Cosmic Fact Zone (27 Dec Masab/Muse review: 1/day)
    "hairat": ("hairatfacts/slots.json", [(13, 0), (15, 30)]),      # Hairat Shorts 6 PM + 8:30 PM PKT (27 Dec Masab: Pakistan/India evening)
}


def fmt(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def load(f):
    if not os.path.exists(f):
        return {}
    d = json.load(open(f))
    return {k: "" for k in d} if isinstance(d, list) else d


def slots(start, times):
    d = start.date()
    while True:
        for h, m in times:
            yield datetime(d.year, d.month, d.day, h, m, tzinfo=timezone.utc)
        d += timedelta(days=1)


def main():
    a = sys.argv[1:]
    ch = "islami"
    if "--ch" in a:
        i = a.index("--ch"); ch = a[i + 1]; del a[i:i + 2]
    f, times = CH[ch]
    f = os.path.join(ROOT, f)
    now = datetime.now(timezone.utc)
    used = load(f)
    if a and a[0] == "--take":
        used[a[1]] = a[2] if len(a) > 2 else used.get(a[1], "")
        keep = {k: used[k] for k in sorted(used) if k >= fmt(now - timedelta(days=3))}
        json.dump(keep, open(f, "w"), indent=0)
        return
    free = next(t for t in slots(now, times) if t > now + timedelta(minutes=40) and fmt(t) not in used)
    if a and a[0] == "--days":
        print(max(0, (free.date() - now.date()).days)); return
    if a and a[0] == "--hours":
        print(int((free - now).total_seconds() // 3600)); return
    if a and a[0] == "--list":
        end = fmt(now + timedelta(hours=float(a[1])))
        for k in sorted(used):
            if fmt(now) <= k <= end:
                print(k, used[k])
        return
    if a and a[0] == "--ahead" and free > now + timedelta(hours=float(a[1])):
        print("FULL"); return
    print(fmt(free))


if __name__ == "__main__":
    main()
