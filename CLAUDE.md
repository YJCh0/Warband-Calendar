# Warband Calendar (전투부대 달력)

The owner is Youngjun (GitHub YJCh0), a Korean WoW streamer. **Talk to him in Korean**, plainly, with a direct
recommendation rather than a long list of options. Code, comments and commit messages are in English.

Three parts that share one data flow:

```
WoW add-on (Lua)  ──SavedVariables──▶  PC program (Python/tkinter, built into one .exe)  ──JSON──▶  phone page
WarbandCalendarDB                       reads WTF/.../SavedVariables/WarbandCalendar.lua         (local server, or
                                        writes WarbandCalendarData.lua (log scores) back        Google Drive + Apps Script)
```

## Layout

| Path | What |
|---|---|
| `1_WoW_AddOn/WarbandCalendar/` | the add-on: `WarbandCalendar.toc`, `WarbandCalendar.lua` (everything, ~4,900 lines), `WarbandCalendarData.lua` (log scores; a placeholder in git, the PC program overwrites it in the user's AddOns folder) |
| `2_PC_Program/companion.py` | entry point: config, HTTP server, tray, update check, startup (VBS), `VERSION` |
| `2_PC_Program/gui.py` | main window: start, log scores, phone, **settings** pages |
| `2_PC_Program/gui_calendar.py` | the calendar page (grid, ribbons, day list, event detail, class icons) |
| `2_PC_Program/calendar_server.py` | `build_calendar()` → the JSON both the PC calendar and the phone page read |
| `2_PC_Program/season.py` | the game calendar's own entries (festivals, brawls, lockouts, resets), current raid + week counter, lane layout |
| `2_PC_Program/wcl_sync.py`, `report_pdf.py` | Warcraft Logs scores, PDF report |
| `2_PC_Program/updater.py` | self-update from GitHub releases (exe swap via `.old`/`.new`) |
| `2_PC_Program/mobile/index.html` | the phone page (one file: HTML + CSS + JS) |
| `2_PC_Program/app/index.html` | small control panel page |
| `2_PC_Program/apps_script/Code.gs` | Google Apps Script for the Drive mode (`SCRIPT_VERSION`) |
| `2_PC_Program/build_exe.py` | PyInstaller build + release zip (used by `BUILD-EXE.bat` and GitHub Actions) |
| `.github/workflows/release.yml` | on tag `v*` / published release: builds the exe, the full zip and the add-on-only zip, attaches them |
| `.github/RELEASE_NOTES.md` | notes for the next release (English, then Korean) |
| `tests/` | mock-WoW add-on tests and a phone-page smoke test (see below) |

## Languages (ko / en)

- Source strings are **English**; Korean comes from tables. Add the Korean for every new string:
  - Lua: the `KO` table at the top of `WarbandCalendar.lua`, used through `T("...")`.
  - Python: `2_PC_Program/lang_ko.py` (`T("...", *args)` formats `{0}`), language from config or Windows.
  - Phone: the `KO` object in `mobile/index.html` (`T()`); it follows the PC program's language (`lang` in the JSON).
- Korean style: friendly polite "~요" endings, short. WoW Korean terms: 탱/힐/딜, 공격대, 귀속, 난투, 맹독 심연.
- Check both languages: long English strings get cut off in fixed-width UI.

## Add-on rules (Lua 5.1 in WoW)

- The body is wrapped in `local function Main()` (run at ADDON_LOADED after the language is known). Lua allows only
  **200 locals per function**: put new helpers on tables (`f.*`, `d.*`, `PR.*`, `LG.*`, `S.*`), not new locals.
- A local used in a closure must be declared above it. Frames made further down (detail window, settings) are reached
  through their globals: `WarbandCalendarDetail`, `WarbandCalendarSettings`.
- Toggle pitfall: `x and nil or false` is always `false`. Use if/else.
- The game fonts lack many symbols (▸ ▾ emoji). Stick to ASCII like `[+]`.
- Settings live in `WarbandCalendarDB.settings`. Ribbon switches: `holidays`, `showWeekly`, `showRaid` (off by default),
  `raidWeek` (on unless `false`). `ribbonSimple` (all ribbons thin, off). PC/phone only: `localTime` (times in this device's zone). Turning one on also turns on the game calendar's own filter CVars (`f.EnableGameFilters`).

## The current raid / season (update when a new season comes out)

Kept in two places that must match: `f.SEASON` in `WarbandCalendar.lua` and `SEASON` in `2_PC_Program/season.py`
(name + US opening date; EU +1 day, KR/TW +2 days). Only the current season is listed on purpose.
Now: The Venomous Abyss / 맹독 심연, US 2026-08-18 (KR 2026-08-20). Season 3 comes with patch 12.2 (date not announced
as of December 2026).

## Time zones

Calendar times are **realm wall time**; `time()` / `datetime.now()` / `Date.now()` are the device's clock.
- Add-on: `f.RealmOffset()` = realm clock − PC clock (s). A realm time `t = time({...})` happens at `t - f.RealmOffset()`;
  "realm now" is `time() + f.RealmOffset()`. Countdowns and alerts must use that. `f.LocalTimeText()` for display.
  The realm's UTC offset is saved as `DB.realmUtc` (`GetServerTimeLocal() - GetServerTime()`) and exported as `realmUtc`.
- PC: `CalendarPage.timed_events()` copies events with `_realm`, `_abs` (real moment on this PC) and, with the
  `localTime` display setting, date/hour/minute moved to this PC's zone. Use `ev_abs()` for comparisons, `ev_dt()` for display.
- Phone: `prepTimes()` does the same (`_r`, `_abs`); `evAbs()` for comparisons, `evDate()`/`evTime()` for display.
- Tests: `tests/addon/tztest.py` (WBC_REALM_SHIFT / WBC_REALM_UTC), `tests/pc/tz_test.py`, the phone smoke test.

## Shared colors

Response colors are the same everywhere: accept `#4ee88a`, decline `#ff5f5f`, tentative `#ffab40`, pending `#cfd3dc`
(`KIND_HEX` in Lua, `KINDC` in `gui_calendar.py`, CSS vars in `mobile/index.html`).

## Tests

```
pip install lupa pillow
python tests/run_all.py              # add-on in a mock WoW, koKR + enUS (or: python tests/run_all.py lanetest)
node tests/mobile/smoke.js           # phone page with tests/mobile/fixture data (needs playwright + chromium)
python tests/pc/tz_test.py           # PC calendar time-zone logic (no window)
```

- `tests/addon/mock.lua` fakes the WoW API (frames, C_Calendar, group APIs...). Extend it when the add-on uses a new API.
  `WBC_LOCALE` (koKR/enUS) and `WBC_REGION` (1 US, 2 KR, 3 EU) select locale and region.
- `tests/addon/render.py` draws the mock frames to PNG in `tests/out/` (rough: textures are opaque, buttons have no text).
- The PC program has no automated test: run `python 2_PC_Program/companion.py` and look.
- Mock tests are not the game. Ask Youngjun to check new in-game behavior with `/reload`.

## Trying the add-on in the game

Copy `WarbandCalendar.toc` and `WarbandCalendar.lua` into `World of Warcraft\_retail_\Interface\AddOns\WarbandCalendar\`
and `/reload` in game. **Don't overwrite `WarbandCalendarData.lua` there** (it holds the user's scores) and don't commit
changes to the placeholder in git. Ask Youngjun for his WoW folder once and note it in `CLAUDE.local.md`.

## Releasing

1. Bump the version in **both** `1_WoW_AddOn/WarbandCalendar/WarbandCalendar.toc` (`## Version:`) and
   `2_PC_Program/companion.py` (`VERSION = "x.y"`). Check GitHub for the latest release first: the next number is above it.
2. Update `README.md` / `README.ko.md` (features, and the version example in the update section) and write
   `.github/RELEASE_NOTES.md` for this version (English, `---`, Korean, then the downloads line).
3. Run the tests, commit, push `main`.
4. `git tag vX.Y && git push origin vX.Y` (or `gh release create vX.Y --notes-file .github/RELEASE_NOTES.md`).
   Actions builds `WarbandCalendar.exe`, `WarbandCalendar-Companion.zip` and `WarbandCalendar-X.Y.zip` and attaches them;
   the PC program then shows its update banner. Check the run with `gh run list`.
5. CurseForge / WowUp get the add-on-only zip (uploaded by hand for now).

## Things that bit before

- PyInstaller one-file restart: child processes must start with a clean environment (`updater.fresh_env()`),
  otherwise "Can't find a usable init.tcl".
- The startup VBS must be written as UTF-16 (Korean paths) and point at the exe's folder, not the `_MEI` temp folder.
- Windows can block the default port (WinError 10013): `bind_server` falls back to other ports and saves the one used.
- `build_exe.py` stages the add-on into `2_PC_Program/addon/` for the exe; that folder is temporary and ignored.

## Ideas not done yet

- Move `WarbandCalendarData.lua` into a separate data add-on so CurseForge updates can't wipe scores.
- `release.json` for WowUp Hub, automatic CurseForge upload from Actions.
- Update the season tables when Season 3 opens.
