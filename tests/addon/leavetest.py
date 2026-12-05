exec(open("run.py").read().split("# ---------------- E) 지난 명단 불러오기 ----------------")[0])
# 1) day click → top event opens
call(d, "Hide"); pump(1)
L.execute('''local fr = ...
_G.__cells = {}
for _, ch in ipairs(fr._children) do if rawget(ch, "slots") then _G.__cells[#_G.__cells + 1] = ch end end''', f)
cells = G.__cells
target = add(0, title="dummy", id=9999, hour=1, minute=0, etype=0, status=1, texIndex=2, invites=roster()) if False else None
cs = [c for c in cells.values() if c.day == soon.day]
call(cs[0], "Click"); pump(14); errs("day click")
print("[1] day click → detail shown:", bool(call(d, "IsShown")), "| key:", d.curKey)
empty = [c for c in cells.values() if c.day and c.day not in (soon.day, (today+datetime.timedelta(5)).day, (today+datetime.timedelta(9)).day, past.day)]
if empty:
    call(empty[0], "Click"); pump(4); print("    empty day → detail shown:", bool(call(d, "IsShown")))
# 2) manager (creator): delete button text, group button shown
M.CAL.canEdit = True; M.CAL.canRemove = True
KEY = [k for k in DB.info.keys() if "영웅 맹독심연" in k][0]
callf(d, "GotoEvent", KEY); pump(14); errs("open")
print("[2] creator: delete:", strip(call(d.delete, "GetText")), bool(call(d.delete, "IsShown")), "| groupInv:", bool(call(d.groupInv, "IsShown")))
# 3) plain invitee
M.CAL.canEdit = False; M.CAL.canRemove = False
call(d, "Hide"); pump(1); callf(d, "GotoEvent", KEY); pump(14); errs("open2")
print("[3] invitee: button:", strip(call(d.delete, "GetText")), bool(call(d.delete, "IsShown")), "| groupInv:", bool(call(d.groupInv, "IsShown")),
      "| invite btn:", bool(call(d.invite, "IsShown")))
r = callf(d, "GroupInvite") if False else L.eval('function() PR_dummy = 1 end')()
L.execute('StaticPopupDialogs["WARBANDCAL_LEAVE"].OnAccept()'); pump(4); errs("leave")
print("    left:", M.CAL.left, "deleted:", M.CAL.deleted, "| msg:", strip(list(M.printed.values())[-1]))
print("    popup text:", strip(G.StaticPopupDialogs["WARBANDCAL_LEAVE"].text).replace("\n", " / "))
# 4) moderator (can edit, not creator)
M.CAL.canEdit = True; M.CAL.canRemove = False
KEY2 = [k for k in DB.info.keys() if "트라이" in k or "운디르" in k][0]
call(d, "Hide"); pump(1); callf(d, "GotoEvent", KEY2); pump(14); errs("open3")
print("[4] moderator: button:", strip(call(d.delete, "GetText")), bool(call(d.delete, "IsShown")), "| lock:", bool(call(d.lock, "IsShown")))
print("=== errors ===", list(M.errors.values()) if M.errors else "none")
call(d, "Hide"); pump(1)
for c in list(cells.values())[:42]:
    pass
e0 = empty[0]
print("empty day", e0.day, "events:", len(list(G.WarbandCalendarFrame and [] or [])))
call(e0, "Click"); pump(4); print("detail shown after empty click (was hidden):", bool(call(d, "IsShown")))
call(cs[0], "Click"); pump(14); call(e0, "Click"); pump(4); print("detail shown after event→empty:", bool(call(d, "IsShown")))
