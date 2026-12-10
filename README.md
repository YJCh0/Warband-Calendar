# Warband Calendar

**English** | [한국어](README.ko.md)

A World of Warcraft (retail) add-on (Korean name: 전투부대 달력) that shows the calendar invites of **every character on your account** in one place, and lets you manage responses, notes, alerts and Warcraft Logs scores.
It has two parts: the in-game add-on and a **PC program** that runs on your computer (log score sync, mobile access, updates).

> The logic was verified against a mock WoW API. If something behaves differently in the real game, see [Troubleshooting](#troubleshooting) and let us know.

---

## Contents

1. [What's in the package](#whats-in-the-package)
2. [Installation](#installation)
3. [Features](#features)
4. [Using the calendar](#using-the-calendar)
5. [Alerts / reminders](#alerts--reminders)
6. [Settings window](#settings-window)
7. [Language (English / 한국어)](#language-english--한국어)
8. [Raid presets](#raid-presets)
9. [Slash commands](#slash-commands)
10. [Log scores (Warcraft Logs)](#log-scores-warcraft-logs)
11. [Calendar in the PC program](#calendar-in-the-pc-program)
12. [Google Drive sync (even with the PC off)](#google-drive-sync-even-with-the-pc-off)
13. [Mobile](#mobile)
14. [Updates (GitHub releases)](#updates-github-releases)
15. [How data is stored](#how-data-is-stored)
16. [Known limitations](#known-limitations)
17. [Troubleshooting](#troubleshooting)
18. [Security / privacy](#security--privacy)
19. [Diagnostics](#diagnostics)

---

## What's in the package

```
WarbandCalendar-Companion/
  README.md / README.ko.md               ← this document (English / Korean)
  1_WoW_AddOn/
    WarbandCalendar/                     ← put this folder into World of Warcraft/_retail_/Interface/AddOns/
      WarbandCalendar.toc / WarbandCalendar.lua / WarbandCalendarData.lua
  2_PC_Program/                          ← do NOT put this into the game folder; keep it anywhere (e.g. Desktop)
    START.bat                              double-click to run (needs Python 3)
    BUILD-EXE.bat                          build WarbandCalendar.exe once (runs without Python)
    companion.py / gui.py / gui_calendar.py  program core / window (tkinter) / calendar page
    i18n.py / lang_ko.py                   language support / Korean text
    report_pdf.py                          offline response PDF for Google Drive
    apps_script/Code.gs                    mobile web page (Google Apps Script)
    wcl_sync.py / calendar_server.py      log score sync / mobile engine
    app/index.html                        browser control panel used with --no-gui (normally unused)
    mobile/index.html                     the phone page
    updater.py                             update check / self-update (GitHub releases)
    build_exe.py                           exe build (shared by BUILD-EXE.bat and the GitHub release build)
    make_icon.py, requirements.txt, README.txt
  .github/workflows/release.yml          builds the exe automatically when a GitHub release is published
```

Keep the two folders **side by side, as unzipped**. The program's **Install add-on** button and `BUILD-EXE.bat` take the add-on files from the neighbouring `1_WoW_AddOn` folder.

**New here? Just double-click `2_PC_Program/START.bat`.** Add-on install, log scores, mobile access and start-with-Windows all live in that program.

---

## Installation

### The easy way (the program does it)
1. Double-click **`START.bat`** in `2_PC_Program`. (Without Python 3, install it from <https://www.python.org/downloads/> and tick *Add python.exe to PATH* on the first screen. The first start installs the required components automatically.)
2. A normal **program window** opens (not a browser). Follow the steps:
   - **① WoW folder**: found automatically. If not, pick the 'World of Warcraft' folder with **Choose folder…**.
   - **② Install the add-on**: one click installs it to `Interface/AddOns/WarbandCalendar`. (When a new version ships the same button becomes *Update*. The previous files are kept as `.bak`, downloaded log scores are never deleted.)
   - **③ Create the save file in game**: log in on a character, then log out (or `/reload`).
   - **④ Log scores (optional)**: see [Log scores](#log-scores-warcraft-logs).
3. In game, open the calendar with `/wcal` (or the minimap button).

When closing the window you can choose **quit / minimize and keep running / cancel**. Quitting also stops mobile access and auto sync. To keep it running all the time, turn on **Settings → Start with Windows**.

### For other PCs / other people
- Hand over the whole `WarbandCalendar-Companion` folder (the other person needs Python), or
- run **`BUILD-EXE.bat`** once: it creates a **single file**, `dist/WarbandCalendar.exe`. Give people just that file — they double-click it, **no Python needed**. The add-on is inside the exe, so it installs from the program.
- Everyone uses **their own Warcraft Logs key**. Settings are stored only on each PC (`%APPDATA%\WarbandCalendar\config.json`).
- New versions arrive through [updates](#updates-github-releases).

### Installing only the add-on
Copy `1_WoW_AddOn/WarbandCalendar` to `World of Warcraft/_retail_/Interface/AddOns/`. Without log scores or mobile access, this alone gives you every calendar feature.

**Interface number**: if `## Interface: 120007` in the `.toc` doesn't match your client, it may show as "out of date". Replace it with the result of `/dump select(4, GetBuildInfo())` in game.

---

## Features

### Calendar
- **Invites of all your characters** merged into one calendar. (Log in on each character at least once.)
- The event list only holds calendar invites (personal, guild, community).
- The game calendar's own entries can be shown as **soft colored ribbons** at the top of the days (Settings → Calendar display, three switches, off by default):
  - **Festivals**: Darkmoon Faire and holidays (one color per festival).
  - **Weekly events**: PvP brawls (red), bonus events and timewalking (gold).
  - **Raid schedule**: the current raid's opening day (orange), raid reset days (gray-blue), and raid lockouts ending that day for all your characters (violet).
  - Multi-day entries run across the days as one ribbon and keep their row; the name is on the first day (and at the start of each week).
  - When several overlap, only the first ribbon (behind the date) carries its name; the others are **thin color lines** under it, so the day's events keep their room.
  - **Simple ribbons** (Settings → Calendar display) makes every ribbon a thin line, names only in the day list and the hover.
  - **Hover a day** for everything on it: the game's entries (which raids reset, whose lockouts end) and every event with your response and who accepted.
  - Clicking a day also lists that day's entries at the top of the right panel (hover one for details).
  - These come from the game calendar. Turning a switch on also turns on the matching filter of the game's own calendar (some, like raid resets, are off there by default), otherwise the game sends nothing to show. A switch only changes something in months that have such entries.
- **Raid week counter**: above the calendar, e.g. "The Venomous Abyss · Week 16 · day 107" — weeks since the current raid opened in your region (week 1 = the opening week). Current season only. On by default (Settings → Calendar display).
- **Time zones**: event times are **realm (server) time**, like the game's own calendar. When your clock differs from the realm's (playing outside the realm's time zone), countdowns and alerts still use the real moment, and the detail window adds your time, e.g. `20:00 (realm) · your time 13:00`. In the PC program and on the phone, **Times in my time zone** (Settings → Calendar display / ⚙) shows every event in that device's time, on the right day; the detail then shows the realm time as well. In Korea nothing changes (realm and local time are both KST).
- The PC program and the phone page show the same ribbons and week counter. They start from the add-on's settings; **PC: Settings → Calendar display**, **phone: ⚙ at the top** change them for that device only.
- Each day cell shows **time + title**, and below it **your accepted character** (class color). On **busy days** (more events than fit) every event becomes **one line** (time + title), up to four, and the rest are counted in **+N**.
- **Events with the same day, time and title** are kept **apart** by event ID. Same titles get numbers like `Mythic #1`, `Mythic #2`. (The same event seen by different characters is merged.) If **each event shows up twice per character**, type `/wcal merge` (events with the same title and time are merged).
- **Overlap warning**: two or more events at the same time get an orange `Overlap` in the day cell, `[Overlap]` in the list and `N more event(s) at the same time` in the detail window. Saving an event at a time that is already taken asks first, and **events you accepted / are tentative for that overlap** trigger an alert.
- The **title color** is your response: accepted = green, tentative = orange, declined = red, no reply = gray.
- The **background color** is the difficulty (item quality colors): mythic = legendary (orange), heroic = epic (purple), normal = rare (blue).
  - The difficulty is read from the raid chosen for the event (e.g. `Raid - Raid Name (Mythic)`), not the title. Order: difficulty ID → text such as "(Mythic)" → event title.

### Right panel (Selected day / Upcoming)
Two tabs at the top of the panel.
- **Selected day**: that day's events, **accepted / target** per event (e.g. `18/20`), and a `[Note]` mark on events with your note. Selecting an event shows its **description** and **your private note** below, which you can save or delete right there.
- **Upcoming**: like the mobile page, **the next 30 days in date order** as cards (scroll with the mouse wheel). The left stripe is the difficulty, then date and weekday, `21:00 Title`, `Mythic Raid accepted 6/20` (difficulty · whole raid accepted/target), **your invited characters and their responses** (e.g. `Monktank(Confirmed) Paltank(Invited)`, up to two lines), and on the right the `Locked` · `Overlap` · `Note` marks and **time left (2d / 3h)**. Events that started more than 4 hours ago drop off. Clicking an event in another month jumps there and opens it.
- Click an event to open its detail window.

### Detail window
- **Left**: title (difficulty color), date and time, raid/dungeon, creator, description (scrolls), your private note, summary
  - count per response (accepted / tentative / declined / no reply)
  - **target size**: mythic 20, heroic/normal 30 → "Short N / Full / Over N"
  - **class icons** for all 13 classes, like the game's calendar: classes with accepted players in color with a count, missing classes in gray. Hover an icon for the names. On the right: **Missing classes N** (raids).
  - **[+] Log details** folds out the **average log score** and **average per role (tank/healer/dps)**. Folded by default; the choice is remembered.
- **Top right**: the **log basis** (which raid/difficulty the scores use) and the **`Set basis`** button. See [Log scores](#log-scores) below.
- **Right**: **every** invitee (scrolls when long) — name | avg log | status (accepted green / tentative orange / declined red)
  - Grouped like the phone page: **Tank (blue) / Healer (green) / DPS (red) / Unknown role**. Each group header shows how many accepted and the accepted players' average log. Roles need log data.
- Your response buttons: **Accept / Tentative / Decline** (tentative only for personal events, guild events use "Sign up")
- **Other characters' events** open too. They show what was saved on that character; response/management buttons are hidden, and it tells you **which character to log in on (one per line, class-colored name + status)**. The window grows to fit many characters.

### Events you manage
As the creator or a moderator you get more:
- Click an invitee row → **Confirm (counts as accepted) / Standby / Out (counts as declined) / Make or remove moderator / Remove invite**
- **Invite** by name
- **Edit the event description** (the calendar's shared note) right in the detail window: **Edit** next to *Event description* → type → **Save** (Esc or **Cancel** to leave it). Everyone invited sees it. Only the creator and moderators get the button; your private note below stays yours.
- **Lock / unlock** the event
- **Delete** the event (asks first)
- **Locking** also saves the event (UpdateEvent), so the server has it. Locked events get a **`Locked` mark** in the cell and list, and **`[Locked] Responses can't be changed`** in the detail window. (The button becomes `Unlock`.)
- **New event**: the big **`+ New event`** button at the top right, **double-click a day**, or `/wcal new`
  - Enter title, date, time, **type** (raid · dungeon · PvP · meeting · other as buttons) and description.
  - **Pick the raid/dungeon from the list.** Each row shows the **difficulty in its quality color** (e.g. `Mythic  Raid Name`). By default only **current-expansion raids** show; use the difficulty buttons (All · Mythic · Heroic · Normal) and "Current expansion only" to change that. **LFR is excluded.**
  - **Characters to invite** (comma-separated) are invited one by one right after the event is created and its details open.
  - **Load preset** fills the invite list from a saved raid preset, and if the preset has an **event template**, also the title, raid, difficulty, time and description. See [Raid presets](#raid-presets).
- **Edit event**: "Edit event" in the detail window changes the same fields. **After saving you are back in that event's details.**
- **Invite players**: type several names (comma-separated) below the detail window and press "Invite". The calendar handles one action at a time, so invites go out one by one. The Blizzard calendar doesn't need to be open.
- **Delete event**: your own events are deleted for everyone.
- **Copy weekly**: copies the open event to the same weekday and time for the next N weeks (1-12). The calendar can't create events back to back, so **each week waits for the previous one**. Failed weeks are reported, and pressing "Copy weekly" again **resumes from the failed week**. Afterwards the first copy's details open.
  - WoW may restrict some calendar saves for add-ons. If saving fails, use **Open in Blizzard calendar** in the editor.
  - Weeks more than a month away from the viewed month are skipped; move to that month and copy again. Invitees may not be copied.

### Leaving an event you were invited to
- If you were invited by mistake (or just want it gone), **Leave event** at the bottom of the detail window removes it **from your calendar only**. The event itself stays, and so does everyone else's invite. It asks first.
- Only the creator sees **Delete event**, which deletes it for everyone. Moderators also get **Leave event**.

### Inviting to your group (raid time)
- **Invite accepted players to group (N)** in the detail window (**event creator or moderator only**, like the other management buttons) invites everyone who **accepted / was confirmed / signed up** into your party or raid in one go. N is how many still need an invite.
- Skipped: tentative, declined, standby and invited-only players, **your own characters**, and anyone already in your group.
- Invites go out every 0.3 s. A party holds 5, so after the first 4 the add-on waits until someone joins, **converts the party to a raid**, and sends the rest (up to 90 s of waiting).
- Only the event's **creator or a moderator** (anyone who can invite on the calendar) sees this button. Works when you are not in a group or are the leader/assistant. Not in combat. Players who are offline or in another group get the usual WoW error.

### Log scores
- Used in the detail window's "Avg log" column, the summary average and the per-role averages.
- Scores **match the event's raid and difficulty** (a mythic event shows mythic logs for that raid).
- **Healers use healing logs (HPS).** Without a healing log they show "-" instead of a DPS score.
- Score colors follow the Warcraft Logs palette (gray, green, blue, purple, orange, pink, gold).

#### When the raid leader writes a different raid or difficulty
Sometimes the title says "Heroic" while the raid location is "Raid Name (Mythic)", and the scores end up on the wrong difficulty. For that:
- **Automatic warning**: the detail window shows `! Difficulty mismatch · location Mythic / title Heroic`, or `! Raid mismatch` when the title names another raid. The mobile page shows the same warning and a `[Check difficulty]` tag.
- **Set basis**: the **`Set basis`** button in the detail window → **pick the right raid and difficulty** from the current-season raids (no LFR) and save. The event's **title color, target size, log scores and cell color** all follow it, marked `(manual)`. Score sync uses it too. **Back to automatic** undoes it. It is stored only on your PC (other people's calendars don't change).
- **Scores per raid**: scores are stored **per raid**, so events for different raids don't overwrite each other.
- When a player has no score for that raid, **another raid's score** is shown with an **orange `*`**, and the detail window says `some ○○ scores`.
- Older score files (without raids) still load. Press **Sync now** once in the program to split them per raid.

### Minimap button
- Left-click: open/close the calendar
- Right-click: refresh
- Shift + right-click: settings
- Drag: move
- The icon is **a calendar showing today's date** (server date; updates at midnight).
- A **red number** shows unanswered events.

### The game's calendar button
The game's own calendar button (the clock/calendar on the minimap, or the calendar keybind) **opens Warband Calendar**. To switch, use the calendars themselves:
- **Blizzard calendar** in Warband Calendar's title bar (top right) opens the Blizzard calendar, and from then on the game's button opens it too.
- **Warband Calendar** just above the Blizzard calendar switches back.
- Hold **Shift** while clicking the game's button to get the Blizzard calendar once. The event editor's *Open in Blizzard calendar* still opens the original.

---

## Using the calendar

1. Open it with `/wcal` or the minimap button.
2. `<` `>` change the month, `Today` jumps to today.
3. Click a day to list its events on the right; the **top event is selected and its detail window opens** (also from the Upcoming tab; `(+N)` at the top when there are many). Days without events close the detail window.
4. Click an event to open its details.
5. **Accept / Tentative / Decline** update the screen immediately. If the server doesn't seem to take it, a chat message tells you.
6. **Alerts: On/Off** and **Settings** at the top toggle alerts and open the settings window.

> Accepting and declining work without opening the Blizzard calendar. (The add-on preloads the calendar UI without showing it.)

---

## Alerts / reminders

While the add-on runs it alerts you with a **chat message + on-screen alert + sound**:

| When | Default timing |
|---|---|
| Right after login | summary of unanswered events, events you attend in the next 24 hours |
| New invite | when you are invited while online (with the invited character's name) |
| Unanswered events | 24 hours and 3 hours before start |
| Events you accepted / are tentative for | 60 and 10 minutes before start (with the attending characters) |
| Repeat for unanswered events | every N minutes (default: off) |

- Alerts: **left-click** opens that day, **right-click** closes. Several alerts queue up.
- **Four styles** (Modern / Classic / Minimal / Neon) with a **live preview** in the [settings window](#settings-window). Default: Modern.
- The alert icon is **a calendar with the event's date**; its top band follows the difficulty color.
- Alerts are themed by **difficulty**: mythic = orange, heroic = purple, normal = blue.
  **Tentative events**, **events of unknown difficulty** and the multi-event login summary are **gray**.
  - The stripe, border, icon frame and time-left bar take that color, and the background gets a hint of it.
  - The pill at the top right shows your status: **Needs reply** (red) / **Attending** (green) / **Tentative** (orange).
  - Alerts fade in and out, and the bottom bar shows how long they stay.
- Calendar times are **server time** and are corrected for your PC clock.
- Each alert fires once (not again after relogging).
- All timings, the sound and the display time are configurable in the [settings window](#settings-window).

---

## Settings window

Open it with the **Settings** button above the calendar, `/wcal config`, or Shift + right-click on the minimap button.

**Calendar display**
- **Festivals / Weekly events / Raid schedule**: Show / Hide each (default Hide). Hover a button to see what it covers.
- **Raid week counter**: Show / Hide (default Show)
- **Simple ribbons**: On / Off (default Off) — every ribbon as a thin color line

**Alerts**
- alerts on/off
- alerts for events you attend (N minutes before, comma-separated — e.g. `60, 10`)
- alerts for unanswered events (e.g. `1440, 180`)
- repeat for unanswered events (every N minutes, `0` = off)
- alert display time (5-30 s)
- alert sound: **pick from the list** — Ready check / Raid warning / Alarm / Whisper / Off (plays when picked), plus a test button (each press cycles mythic → heroic → normal → gray)

**Alert style (preview)**
- Modern / Classic / Minimal / Neon. The preview below changes right away and real alerts use it.
- Switch the preview's difficulty (mythic · heroic · normal · gray) and status (needs reply · attending · tentative) to see the colors. The time-left bar moves like the real thing.
- **Test alert** shows a real alert.

**Display**
- UI scale 0.6-2.0
- font size offset -2 to +6
- UI font: **pick from the list**, or type a **font file path** (e.g. `Fonts\2002B.TTF`) or a **game font name** (e.g. `GameFontNormal`)
  - invalid values are reported in chat and the current font stays.
- Background color: 8 colors (navy, black, gray, brown, green, purple, red, teal) and an opacity slider. Swatches show **the vivid color**; the actual background uses a darker version so text stays readable. The selected swatch has a gold border.

**Raid presets**
- **Save event template too** (default on): presets also store title, raid, difficulty, time and description, and fill them in for new events.
- **Split main/bench** (default on): lets you choose **main only / everyone** when loading or inviting.
- **Roster saves** (default accepted + tentative): whether "Save roster as preset" stores **accepted only** or **tentative too**.
- **Open preset manager**


**Language / 언어**: Auto → 한국어 → English (applies after reloading the UI). See [Language](#language-english--한국어).

**Reset to defaults** at the bottom only resets settings (including the alert style). Events, notes and other data stay.

---

## Language (English / 한국어)

The add-on, the PC program, the mobile page and the PDF all speak **English and Korean**.
- **In-game add-on**: follows the **game client language** by default (Korean client → Korean, anything else → English). Change it with the **Language / 언어** button at the bottom of the settings window (Auto → 한국어 → English) or `/wcal lang ko|en|auto`, then reload the UI.
- **PC program**: follows the **Windows display language** by default. **Settings → Language / 언어** offers *Automatic / 한국어 / English*; the program restarts to switch.
- **Mobile page and PDF**: follow the PC program's language (the uploaded data carries it).
- Event titles, raid names and character names are game data and are not translated. Difficulty detection understands both languages (e.g. `Mythic` / `신화`).

---

## Raid presets

Save your regular raiders under a name and load them in one go. Presets are account-wide, so every character sees the same ones.

**Creating**
- **Save roster as preset** in an event's details → enter a name. The event's accepted players (plus tentative, depending on settings) are stored; **your own characters are left out automatically.** Roles (tank/healer/dps) are filled in when log data exists. An existing preset with the same name gets the new roster but keeps the roles and bench marks set earlier.
- The **preset manager** (`/wcal preset`, the settings window, or "Manage presets…" in the menu) lets you create, rename and delete presets, add names (comma-separated, `Name-Realm` for other realms), click a member to **set the role / move between main and bench / remove**, and clear the template. The top shows a summary like `Main 18 (Tank 2 · Healer 4 · DPS 12) · bench 3`.

**Using**
- **New event**: **Load preset** in the event editor → pick a preset (`main` / `all` rows when there is a bench). The invite list fills in, plus title, location, time and description when the preset has a template. Saving invites them one by one.
- **Existing event**: **Invite preset** in the detail window (with management rights) invites **everyone not invited yet**. Handy for filling weekly copies.
- WoW handles invites one at a time, so 20 people take a few dozen seconds. Progress shows in chat.

---

## Slash commands

| Command | What it does |
|---|---|
| `/wcal` | open/close the calendar |
| `/wcal new` | new event editor |
| `/wcal preset` | raid preset manager |
| `/wcal merge` | if each event shows twice per character: toggle merging events with the same title and time (old behavior) |
| `/wcal config` | open/close settings |
| `/wcal lang ko` · `en` · `auto` | change the add-on language (applies after reloading the UI) |
| `/wcal scale 1.2` | UI scale (0.6-2.0) |
| `/wcal minimap` | hide/show the minimap button |
| `/wcal alert` | alerts on/off |
| `/wcal alert test` | test alert |
| `/wcal alert sound` | alert sound on/off |
| `/wcal alert lead 60 10` | alert 60 and 10 minutes before events you attend |
| `/wcal chars` | synced characters and when they were last synced |
| `/wcal info` | stored raid/dungeon details (location, difficulty ID) — for checking odd difficulty colors |
| `/reload` | reload the UI (needed to see new log scores) |

---

## Log scores (Warcraft Logs)

WoW add-ons can't reach the internet, so the **PC program** downloads scores from Warcraft Logs and writes them into the add-on's `WarbandCalendarData.lua`. Everything is set up on the program's **Log scores** page.

```
game (add-on) ──save──▶ SavedVariables ──▶ PC program ──API──▶ Warcraft Logs
      ▲                                        │
      └────── /reload ◀── WarbandCalendarData.lua ◀──┘
```

### Setup (once)
1. Warcraft Logs site footer → API → **Manage clients** → **Create Client** (any name, **V2**). Copy the **Client ID** and **Client Secret**. (The secret is shown only once.)
2. Paste them on the program's **Log scores** page and press **Save and test**. They persist across restarts. The secret stays on this PC and is **encrypted** with Windows protection (DPAPI), so it isn't readable in the settings file. When moving the settings to another PC, just enter the secret again.

### Everyday use
1. When you log in, the add-on stores events and invitees (the calendar doesn't need to be open).
2. When you log out or `/reload`, the program notices and fetches scores (with **Auto sync** on, within minutes). Progress shows in the **Activity log** on the same page.
3. `/reload` in game to see the new scores. (WoW only reads data files at login/reload.)

Press **Sync now** to fetch right away.

### How it works
- **Who**: invitees of upcoming **raid** events, except declined/out.
- **Difficulty**: scores for each event's difficulty (mythic/heroic/normal). Events with a manual **Set basis** follow it.
- **Zone**: picked automatically from the raid name on the event. Scores are stored **per raid**.
- **Healers**: detected from the spec in their logs and looked up again by **healing (HPS)** score. "-" without a healing log.
- **Cache**: scores are reused for 12 hours to save API points.
- **Safety**: if the realm list or every score fails, the existing score file is not overwritten.
- Characters whose realm can't be matched are listed in the activity log. (Add `{"Realm Name": "wcl-slug"}` to `realm_aliases` in `config.json`.)

### Command line (advanced)
`python wcl_sync.py sync --dry-run` (preview), `python wcl_sync.py sync`, `python wcl_sync.py zones`. Point `--config` at `%APPDATA%\WarbandCalendar\config.json` to share the program's settings.

---

## Calendar in the PC program

The **📅 Calendar** page shows the add-on's saved events without starting the game (same content as the mobile page).
- Left: month grid. Each cell shows `21:00 Title` (stripe = difficulty, text color = my response); days that need a reply get an orange dot.
- Right: clicking a day opens **its top event's details** ("‹ Back to list" shows the whole day and the **Upcoming** list). Click a title for details (my characters' responses, notes, raid size vs. target, average log, invitees grouped by tank/healer/dps, and the **class icons** — accepted classes in color with a count, missing ones gray; hover for names).
- At the top: **pick a character**, **Needs reply only**, month navigation.
- **Copy who hasn't replied / Copy accepted list** below the details produce text ready for Discord.
- It refreshes within seconds after you log out or `/reload`.

---

## Google Drive sync (even with the PC off)

Every time you log out of the game, the program uploads the latest events and raid responses to the `WarbandCalendar` folder in your Google Drive. On your phone you use the **mobile web page** (default), and a **PDF** is kept for when there is no internet. Works **even with the PC turned off**.

Files in the Drive folder
- `calendar.json` — events and responses
- `viewer.html` — the phone page (updates together with the program)
- `Raid responses.pdf` (`레이드 응답 현황.pdf` in Korean) — offline backup (can be turned off)

**Setup 1 — upload to Drive (once)**
1. Install and sign in to **Google Drive for desktop** on the gaming PC. A folder such as `G:\My Drive` appears in Explorer.
2. Turn on **Mobile → Google Drive sync** in the program. The folder is found automatically; otherwise use **Change folder**.

**Setup 2 — create the mobile web page (once, ~5 minutes)**
**📱 Mobile web page → Set up** in the program opens a step-by-step guide.
1. **Open a new Apps Script project** → the Google Apps Script editor opens (same Google account as the PC).
2. **Copy code** → delete everything in the editor, paste, save (Ctrl+S).
3. Top right **Deploy → New deployment** → gear icon → **Web app** → Execute as **Me**, Who has access **Only myself** → Deploy.
4. When asked for permission, pick your account → on "Google hasn't verified this app" choose **Advanced → Go to (project name)** → Allow. It appears because you wrote the script yourself; it only reads files in your Drive's `WarbandCalendar` folder.
5. Paste the **web app URL** (`https://script.google.com/…/exec`) into the guide and save → a QR code appears. Scan it with your phone and use Safari's **Share → Add to Home Screen** to use it like an app.

**PDF (offline)**
- In the Google Drive app on iPhone: `WarbandCalendar` → the PDF → ⋯ → **Make available offline** to read the latest copy without internet.
- It contains **events waiting for my reply**, and per event the raid accepted/target and shortfall, accepted (tank/healer/dps) · tentative · no reply · declined lists, and missing classes.

**When is it uploaded**
- when the save file changes (log out or `/reload` in game) — works without a log score key
- when new log scores arrive, and when you press **Save now**
- the mobile web page re-reads Drive when opened, on **Refresh**, and every 5 minutes while open.

**Good to know**
- Raid responses only update **while you are in game** (Blizzard offers no way to read the calendar outside the game). Check the "Game data as of …" time at the top.
- The mobile web page needs internet. Google may show a banner like "This application was created by a Google Apps Script user" at the top.
- It only opens when signed in to your Google account (access "Only myself"). To show raiders, sharing the PDF is safer.

---

## Mobile

See the events, invitees and log scores collected in game **in your phone browser**. It is not an App Store app; you use **Add to Home Screen** in the phone browser to make it feel like one. (Read-only — accept/decline only in game.)

```
game ──▶ SavedVariables ──▶ PC program ──▶ phone (same Wi-Fi, or anywhere through the tunnel)
```

On the program's **Mobile** page:
1. A **QR code** is shown. Scan it with the phone camera to open — nothing to type or paste.
2. Use **Add to Home Screen** in the browser menu to use it like an app.
3. If Windows Firewall asks the first time, allow **Private networks**.

**External network**: the switch on the same page creates an address and QR code that work anywhere.
- `cloudflared` is needed once: run `winget install --id Cloudflare.cloudflared` in a command prompt (the page tells you).
- It runs **inside the program without a window** (no black console). Status and errors go to the **Activity log**, and it stops with the switch or when the program quits. If the connection drops, the switch turns off and the log says so.
- The address **changes every time** it is turned on. Scan the new QR and recreate the home-screen icon. The address contains an access code, so nobody can open it without it.
- The PC must be on with the program running.

**What the phone page shows** (bottom tabs: Calendar / Upcoming / Characters / Refresh)
- **Summary at the top**: next event you attend (today/tomorrow, time left), events that **need a reply**, events you attend in the next 7 days. Tap a number to jump to that list. The Upcoming tab icon carries the needs-reply count as a red badge.
- **Filters**: pick a character (only its events and responses), All / **Needs reply** / Attending, difficulty (mythic · heroic · normal). Filters are remembered.
- **Calendar**: event times per cell (stripe = difficulty, text color = my response), an orange dot on days that need a reply. **Swipe left/right** to change the month. Tap a day to list its events below.
- **Event cards**: time, title, difficulty, raid accepted/target, locked · overlap · note · check-difficulty tags, time left, **each of my characters' responses** (accepted first).
- **Characters tab**: per character the attending / needs-reply / total counts, next event and **last update time** (orange after 3 days). Tap one to see only its events.
- **Event details**: difficulty and location, description, private note, shortfall vs. target, average log, response ratio bar, **invitees grouped by tank/healer/dps** (with role averages), filtering by response, **class icons** (accepted in color with a count, missing in gray; tap one for names), and **Copy who hasn't replied / Copy accepted list** (text ready for Discord or chat).
- Without a connection it shows the last data received.

**Good to know**
- The data is as of **the last time the game saved it (log out or `/reload`)**.
- On the local network only connections from the same Wi-Fi (private network) or Tailscale open without a code. The program's settings (including the browser control panel) only open **on this PC**.
- Neither the phone nor the PC program can respond to or edit events; there is no official way to change the calendar outside the game.

---

## Updates (GitHub releases)

New versions are published as *releases* of the GitHub repository **[YJCh0/Warband-Calendar](https://github.com/YJCh0/Warband-Calendar/releases)**. The program checks for the latest release at start and every 6 hours and shows **"New version available · 2.5 → 2.6"** at the top of the window.

**For users**
- Using the exe: **Update now** → it downloads the new exe, swaps itself and restarts. Settings, keys and Drive setup stay.
- Using `START.bat` (Python): **Download page** → download the new `WarbandCalendar-Companion.zip` and replace the files.
- After the restart, if **"The WoW add-on has a new version too"** appears, press **Update add-on** (and `/reload` if the game is running).
- **Later** hides the notice for that version. **Settings → Updates** turns the automatic check off or checks right now.
- The mobile web page (Google Apps Script) usually **doesn't need reinstalling** — the program uploads the new page to Drive. If a version changes the script itself, the *Mobile* page says so → **Set up again → Copy code** → paste into the editor and save → **Deploy → Manage deployments → ✏ Edit → Version: New version → Deploy** (the URL stays the same).

**Once: create the repository (maintainer)**
1. On GitHub: **New repository** → name `Warband-Calendar` → **Public** → Create.
2. On the repository page choose **uploading an existing file** → drag **everything inside** the unzipped `WarbandCalendar-Companion` folder (`.github`, `1_WoW_AddOn`, `2_PC_Program`, `README.md`, `README.ko.md`, `.gitignore`) → **Commit changes**.
   - If you can't see `.github`, enable **View → Hidden items** in Explorer. This folder makes the exe build automatically.
   - If `.github` is missing after the upload: **Add file → Create new file** → name `.github/workflows/release.yml` → paste the file's content (open it in Notepad) → **Commit**.
3. Check that **Settings → Actions → General** allows all actions (the default).

**Publishing a new version (every time)**
1. Upload the changed files (**Add file → Upload files**, same locations).
2. **Releases → Draft a new release** → type a **higher** tag such as `v2.6` under *Choose a tag* → title and notes → **Publish release**.
3. The **Actions** tab runs "Release build" (about 5 minutes). Then `WarbandCalendar.exe` and `WarbandCalendar-Companion.zip` are attached to the release. Users are notified only after the exe is attached.
   - The version number comes from the tag and is written into the program and the add-on (`.toc`). No need to edit it in the code.
   - A red ✗ means it failed; click it and capture the error. **Re-run jobs** retries without deleting the release.

**Good to know**
- The repository must be **public** so people can download without a key. The code contains no personal data (keys and settings stay on each PC).
- The exe is unsigned, so Windows *SmartScreen* may warn on first start → **More info → Run anyway**.
- The in-game add-on can't reach the internet, so update notices only appear in the PC program.

---

## How data is stored

Every time you log in on a character, the add-on records **that character's calendar** in account-wide storage.

- Location: `WTF/Account/<account>/SavedVariables/WarbandCalendar.lua` (the game writes it on log out / `/reload`)
- Content: per-character event snapshots, raid locations and difficulties, invitee lists (name, class, status), private notes, **per-event log basis**, **raid presets**, alert history, settings
- After login the add-on records the calendar automatically and opens raid/dungeon events one by one to read difficulty and invitees (in the background; it pauses while you look at details or open events yourself).
- Old event data is cleaned up after about 45 days.

---

## Known limitations

- Only the **logged-in character's calendar** can be read (WoW API restriction). Invites of characters you never logged in on don't show, and responses made on another character only appear after logging in on it again.
- **Responding and managing only work on the character that has the event.** Other characters' events show saved data.
- **Alerts only work while the game runs.** (No phone notifications yet.)
- Creating, editing and copying events only work as far as WoW allows add-ons. If blocked, use the Blizzard calendar.
- New log scores need a **`/reload`** to show. The program never sends keystrokes to the game.
- "Missing classes" means **at least one accepted player per class (13 classes)**. There are no per-class targets.
- Target sizes are fixed at **mythic 20 / heroic 30 / normal 30** (the `DIFFICULTY` table in the code).
- Some management functions (remove moderator, invite by name, lock, delete) report "Not supported by this client" when the client lacks them.
- Log scores use Warcraft Logs' **best performance average**.

---

## Troubleshooting

| Problem | What to check |
|---|---|
| The add-on shows as "out of date" | Set `## Interface:` in the `.toc` to the result of `/dump select(4, GetBuildInfo())` |
| Other characters' events are missing | Log in on that character once (add-on enabled) → check `/wcal chars` |
| Difficulty colors are wrong | `/wcal info` shows the stored location and difficulty ID. Check that the event has a raid (location + difficulty) set |
| Every log score is "-" | `WarbandCalendarData.lua` is empty or the sync hasn't run. Preview with `python wcl_sync.py sync --dry-run` → `sync` → `/reload` in game |
| Some scores are "-" | That player has no log (healers: no healing log) or the realm couldn't be matched. See the warnings and add `realm_aliases` |
| "Couldn't load the realm list" | Internet connection / client ID and secret. The existing score file is not overwritten in that case |
| Authentication failed | Save the client ID/secret again on the 'Log scores' page and test. A new client needs its own secret |
| Error when changing the font | Invalid fonts are rejected and the current one stays. Path e.g. `Fonts\2002B.TTF`, name e.g. `GameFontNormal` |
| Accept/decline seems to do nothing | The screen changes immediately. If chat says the server doesn't have it, check the Blizzard calendar and let us know |
| Turn off start with Windows | 'Settings' → *Start with Windows*. Quit a running copy with 'Quit program' or Task Manager |
| The phone can't open it | Is the program running, is the phone on the same Wi-Fi? Scan the QR again. Allow *Private networks* in Windows Firewall. Away from home, use the external network switch on 'Mobile' |
| "No access" on the home-screen app | The tunnel address changed. Scan the new QR and recreate the icon |
| Invites fail without the Blizzard calendar | Invites wait for each previous calendar action and go out one by one. If it still fails, send us the chat messages |
| Deleting fails | Your own events are deleted; invites are only removed from your calendar. Check the chat message |
| Weekly copy stops halfway | Chat lists the failed weeks. Press "Copy weekly" again to resume |
| The phone shows old data | `/reload` in game (that writes the save file), then Refresh on the phone |
| The program doesn't start or buttons don't react | Open `%APPDATA%\WarbandCalendar\app.log` and send us the last error. A second start shows a notice instead of a window (check the taskbar). Without a window: `python companion.py --no-gui` (browser at http://localhost:8765/app) |
| Account details aren't saved | Press *Save and test* on 'Log scores' ("A secret is saved" then shows). Settings copied from another PC need the secret again |
| The WoW folder isn't found | Use **Choose folder…** on 'Get started' to pick `World of Warcraft` (or `_retail_`) |
| Settings are messed up | **Reset to defaults** at the bottom of the settings window |

Turn on Lua errors with `/console scriptErrors 1` or use an add-on such as BugSack, and send the full message — it makes the cause much easier to find.

---

## Security / privacy

- Treat the **Client Secret like a password**. Don't send the settings file (`%APPDATA%\WarbandCalendar\config.json`) to anyone or show it in videos, screenshots or on GitHub. If it leaks, delete the client on Warcraft Logs and create a new one.
- The program only **reads your SavedVariables file**, **queries public ranking data on Warcraft Logs**, and writes the result to `WarbandCalendarData.lua` in the add-on folder.
- The add-on stores events, invitees and notes only in SavedVariables on your PC. Nothing is sent anywhere.

## Diagnostics
- A red ⚠ bar at the top means part of the screen couldn't update. Press **Settings → Copy diagnostics** and send it.
- Errors are also logged to `%APPDATA%\WarbandCalendar\app.log`.
- "Start with Windows" creates/removes `WarbandCalendarCompanion.vbs` in the Startup folder.
- "External network" needs cloudflared (`winget install --id Cloudflare.cloudflared`); otherwise the activity log tells you.
