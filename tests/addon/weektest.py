exec(open("run.py").read().split("# ---------------- E) 지난 명단 불러오기 ----------------")[0])
print("week label:", repr(strip(f.raidWeek._text)))
S = G.WarbandCalendarSettings
btn = [b for b in S.kindBtns.values() if b.key == "raidWeek"][0]
print("btn:", strip(call(btn, "GetText")))
call(btn, "Click"); pump(2); print("after off:", repr(f.raidWeek._text), strip(call(btn, "GetText")), DB.settings.raidWeek)
call(btn, "Click"); pump(2); print("after on:", repr(strip(f.raidWeek._text)), DB.settings.raidWeek)
# opening day ribbon in August
rb = [b for b in S.kindBtns.values() if b.key == "showRaid"][0]; call(rb, "Click")
L.execute("ShiftMonthForTest = nil")
print("items Aug 20:", [it.label for it in L.eval("function(f) return f.DayItems(2026, 8, 20) end")(f).values()])
print("items Aug 18:", [it.label for it in L.eval("function(f) return f.DayItems(2026, 8, 18) end")(f).values()])
print("=== errors ===", list(M.errors.values()) if M.errors else "none")
import render
call(G.WarbandCalendarSettings, "Hide"); pump(1)
render.draw(L, M.frames, f, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "week_") + os.environ.get("WBC_LOCALE") + ".png")
