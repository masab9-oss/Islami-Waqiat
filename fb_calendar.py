"""How many videos each Facebook page gets on a day (Masab 29 Dec: 1-2 a day, never more). State: fb_calendar.json {page: {day: [names]}}."""
import datetime as dt, json, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fb_calendar.json")
MAX = 2


def load():
    return json.load(open(F, encoding="utf-8")) if os.path.exists(F) else {}


def day_of(ts):          # the day in Pakistan
    return (dt.datetime.fromtimestamp(ts, dt.timezone.utc) + dt.timedelta(hours=5)).strftime("%Y-%m-%d")


def names(page, ts):
    return load().get(page, {}).get(day_of(ts), [])


def add(page, ts, name):
    c = load(); d = c.setdefault(page, {}).setdefault(day_of(ts), [])
    if name not in d:
        d.append(name)
    old = day_of(dt.datetime.now(dt.timezone.utc).timestamp() - 30 * 86400)
    c = {p: {k: v for k, v in sorted(x.items()) if k >= old} for p, x in c.items()}
    json.dump(c, open(F, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
