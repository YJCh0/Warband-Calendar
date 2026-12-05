import os, sys, json
_INV = {v: k for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ko_lua.json"), encoding="utf-8")).items()}
def TT(ko):
    """button text in the language under test"""
    return ko if os.environ.get("WBC_LOCALE", "koKR") == "koKR" else _INV.get(ko, ko)
from lupa import lua51

HERE = os.path.dirname(os.path.abspath(__file__))
ADDON = os.environ.get("WBC_ADDON") or os.path.join(HERE, "..", "..", "1_WoW_AddOn", "WarbandCalendar")

L = lua51.LuaRuntime(unpack_returned_tuples=True)
M = L.eval('function(p) return assert(loadfile(p))() end')(os.path.join(HERE, "mock.lua"))

# 현재 시즌 레이드 텍스처 (공대장이 '맹독심연 (신화)' 처럼 고르는 목록)
L.execute('''
local CAL = ...
CAL.textures[0] = {
  { title = "맹독심연 (일반)", difficultyId = 14, expansionLevel = 10, isLfr = false },
  { title = "맹독심연 (영웅)", difficultyId = 15, expansionLevel = 10, isLfr = false },
  { title = "맹독심연 (신화)", difficultyId = 16, expansionLevel = 10, isLfr = false },
  { title = "맹독심연 (공격대 찾기)", difficultyId = 17, expansionLevel = 10, isLfr = true },
  { title = "해방된 땅 운디르 (신화)", difficultyId = 16, expansionLevel = 10, isLfr = false },
}
CAL.textures[0][#CAL.textures[0] + 1] = { title = "지난 확장팩 레이드 (신화)", difficultyId = 16, expansionLevel = 9 }
CAL.textures[0][#CAL.textures[0] + 1] = { title = "맹독심연 (신화)", difficultyId = 16, expansionLevel = 10 }
CAL.textures[1] = { { title = "공결탑 제나스 (신화)", difficultyId = 23, expansionLevel = 10 },
                    { title = "공결탑 제나스", difficultyId = 8, expansionLevel = 10 } }
''', M.CAL)

import datetime
today = datetime.date.today()


def add(dayoffset, **kw):
    d = today + datetime.timedelta(days=dayoffset)
    ev = L.table_from(kw)
    M.AddEvent(d.year, d.month, d.day, ev)
    return d


def roster(*people):
    return L.table_from([L.table_from({"name": n, "class": c, "status": s}) for n, c, s in people])


# 지난 공대 (명단 저장용), 오늘, 다음 주
past = add(-7, title="맹독심연 트라이", id=1001, hour=20, minute=30, etype=0, status=1,
           texIndex=3, desc="지난 주 공대", mod="CREATOR",
           invites=roster(("테스트-아즈샤라", "WARRIOR", 1), ("김탱커-아즈샤라", "PALADIN", 1),
                          ("이힐러-아즈샤라", "PRIEST", 1), ("박딜러-아즈샤라", "MAGE", 2),
                          ("최딜러-아즈샤라", "ROGUE", 1), ("정드루-아즈샤라", "DRUID", 8)))
# 공대장이 제목엔 '영웅', 입구는 신화로 지정한 일정 (난이도 불일치)
soon = add(2, title="영웅 맹독심연 가자", id=1002, hour=21, minute=0, etype=0, status=0,
           texIndex=3, desc="난이도 불일치 시험",
           invites=roster(("테스트-아즈샤라", "WARRIOR", 0), ("김탱커-아즈샤라", "PALADIN", 1),
                          ("이힐러-아즈샤라", "PRIEST", 1), ("최딜러-아즈샤라", "ROGUE", 1),
                          ("박딜러-아즈샤라", "MAGE", 1)))
# 같은 날 같은 시간 두 일정 (겹침)
add(5, title="공대 A", id=1003, hour=20, minute=0, etype=0, status=1, texIndex=2, invites=roster())
add(5, title="공대 A", id=1004, hour=20, minute=0, etype=0, status=0, texIndex=3, invites=roster())
add(9, title="운디르 신화", id=1005, hour=20, minute=0, etype=0, status=1, texIndex=5, invites=roster())

# 로그 점수 데이터 (레이드별 저장 형식)
L.execute('''
WarbandCalendarScores = {
  generated = ''' + str(int(__import__("time").time())) + ''',
  region = "kr",
  zones = { [44] = "맹독심연", [38] = "해방된 땅 운디르" },
  main = 44,
  scores = {
    ["김탱커-아즈샤라"] = { r = "T", z = { [44] = { [5] = { b = 92.4, m = 88.0 }, [4] = { b = 97.1, m = 95.0 } } } },
    ["이힐러-아즈샤라"] = { r = "H", z = { [44] = { [5] = { b = 75.2, m = 70.1 } } } },
    ["박딜러-아즈샤라"] = { r = "D", z = { [44] = { [5] = { b = 99.3, m = 97.7 } } } },
    ["최딜러-아즈샤라"] = { r = "D", z = { [38] = { [5] = { b = 60.0, m = 55.0 } } } },
    ["테스트-아즈샤라"]  = { r = "D", z = { [44] = { [5] = { b = 88.8, m = 80.0 } } } },
  },
}
''')

M.locale = os.environ.get("WBC_LOCALE", "koKR")
src = open(os.path.join(ADDON, "WarbandCalendar.lua"), encoding="utf-8").read()
chunk = L.eval('function(s, n) return assert(loadstring(s, n)) end')(src, "@WarbandCalendar.lua")
chunk("WarbandCalendar")

M.Fire("ADDON_LOADED", "WarbandCalendar")
M.RunTimers(4)
M.Fire("PLAYER_LOGIN")
M.RunTimers(6)
M.Fire("CALENDAR_UPDATE_EVENT_LIST")
M.RunTimers(6)


def errs(tag):
    e = list(M.errors.values()) if M.errors else []
    if e:
        print(f"  !! {tag} 오류:")
        for x in e[:6]:
            print("     ", x)
        M.errors = L.table()
    return e


errs("초기화")
G = L.globals()
f = G.WarbandCalendarFrame
d = G.WarbandCalendarDetail
print("[A] 프레임:", f is not None, "| 상세:", d is not None)

import re
strip = lambda t: re.sub(r"\|c[0-9a-fA-F]{8}|\|r", "", t or "")
call = L.eval('function(o, name, a, b, c) return o[name](o, a, b, c) end')
callf = L.eval('function(o, name, a, b) return o[name](a, b) end')  # self 없는 d.OpenEditor 같은 함수
slash = lambda cmd: L.eval('function(c) SlashCmdList["WARBANDCAL"](c) end')(cmd)


def pump(n=8):
    for _ in range(n):
        M.RunTimers(6)


slash("")           # 창 열기
pump()
M.Fire("CALENDAR_UPDATE_EVENT_LIST")
pump()
errs("창 열기")
DB = G.WarbandCalendarDB
print("[B] 저장된 캐릭터:", list(DB.chars.keys()))
ev_days = DB.chars["테스트-아즈샤라"].events
print("    스냅샷 날짜 수:", len(list(ev_days.keys())))

pump(20)            # 백그라운드로 일정 열어 난이도/명단 읽기
errs("백그라운드 보강")
print("[C] info:", len(list(DB.info.keys())), "| roster:", len(list(DB.roster.keys())))
for k in sorted(DB.roster.keys()):
    print("     ", k, "→", len(list(DB.roster[k].list.values())), "명")
for k in sorted(DB.info.keys()):
    i = DB.info[k]
    print("     info", k, "| label:", i.label, "| diffId:", i.diffId, "| etype:", i.etype)

# ---------------- D) 다가오는 일정 탭 ----------------
L.execute('''
local fr = ...
_G.__rows = {}
for _, ch in ipairs(fr._children) do
  if rawget(ch, "line1") and rawget(ch, "line2") then _G.__rows[#_G.__rows + 1] = ch end
end
''', f)
rows = G.__rows


def panel():
    out = []
    for i in sorted(rows.keys()):
        r = rows[i]
        if call(r, "IsShown"):
            out.append((strip(r.line1._text), strip(r.line2._text)))
    return out


call(f.tabs["day"], "Click"); pump(2)
print("[D1] '선택한 날' 탭 칸:", len(panel()))
call(f.tabs["up"], "Click"); pump(2); errs("다가오는 일정 탭")
print("[D2] '다가오는 일정' 탭 (총 칸 %d개):" % len(list(rows.values())))
for a, b in panel():
    print("     ", a, "||", b)

# ---------------- E) 지난 명단 불러오기 ----------------
call(f.tabs["day"], "Click"); pump(1)
callf(d, "OpenEditor", "new"); pump(2); errs("일정 만들기 창")
ed = d.ed
print("[E1] 편집창 열림:", bool(call(ed.frame, "IsShown")), "| 초대칸 보임:", bool(ed.invite._shown),
      "| 불러오기 버튼:", strip(call(ed["import"], "GetText")))
call(ed["import"], "Click"); pump(1); errs("명단 메뉴")
L.execute('''
_G.__menu = nil
for _, ch in ipairs(UIParent._children) do
  if rawget(ch, "items") then _G.__menu = ch end
end
''')
menu = G.__menu
print("[E2] 메뉴 열림:", bool(call(menu, "IsShown")))
items = [(i, strip(menu["items"][i].text._text)) for i in sorted(menu["items"].keys()) if call(menu["items"][i], "IsShown")]
for i, t in items:
    print("      ", i, t)
call(menu["items"][1], "Click"); pump(1); errs("명단 선택")
print("[E3] 초대칸에 들어간 이름:", call(ed.invite, "GetText"))
print("      마지막 안내:", strip(list(M.printed.values())[-1]))

# ---------------- F) 난이도 불일치 + 로그 기준 지정 ----------------
call(ed.frame, "Hide"); pump(1)
KEY = [k for k in DB.info.keys() if "영웅 맹독심연" in k][0]
callf(d, "GotoEvent", KEY); pump(14); errs("일정 열기")
print("[F1] 상세창:", bool(call(d, "IsShown")), "| 제목:", strip(d.name._text))
print("     난이도/장소:", strip(d.kind._text))
print("     로그 기준:", strip(d.logBase._text).replace("\n", " ⏎ "))
print("     목표:", strip(d.sumTarget._text))
print("     평균:", strip(d.sumLog._text))
L.execute('''
local dd = ...
_G.__rows2 = {}
for _, r in ipairs(dd.rows) do if rawget(r, "score") then _G.__rows2[#_G.__rows2 + 1] = r end end
''', d)
for i in sorted(G.__rows2.keys()):
    r = G.__rows2[i]
    if call(r, "IsShown"):
        print("      참가자:", strip(r.name._text), "| 로그:", strip(r.score._text), "|", strip(r.status._text))

print("[F2] '기준 지정' 버튼:", strip(call(d.logBtn, "GetText")))
call(d.logBtn, "Click"); pump(1); errs("기준 창 열기")
P = G.WarbandCalendarLogBase
print("     기준 창 열림:", bool(call(P, "IsShown")))
print("     설명:", strip(G.__dummy) if False else strip(P and None) or "")
L.execute('''
local p = ...
_G.__who, _G.__found, _G.__lb, _G.__btns = nil, nil, nil, {}
for _, ch in ipairs(p._children) do
  if rawget(ch, "rows") and rawget(ch, "content") then _G.__lb = ch end
  if ch._kind == "Button" and ch._template == "UIPanelButtonTemplate" then _G.__btns[#_G.__btns + 1] = ch end
end
for _, ch in ipairs(p._children) do
  if ch._kind == "Frame" then
    for _, g in ipairs(ch._children) do
      if g._kind == "FontString" and g._text and string.find(g._text, "장소", 1, true) then _G.__found = g end
      if g._kind == "FontString" and g._text and string.find(g._text, "맹독", 1, true) and not _G.__who then _G.__who = g end
    end
  end
end
''', P)
print("     창 안 안내:", strip(G.__found._text).replace("\n", " ⏎ ") if G.__found else "(없음)")
lb = G.__lb
listed = [(i, strip(lb.rows[i].text._text), lb.rows[i].value) for i in sorted(lb.rows.keys()) if call(lb.rows[i], "IsShown")]
print("[F3] 고를 수 있는 레이드 %d개 (LFR 제외):" % len(listed))
for i, t, v in listed:
    print("      ", t)
pick = [v for _, t, v in listed if ("영웅" in t or "Heroic" in t) and "맹독" in t][0]
L.eval('function(l, v) l.onSelect(v) end')(lb, pick); pump(1)
btns = {strip(call(b, "GetText")): b for b in G.__btns.values()}
print("[F4] 창 버튼:", list(btns.keys()))
call(btns[TT("이 기준으로 저장")], "Click"); pump(3); errs("기준 저장")
print("     저장된 수동 지정:", {k: dict(DB.logOv[k]) for k in DB.logOv.keys()})
print("     안내:", strip(list(M.printed.values())[-1]))
print("[F5] 다시 그린 상세창")
print("     난이도 제목색 포함:", strip(d.name._text), "| 로그 기준:", strip(d.logBase._text).replace("\n", " ⏎ "))
print("     목표:", strip(d.sumTarget._text), "| 평균:", strip(d.sumLog._text))
print("     버튼:", strip(call(d.logBtn, "GetText")))

# ---------------- G) 달력/패널에 반영 + 되돌리기 ----------------
call(d, "Hide"); pump(2)
call(f.tabs["up"], "Click"); pump(2)
print("[G1] 다가오는 일정 (수동 지정 반영)")
for a, b in panel():
    print("     ", a, "||", b)
call(d.logBtn, "Click"); pump(1)
call(btns[TT("자동으로 되돌리기")], "Click"); pump(2); errs("되돌리기")
print("[G2] 되돌린 뒤 수동 지정:", {k: dict(DB.logOv[k]) for k in DB.logOv.keys()} or "없음")
call(f.tabs["up"], "Click"); pump(2)
for a, b in panel():
    print("     ", a, "||", b)

# ---------------- H) 알림 / 리마인더 ----------------
slash("alert"); pump(3); errs("알림 미리보기")
slash("merge"); pump(1)
slash("merge"); pump(1)
print("[H] 알림/명령 처리 뒤 오류 없음:", not errs("명령"))
print("     최근 안내 3줄:")
for line in list(M.printed.values())[-3:]:
    print("      ", strip(line))
print("\n=== 전체 오류 ===", list(M.errors.values()) or "없음")
