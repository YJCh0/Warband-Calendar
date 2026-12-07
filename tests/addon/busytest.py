# Busy days: ribbons 2+ become thin lines, events switch to one line each, hover lists everything,
# and "Simple ribbons" turns every ribbon into a thin line.
import os
src = open("lanetest.py", encoding="utf-8").read().split("def dump(tag):")[0]
src = src.replace("exec(src)", '''src = src.replace("M.locale = os.environ", """
for i in range(5):
    add(4, title="busy %d" % i, id=8100 + i, hour=18 + i, minute=0, etype=0, status=(1 if i % 2 else 0), invites=roster())
M.locale = os.environ""", 1)
exec(src)''')
exec(src)

def cell_state(dday):
    c = cells[dday]
    lanes = [(ln, strip(c.lanes[ln].text._text)) for ln in sorted(c.lanes.keys()) if call(c.lanes[ln].bar, "IsShown")]
    shown = [strip(c.slots[j].time._text) for j in sorted(c.slots.keys()) if c.slots[j].time._text]
    names = [strip(c.slots[j].name._text) for j in sorted(c.slots.keys()) if c.slots[j].name._text]
    return lanes, shown, names, strip(c.more._text), c.compact

for b in S.kindBtns.values():
    if b.key != "raidWeek": call(b, "Click")
pump(3); errs("toggle")
busy = soon.day + 2                     # 3 ribbons + 5 events
calm = soon.day                         # 2 ribbons + 1-2 events
print("[B1] busy day:", cell_state(busy))
print("[B2] calm day:", cell_state(calm))
lanes, shown, names, more, compact = cell_state(busy)
assert compact and len(shown) >= 3 and more, "busy day should be one-line with +N"
assert all(t == "" for _, t in lanes[1:]), "only the first ribbon has a name"
c = cells[busy]
L.execute('local c = ...; c:GetScript("OnEnter")(c)', c)
tip = [strip(x) for x in M.tooltipLines.values()] if "tooltipLines" in list(M.keys()) else None
print("[B3] tooltip:", tip)
assert tip and sum(1 for t in tip if "busy" in t) == 5, "tooltip lists every event"
call(S.simpleBtn, "Click"); pump(2); errs("simple")
print("[B4] simple on:", strip(call(S.simpleBtn, "GetText")), cell_state(busy))
lanes2 = cell_state(busy)[0]
assert all(t == "" for _, t in lanes2), "simple view has no names"
import render
call(S, "Hide"); pump(1)
render.draw(L, M.frames, f, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "busy_simple_" + os.environ.get("WBC_LOCALE", "koKR") + ".png"))
call(S, "Show"); call(S.simpleBtn, "Click"); call(S, "Hide"); pump(2)
render.draw(L, M.frames, f, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "busy_" + os.environ.get("WBC_LOCALE", "koKR") + ".png"))
print("=== errors ===", list(M.errors.values()) if M.errors else "none")
