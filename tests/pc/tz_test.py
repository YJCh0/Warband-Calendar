"""PC calendar time zones (no window needed): event times are realm time; with "Times in my time zone" they move
to this PC's zone, and "in 3h" / needs-reply always use the real moment.

    python tests/pc/tz_test.py
"""
import json
import os
import sys
from datetime import datetime, timedelta
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2_PC_Program"))
import i18n                                                    # noqa: E402
i18n.set_lang("en")
import gui_calendar as gc                                      # noqa: E402


def page(data, own):
    p = gc.CalendarPage.__new__(gc.CalendarPage)
    p.data, p.char, p.need_only = data, None, False
    p.win = SimpleNamespace(app=SimpleNamespace(cfg=SimpleNamespace(data={"display": own})))
    return p


def main():
    local = gc.local_utc_offset()
    realm_utc = local - 17 * 3600                                # e.g. a US West realm seen from Korea
    realm_now = datetime.now() + timedelta(seconds=realm_utc - local)
    at = (realm_now + timedelta(hours=3)).replace(second=0, microsecond=0)
    ev = {"key": "k1", "title": "TZ raid", "date": at.date().isoformat(), "hour": at.hour, "minute": at.minute,
          "mine": [{"char": "a", "status": 0}]}
    data = {"events": [ev], "realmUtc": realm_utc, "display": {}}
    fails = []

    p = page(data, {})
    e = p.events()[0]
    rel = gc.rel_time(e)[0]
    print("realm view:", e["date"], f"{e['hour']:02d}:{e['minute']:02d}", "|", rel, "| needs reply:", p.needs(e))
    if (e["date"], e["hour"]) != (ev["date"], ev["hour"]): fails.append("realm view changed the time")
    if rel not in ("in 3h", "in 2h", "in 180 min"): fails.append("countdown " + rel)
    if not p.needs(e): fails.append("future event not 'needs reply'")

    p = page(data, {"localTime": True})
    e = p.events()[0]
    want = datetime.now() + timedelta(hours=3)
    got = gc.ev_dt(e)
    print("my time view:", e["date"], f"{e['hour']:02d}:{e['minute']:02d}", "| expected about", want.strftime("%Y-%m-%d %H:%M"))
    if abs((got - want).total_seconds()) > 120: fails.append("local view off by %s" % (got - want))

    data2 = {"events": [ev], "display": {}}                      # old data without realmUtc: same as before
    e = page(data2, {"localTime": True}).events()[0]
    if (e["date"], e["hour"]) != (ev["date"], ev["hour"]): fails.append("no realmUtc must not move times")

    print("FAIL: " + "; ".join(fails) if fails else "ok")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
