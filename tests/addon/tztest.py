# Time zones: the realm clock differs from this PC's clock (WBC_REALM_SHIFT hours, set below).
# An event 3 hours from now in REALM time must count down as ~3h, and the detail window must show "your time".
import os, datetime
SHIFT = int(os.environ.setdefault("WBC_REALM_SHIFT", "-5"))
os.environ.setdefault("WBC_REALM_UTC", str(9 + SHIFT))
src = open("run.py", encoding="utf-8").read().split("# ---------------- E) 지난 명단 불러오기 ----------------")[0]
realm_now = datetime.datetime.now() + datetime.timedelta(hours=SHIFT)
ev_at = (realm_now + datetime.timedelta(hours=3)).replace(second=0, microsecond=0)
extra = ("tz_day = (datetime.date(%d, %d, %d) - today).days\n" % (ev_at.year, ev_at.month, ev_at.day)
         + 'tz = add(tz_day, title="TZ raid", id=9901, hour=%d, minute=%d, etype=0, status=1, invites=roster())\n' % (ev_at.hour, ev_at.minute))
src = src.replace("M.locale = os.environ", extra + "M.locale = os.environ", 1)
exec(src)
print("[T0] realm offset (h):", L.eval("function(f) return f.RealmOffset() end")(f) / 3600, "| realm UTC (h):", (DB.realmUtc or 0) / 3600,
      "| char utcOff:", [c.utcOff for c in DB.chars.values()])
f.panelMode = "up"
L.execute("WarbandCalendarFrame:Hide(); WarbandCalendarFrame:Show()")
pump(3)
found = [strip(r.when._text) for r in f.upRows.values() if r.ev and r.ev.title == "TZ raid"]
print("[T1] countdown for an event 3h ahead (realm time):", found)
assert found and found[0] in ("3시간 후", "3h", "2시간 후", "2h"), found
callf(d, "GotoEvent", [k for k in DB.info.keys() if "TZ raid" in k][0]); pump(14); errs("open")
print("[T2] detail when:", strip(d.when._text))
assert ("내 시간" in strip(d.when._text)) or ("your time" in strip(d.when._text)), "no local time in the detail window"
print("=== errors ===", list(M.errors.values()) if M.errors else "none")
