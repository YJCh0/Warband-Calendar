src_run = open("run.py").read().split("# ---------------- E) 지난 명단 불러오기 ----------------")[0]
src_run = src_run.replace('M.locale = os.environ', 'add(2, title="다크문 축제", id=7001, hour=0, minute=0, etype=4, ctype="HOLIDAY", seq="START", invites=roster())\nadd(3, title="다크문 축제", id=7002, hour=0, minute=0, etype=4, ctype="HOLIDAY", seq="ONGOING", invites=roster())\nadd(4, title="다크문 축제", id=7003, hour=0, minute=0, etype=4, ctype="HOLIDAY", seq="ONGOING", invites=roster())\nadd(5, title="다크문 축제", id=7004, hour=0, minute=0, etype=4, ctype="HOLIDAY", seq="END", invites=roster())\nadd(8, title="겨울맞이 축제", id=7005, hour=0, minute=0, etype=4, ctype="HOLIDAY", seq="START", invites=roster())\nM.locale = os.environ', 1)
exec(src_run)
print("[H0] holidays stored:", {k: [(x.t, x.s) for x in v.values()] for k, v in DB.holidays.items()} if DB.holidays else None)
print("     holiday not an event:", [e.title for e in DB.chars["테스트-아즈샤라"].events[soon.isoformat()].values()])
L.execute('''local fr = ...
_G.__cells = {}
for _, ch in ipairs(fr._children) do if rawget(ch, "slots") then _G.__cells[#_G.__cells + 1] = ch end end''', f)
cells = G.__cells
cell = [c for c in cells.values() if c.day == soon.day][0]
print("[H1] off: cell hol:", repr((cell.lanes[1].text._text if cell.lanes[1] else "")))
S = G.WarbandCalendarSettings; call(S, "Show"); pump(1)
print("     settings btn:", strip(call(S.kindBtns[1], "GetText")))
call(S.kindBtns[1], "Click"); pump(2); errs("hol toggle")
print("[H2] on: cell hol:", repr((cell.lanes[1].text._text if cell.lanes[1] else "")), "| btn:", strip(call(S.kindBtns[1], "GetText")))

call(cell, "Click"); pump(14); errs("day click")
L.execute('''_G.__pt = nil
for _, ch in ipairs(WarbandCalendarFrame._children) do end''')
print("     DB.settings.holidays:", DB.settings.holidays)
# detail: icons
icons = d.classIcons
st = [(icons[i]["class"], icons[i].count._text, icons[i].icon._desat if "_desat" in list(icons[i].icon.keys()) else None) for i in sorted(icons.keys())]
print("[H3] icons:", [(c, n) for c, n, _ in st])
print("     missing:", strip(d.sumMissing._text), "| fold:", strip(d.moreTxt._text), "| log shown:", bool(call(d.sumLog, "IsShown")))
call(d.moreBtn, "Click"); pump(1); errs("fold")
print("     after click fold:", strip(d.moreTxt._text), "| log shown:", bool(call(d.sumLog, "IsShown")), "| setting:", DB.settings.sumOpen)
call(S.kindBtns[1], "Click"); pump(2); print("[H4] off again: cell hol:", repr((cell.lanes[1].text._text if cell.lanes[1] else "")))
print("=== errors ===", list(M.errors.values()) if M.errors else "none")
