# The event description (the calendar's shared note): its creator / moderators edit it in the detail window.
src = open("run.py", encoding="utf-8").read().split("# ---------------- E) 지난 명단 불러오기 ----------------")[0]
exec(src)
KEY = [k for k in DB.info.keys() if "영웅 맹독심연" in k][0]

M.CAL.canEdit = True
callf(d, "GotoEvent", KEY); pump(14); errs("open")
print("[D1] manager: edit button shown:", bool(call(d.descEditBtn, "IsShown")), "|", strip(call(d.descEditBtn, "GetText")))
assert call(d.descEditBtn, "IsShown")
call(d.descEditBtn, "Click"); pump(1)
print("     editing:", bool(call(d.descEditSF, "IsShown")), "| box text:", repr(call(d.descEB, "GetText")), "| button:", strip(call(d.descEditBtn, "GetText")))
assert call(d.descEditSF, "IsShown")
call(d.descEB, "SetText", "  21:00 집합, 영약 지참  "); before = M.CAL.updated or 0
call(d.descEditBtn, "Click"); pump(2); errs("save")
print("[D2] saved:", repr(M.CAL.open.desc), "| UpdateEvent calls:", (M.CAL.updated or 0) - before,
      "| shown:", strip(d.desc._text), "| DB:", DB.info[KEY].desc, "| editing:", bool(call(d.descEditSF, "IsShown")))
assert M.CAL.open.desc == "21:00 집합, 영약 지참" and (M.CAL.updated or 0) - before == 1 and not call(d.descEditSF, "IsShown")
print("     msg:", strip(list(M.printed.values())[-1]))
# cancel keeps the old text
call(d.descEditBtn, "Click"); call(d.descEB, "SetText", "garbage"); call(d.descCancel, "Click"); pump(1)
assert M.CAL.open.desc == "21:00 집합, 영약 지참" and not call(d.descEditSF, "IsShown")

M.CAL.canEdit = False
call(d, "Hide"); pump(1); callf(d, "GotoEvent", KEY); pump(14); errs("open2")
print("[D3] invitee: edit button shown:", bool(call(d.descEditBtn, "IsShown")))
assert not call(d.descEditBtn, "IsShown")
print("=== errors ===", list(M.errors.values()) if M.errors else "none")
