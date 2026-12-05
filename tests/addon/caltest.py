import os
from lupa import lua51
HERE = os.path.dirname(os.path.abspath(__file__))
L = lua51.LuaRuntime(unpack_returned_tuples=True)
M = L.eval('function(p) return assert(loadfile(p))() end')(os.path.join(HERE, "mock.lua"))
M.locale = "enUS"
L.execute('''
SHIFT = false
function IsShiftKeyDown() return SHIFT end
function HideUIPanel(fr) fr:Hide() end
function ToggleCalendar() Calendar_LoadUI(); if CalendarFrame:IsShown() then CalendarFrame:Hide() else CalendarFrame:Show() end end
-- Blizzard_Calendar is load-on-demand: the frame only exists after Calendar_LoadUI
local loaded = {}
EventUtil = { ContinueOnAddOnLoaded = function(name, fn) loaded[name] = fn end }
function Calendar_LoadUI() if not CalendarFrame then CalendarFrame = CreateFrame("Frame", "CalendarFrame"); CalendarFrame._shown = false; if loaded.Blizzard_Calendar then loaded.Blizzard_Calendar() end end end
''')
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "1_WoW_AddOn", "WarbandCalendar", "WarbandCalendar.lua"), encoding="utf-8").read()
L.eval('function(s) return assert(loadstring(s, "@WarbandCalendar.lua")) end')(src)("WarbandCalendar")
M.Fire("ADDON_LOADED", "WarbandCalendar"); M.Fire("PLAYER_LOGIN"); M.RunTimers(2)
G = L.globals(); W = G.WarbandCalendarFrame
def state(t):
    M.RunTimers(1)
    print(f"{t:46s} game calendar shown={G.CalendarFrame.IsShown(G.CalendarFrame) if G.CalendarFrame else None}  Warband shown={W.IsShown(W)}")
W.Hide(W)
G.ToggleCalendar(); state("1) press the game calendar button")
G.ToggleCalendar(); state("2) press it again (toggle)")
L.execute("SHIFT = true"); G.ToggleCalendar(); state("3) Shift + press"); L.execute("SHIFT = false"); G.CalendarFrame.Hide(G.CalendarFrame)
L.execute('WarbandCalendarDB.settings.replaceCal = false'); W.Hide(W); G.ToggleCalendar(); state("4) setting off"); G.CalendarFrame.Hide(G.CalendarFrame)
L.execute('WarbandCalendarDB.settings.replaceCal = nil'); W.Show(W)
L.execute('WarbandCalendarFrame.calBypass = true; ToggleCalendar()'); state("5) 'Open in Blizzard calendar' button")
L.execute('SlashCmdList["WARBANDCAL"]("config")')
print("settings button:", G.WarbandCalendarSettings and [c._text for c in []] , "errors:", len(M.errors) if M.errors else 0)
