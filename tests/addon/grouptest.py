exec(open("run.py").read().split("# ---------------- E) 지난 명단 불러오기 ----------------")[0])

def menu_items():
    L.execute('''_G.__menu = nil
for _, ch in ipairs(UIParent._children) do if rawget(ch, "items") then _G.__menu = ch end end''')
    mn = G.__menu
    return mn, [(i, strip(mn["items"][i].text._text)) for i in sorted(mn["items"].keys()) if call(mn["items"][i], "IsShown")]

# ---- 1) 세부 창에서 명단을 프리셋으로 저장 ----
KEY = [k for k in DB.info.keys() if "영웅 맹독심연" in k][0]
callf(d, "GotoEvent", KEY); pump(14); errs("일정 열기")
print("[P1] 세부 창 버튼:", strip(call(d.presetSave, "GetText")), bool(call(d.presetSave, "IsShown")),
      "|", strip(call(d.presetInv, "GetText")), bool(call(d.presetInv, "IsShown")), "| 창 높이:", d._h)
L.eval('function(n) PR_SAVE = n end')
L.execute('''for i = 1, 400 do local n, v = debug.getlocal(1, i) if not n then break end end''')
# 팝업은 모의 환경에서 저장만 확인: SaveFromDetail 직접 호출
save = L.eval('function(n) StaticPopupDialogs["WARBANDCAL_PRESET_NAME"].OnAccept({ editBox = { GetText = function() return n end } }) end')
save("화요 신화 고정팟"); pump(1); errs("프리셋 저장")
P = DB.presets[1]
print("[P2] 저장:", P.name, "| 인원:", [(m.n, m.c, m.r) for m in P.members.values()])
print("     틀:", dict(P.tpl) if P.tpl else None)
print("     안내:", strip(list(M.printed.values())[-1]))

# ---- 2) 관리 창: 후보 지정, 이름 추가 ----
call(G.WarbandCalendarPresets, "Show"); pump(1); errs("관리 창")
L.execute('''
local Mw = WarbandCalendarPresets
_G.__lbs, _G.__ebs, _G.__btns = {}, {}, {}
for _, ch in ipairs(Mw._children) do
  if rawget(ch, "rows") and rawget(ch, "content") then _G.__lbs[#_G.__lbs + 1] = ch end
  if ch._kind == "EditBox" then _G.__ebs[#_G.__ebs + 1] = ch end
  if ch._kind == "Button" and ch._template == "UIPanelButtonTemplate" then _G.__btns[#_G.__btns + 1] = ch end
end''')
plist, mlist = G.__lbs[1], G.__lbs[2]
nameEB, addEB = G.__ebs[1], G.__ebs[2]
mbtn = {strip(call(b, "GetText")): b for b in G.__btns.values()}
rows = lambda lb: [strip(lb.rows[i].text._text) for i in sorted(lb.rows.keys()) if call(lb.rows[i], "IsShown")]
print("[P3] 관리 창 프리셋:", rows(plist), "| 버튼:", list(mbtn))
print("     공대원:", rows(mlist))
# 최딜러를 후보로
idx = [i for i in sorted(mlist.rows.keys()) if "최딜러" in strip(mlist.rows[i].text._text)][0]
call(mlist.rows[idx], "Click"); pump(1)
mn, its = menu_items(); print("     공대원 메뉴:", [t for _, t in its])
call(mn["items"][[i for i, t in its if ("후보" in t or "bench" in t)][0]], "Click"); pump(1)
addEB._text = "새딜러, 다른서버딜러-하이잘"; call(mbtn[TT("추가")], "Click"); pump(1); errs("이름 추가")
print("[P4] 후보/추가 뒤:", rows(mlist))
L.execute('''_G.__sum = nil
for _, ch in ipairs(WarbandCalendarPresets._children) do
  for _, g in ipairs(ch._children or {}) do
    if g._kind == "FontString" and g._text and (string.find(g._text, "주전 ", 1, true) or string.find(g._text, "Main ", 1, true)) then _G.__sum = g._text end
  end
end''')
print("     요약:", strip(G.__sum))

