## v1.8

- **Fix:** the program closed right after starting when Windows blocked its port (WinError 10013). It now picks another free port and remembers it.
- **Fix:** "Start with Windows" didn't work when the program is in a folder with non-English characters.

---

- **수정:** Windows가 포트를 막으면 프로그램이 켜지자마자 꺼지던 문제 (다른 빈 포트로 자동 전환)
- **수정:** 한글이 들어간 폴더 경로에서 컴퓨터를 켤 때 자동 실행이 안 되던 문제

**Downloads:** `WarbandCalendar.exe` (PC program, no Python needed) · `WarbandCalendar-1.8.zip` (WoW add-on only) · `WarbandCalendar-Companion.zip` (everything)
