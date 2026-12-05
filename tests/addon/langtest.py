import os, sys
from lupa import lua51
HERE = os.path.dirname(os.path.abspath(__file__))
for loc, saved in (("enUS", None), ("enUS", "ko"), ("koKR", "en"), ("koKR", None)):
    L = lua51.LuaRuntime(unpack_returned_tuples=True)
    M = L.eval('function(p) return assert(loadfile(p))() end')(os.path.join(HERE, "mock.lua"))
    M.locale = loc
    if saved:
        L.execute(f'WarbandCalendarDB = {{ settings = {{ lang = "{saved}" }} }}')
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "1_WoW_AddOn", "WarbandCalendar", "WarbandCalendar.lua"), encoding="utf-8").read()
    L.eval('function(s) return assert(loadstring(s, "@WarbandCalendar.lua")) end')(src)("WarbandCalendar")
    before = L.globals().WarbandCalendarFrame
    M.Fire("ADDON_LOADED", "WarbandCalendar"); M.RunTimers(2)
    G = L.globals(); f = G.WarbandCalendarFrame
    # header title + settings language button
    L.execute('SlashCmdList["WARBANDCAL"]("config")')
    S = G.WarbandCalendarSettings
    texts = []
    L.execute('''_G.__t = {} local function walk(fr) for _, c in ipairs(fr._children or {}) do if c._kind == "Button" and c._text then table.insert(_G.__t, c._text) end walk(c) end end walk(WarbandCalendarSettings)''')
    btns = [G.__t[i] for i in range(1, len(G.__t) + 1)]
    lang_btn = [b for b in btns if "Language" in b]
    L.execute('SlashCmdList["WARBANDCAL"]("lang en")')
    print(f"client {loc} saved {saved!s:4} -> frame before ADDON_LOADED: {before is not None} | settings: {[b for b in btns if b in ('Close','닫기')]} | {lang_btn} | after /wcal lang en -> saved {G.WarbandCalendarDB.settings.lang}, popup {M.popups[len(M.popups)].which if len(M.popups) else None}, errors {len(M.errors) if M.errors else 0}")