# ---- 3) 새 일정에서 프리셋 불러오기 ----
call(G.WarbandCalendarPresets, "Hide"); call(d, "Hide"); pump(1)
callf(d, "OpenEditor", "new"); pump(2)
ed = d.ed
print("[P5] 편집 창 버튼:", strip(call(ed["import"], "GetText")))
ed.title._text = ""; ed.hour._text = "19"
call(ed["import"], "Click"); pump(1)
mn, its = menu_items(); print("     메뉴:", [t for _, t in its])
call(mn["items"][1], "Click"); pump(2); errs("프리셋 불러오기")
print("     초대 칸(주전):", call(ed.invite, "GetText"))
print("     제목/시간:", call(ed.title, "GetText"), call(ed.hour, "GetText") + ":" + call(ed.minute, "GetText"))
call(ed["import"], "Click"); pump(1); mn, its = menu_items()
call(mn["items"][2], "Click"); pump(1)
print("     초대 칸(전원):", call(ed.invite, "GetText"))

# ---- 4) 이미 있는 일정에 프리셋 인원 초대 (이미 초대된 사람 제외) ----
call(ed.frame, "Hide"); pump(1)
callf(d, "GotoEvent", KEY); pump(14)
M.CAL.invited = None
call(d.presetInv, "Click"); pump(1); mn, its = menu_items()
call(mn["items"][[i for i, t in its if ("전원" in t or "all " in t)][0]], "Click"); pump(20); errs("프리셋 초대")
print("[P6] 실제로 초대한 이름:", list(M.CAL.invited.values()) if M.CAL.invited else [])

# ---- 5) 설정 끄기: 주전/후보, 틀 ----
DB.settings.presetBench = False; DB.settings.presetTpl = False
call(d.presetInv, "Click"); pump(1); mn, its = menu_items()
print("[P7] 주전/후보·틀 끔 → 메뉴:", [t for _, t in its])
call(G.WarbandCalendarSettings, "Show"); pump(1); errs("설정 창")
L.execute('''_G.__pb = {} for _, b in ipairs(WarbandCalendarSettings.presetBtns) do _G.__pb[#_G.__pb+1] = b:GetText() end''')
print("     설정 버튼:", [strip(t) for t in G.__pb.values()])
slash("preset"); pump(1)
print("[P8] /wcal preset → 관리 창:", bool(call(G.WarbandCalendarPresets, "IsShown")))
# ---- group invite: accepted players into the group ----
callf(d, "GotoEvent", KEY); pump(14)
L.execute('''
GRP = { members = 1, raid = false, invited = {}, converted = false, leader = true }
function IsInGroup() return GRP.members > 1 end
function IsInRaid() return GRP.raid end
function GetNumGroupMembers() return GRP.members > 1 and GRP.members or 0 end
function UnitIsGroupLeader() return GRP.leader end
function UnitIsGroupAssistant() return false end
function UnitInRaid(n) return nil end
function UnitInParty(n) return false end
C_PartyInfo = { InviteUnit = function(n) table.insert(GRP.invited, n)
                  if #GRP.invited == 2 then C_Timer.After(3, function() GRP.members = 2 end) end end,   -- someone accepts a bit later
                ConvertToRaid = function() GRP.raid = true; GRP.converted = true end }
''')
L.execute('_G.__acc = 0 for _, q in ipairs(WarbandCalendarDetail and WarbandCalendarDetail.curList or {}) do end')
# a bigger raid: 9 accepted players + 1 tentative + 1 of my own characters
mk = L.eval("function(n) local t = {} for i = 1, n do t[i] = { full = 'Raider' .. i .. '-Azshara', name = 'Raider' .. i, class = 'MAGE', status = 1 } end t[n+1] = { full = 'Maybe-Azshara', name = 'Maybe', class = 'MAGE', status = 8 } return t end")
d.curList = mk(9)
L.eval("function(f) end")
btn = d.groupInv
L.globals().WarbandCalendarDetail = d
L.execute("WarbandCalendarDetail.groupInv:SetText('x')")
callf(d, "GotoEvent", KEY) if False else None
print("[G1] button:", strip(call(btn, "GetText")), "| shown:", bool(call(btn, "IsShown")))
call(btn, "Click"); pump(60)
G2 = L.globals().GRP
inv = [G2.invited[i] for i in range(1, len(G2.invited) + 1)]
print("[G2] invited:", inv, "| converted to raid:", G2.converted)
print("[G3] button after:", strip(call(btn, "GetText")))
print("\n=== 전체 오류 ===", list(M.errors.values()) or "없음")
