src = open("run.py").read().split("# ---------------- E) 지난 명단 불러오기 ----------------")[0]
extra = '''
for i, sq in enumerate(["START", "ONGOING", "ONGOING", "END"]):
    add(2 + i, title="다크문 축제", id=7001 + i, hour=0, minute=0, etype=4, ctype="HOLIDAY", seq=sq, invites=roster())
for i, sq in enumerate(["START", "ONGOING", "ONGOING", "END"]):
    add(3 + i, title="난투: 남극 대난투", id=7101 + i, hour=0, minute=0, etype=4, ctype="HOLIDAY", seq=sq, invites=roster())
for i, sq in enumerate(["START", "ONGOING", "END"]):
    add(4 + i, title="시간여행 던전 이벤트", id=7201 + i, hour=0, minute=0, etype=4, ctype="HOLIDAY", seq=sq, invites=roster())
add(2, title="겨울맞이 축제", id=7301, hour=0, minute=0, etype=4, ctype="HOLIDAY", seq="START", invites=roster())
add(3, title="겨울맞이 축제", id=7302, hour=0, minute=0, etype=4, ctype="HOLIDAY", seq="ONGOING", invites=roster())
add(5, title="맹독심연", id=7401, hour=8, minute=0, etype=0, ctype="RAID_RESET", invites=roster())
add(5, title="해방 언더마인", id=7402, hour=8, minute=0, etype=0, ctype="RAID_RESET", invites=roster())
add(5, title="맹독심연", id=7403, hour=8, minute=0, etype=0, ctype="RAID_LOCKOUT", diffName="신화", invites=roster())
'''
src = src.replace('M.locale = os.environ', extra + 'M.locale = os.environ', 1)
exec(src)
S = G.WarbandCalendarSettings
L.execute('''local fr = ...
_G.__cells = {}
for _, ch in ipairs(fr._children) do if rawget(ch, "slots") then _G.__cells[#_G.__cells + 1] = ch end end''', f)
cells = {c.day: c for c in G.__cells.values() if c.day}
def dump(tag):
    print(tag)
    for dday in range(soon.day, soon.day + 6):
        c = cells.get(dday)
        if not c: continue
        lanes = []
        for ln in sorted(c.lanes.keys()):
            Ln = c.lanes[ln]
            if call(Ln.bar, "IsShown"): lanes.append((ln, strip(Ln.text._text), bool(call(Ln.cap, "IsShown"))))
        shown = [strip(c.slots[j].time._text) for j in (1, 2) if c.slots[j].time._text]
        print("  day", dday, "lanes:", lanes, "| slots:", shown, "| more:", strip(c.more._text), "| y0:", c.y0)
dump("[L0] all off")
call(S, "Show"); pump(1)
print("buttons:", [strip(call(b, "GetText")) for b in S.kindBtns.values()])
for b in S.kindBtns.values(): call(b, "Click")
pump(2); errs("toggle")
print("buttons on:", [strip(call(b, "GetText")) for b in S.kindBtns.values()])
dump("[L1] all on")
c5 = cells[soon.day + 3]
L.execute('local c = ...; c:GetScript("OnEnter")(c)', c5)
print("tooltip:", [strip(x) for x in (M.tooltip.values() if M.tooltip else [])] if hasattr(M, "tooltip") else "n/a")
print("items:", [(it.label, [strip(x) for x in (it.tip.values() if it.tip else [])]) for it in c5.dayItems.values()])
print("=== errors ===", list(M.errors.values()) if M.errors else "none")
import render
call(S, "Hide"); call(G.GameTooltip, "Hide"); pump(1)
render.draw(L, M.frames, f, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "lanes_") + os.environ.get("WBC_LOCALE") + ".png")
call(cells[soon.day + 3], "Click"); pump(14); call(d, "Hide"); pump(1)
rows = [(strip(r.text._text), bool(call(r, "IsShown"))) for r in f.itemRows.values()]
print("[P] panel items day", soon.day + 3, rows)
print("    first event row y:", [r.ev and strip(r.ev.title) for r in f.dayRows.values() if call(r, "IsShown")])
render.draw(L, M.frames, f, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "panel_items.png"))
f.panelMode = "up"; L.execute("Refresh()") if False else None
print("=== errors2 ===", list(M.errors.values()) if M.errors else "none")
