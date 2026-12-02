Warband Calendar Companion (PC 프로그램)
=======================================

브라우저가 아니라 **프로그램 창**이 바로 열려요. 하나의 프로그램으로 모두 처리해요.
  - 와우 폴더 자동 찾기 + 애드온 설치/업데이트
  - 게임에서 로그아웃/리로드하면 Warcraft Logs 점수를 자동으로 받아서 애드온에 넣기
  - 모바일 연동 (Google Drive 동기화 · 모바일 웹 페이지 · QR 실시간 연결)
  - 새 버전 자동 확인 / 업데이트 (GitHub 릴리스)
  - 컴퓨터를 켤 때 자동 실행

처음 쓰는 방법
  1. "START.bat" (프로그램 실행) 을 더블클릭하세요.
     (Python 3 이 필요해요. 없으면 https://www.python.org/downloads/ 에서 설치 - 첫 화면의 "Add python.exe to PATH" 체크)
  2. 프로그램 창이 열려요. 1 → 2 → 3 단계를 차례로 하면 끝!
  3. 창을 닫을 때 '종료 / 작게 줄여 두고 계속 실행 / 취소' 중에서 고를 수 있어요.

계정 정보(Warcraft Logs 키)
  - '로그 점수' 화면에 입력하고 '저장하고 연결 확인'을 누르면 저장돼요. 프로그램을 다시 켜도 남아 있어요.
  - 비밀키는 Windows 보호 기능(DPAPI)으로 암호화해서 저장돼요. 이 PC의 이 Windows 계정에서만 읽을 수 있어요.
    (설정 파일을 다른 PC로 옮기면 비밀키만 다시 입력하면 돼요)

Python 이 없는 다른 컴퓨터/다른 사람에게 주려면
  - "BUILD-EXE.bat" (exe 만들기) 을 한 번 실행하면 dist 폴더에 WarbandCalendar.exe 가 만들어져요.
  - 그 exe 파일 하나만 전해 주면 돼요. 받는 사람은 더블클릭만 하면 되고 Python 이 필요 없어요.
  - 각자 자기 Warcraft Logs 키를 넣어서 써요.

문제가 생기면
  - %APPDATA%\WarbandCalendar\app.log 를 확인하세요. (오류 내용이 기록돼요)
  - 설정 파일: %APPDATA%\WarbandCalendar\config.json

고급 (명령줄)
  python companion.py [--no-gui] [--minimized] [--port 8765]     (--no-gui: 창 없이 실행, 브라우저 제어판 http://localhost:8765/app)
  python wcl_sync.py sync --dry-run | sync | zones               (점수 동기화 엔진 단독 사용)
  python calendar_server.py --export calendar.json               (폰 화면용 데이터를 파일로 내보내기)
