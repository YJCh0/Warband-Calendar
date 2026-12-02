Warband Calendar Companion (PC program)
=======================================

A normal program window (not a browser) that handles everything:
  - finds the WoW folder, installs/updates the add-on
  - fetches Warcraft Logs scores automatically when you log out / reload in game
  - mobile access (Google Drive sync, mobile web page, QR live connection)
  - update check / self-update (GitHub releases)
  - start with Windows
  - English / 한국어 (Settings → Language)

First steps
  1. Double-click "START.bat".
     (Needs Python 3: https://www.python.org/downloads/ - tick "Add python.exe to PATH" on the first screen)
  2. The program window opens. Follow steps 1 → 2 → 3.
  3. When closing the window you can choose quit / minimize and keep running / cancel.

Warcraft Logs key
  - Enter it on the 'Log scores' page and press 'Save and test'. It survives restarts.
  - The secret is encrypted with Windows protection (DPAPI); only this Windows account on this PC can read it.

Giving it to someone without Python
  - Run "BUILD-EXE.bat" once: dist\WarbandCalendar.exe is created.
  - Hand over just that exe. They double-click it; no Python needed. Everyone uses their own key.

Problems
  - See %APPDATA%\WarbandCalendar\app.log (errors are recorded there).
  - Settings file: %APPDATA%\WarbandCalendar\config.json

Advanced (command line)
  python companion.py [--no-gui] [--minimized] [--port 8765]     (--no-gui: no window, control panel at http://localhost:8765/app)
  python wcl_sync.py sync --dry-run | sync | zones               (score sync engine on its own)
  python calendar_server.py --export calendar.json               (export the mobile data to a file)

----------------------------------------------------------------------
한국어 요약
  - "START.bat" 을 더블클릭하면 프로그램 창이 열려요. 1 → 2 → 3 단계를 차례로 하면 끝이에요. (Python 3 필요)
  - 언어는 설정 → Language / 언어 에서 한국어 / English 로 바꿀 수 있어요.
  - Python 없는 사람에게는 "BUILD-EXE.bat" 으로 만든 dist\WarbandCalendar.exe 하나만 주면 돼요.
  - 문제가 생기면 %APPDATA%\WarbandCalendar\app.log 를 확인하세요. 자세한 설명은 README.ko.md 에 있어요.
