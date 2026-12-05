import os
from lupa import lua51
for loc in ("koKR", "enUS"):
    L = lua51.LuaRuntime(unpack_returned_tuples=True)
    M = L.eval('function(p) return assert(loadfile(p))() end')("mock.lua"); M.locale = loc
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "1_WoW_AddOn", "WarbandCalendar", "WarbandCalendar.lua"), encoding="utf-8").read()
    L.eval('function(s) return assert(loadstring(s, "@WarbandCalendar.lua")) end')(src)("WarbandCalendar")
    M.Fire("ADDON_LOADED", "WarbandCalendar"); M.Fire("PLAYER_LOGIN"); M.RunTimers(2)
    L.execute('SlashCmdList["WARBANDCAL"]("config")')
    G = L.globals(); S = G.WarbandCalendarSettings
    def click(b): b._scripts.OnClick(b, "LeftButton")
    btn = S.replaceBtn; seq = []
    for _ in range(4):
        seq.append(f"{btn._text} [{G.WarbandCalendarDB.settings.replaceCal}]"); click(btn)
    print(loc, "game calendar button:", " → ".join(seq))
    for b in [S.presetBtns[i] for i in range(1, len(S.presetBtns) + 1)]:
        vals = []
        for _ in range(3):
            vals.append(str(G.WarbandCalendarDB.settings[b.key])); click(b)
        print("   ", b.key, " → ".join(vals))
    print("   errors:", len(M.errors) if M.errors else 0)
