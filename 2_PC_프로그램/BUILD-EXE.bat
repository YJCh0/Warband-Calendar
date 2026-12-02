@echo off
chcp 65001 >nul
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
where python >nul 2>nul && (set PY=python) || (set PY=py -3)
%PY% --version >nul 2>nul || (echo Python 3 이 필요해요. https://www.python.org/downloads/ & pause & exit /b 1)
echo Python 없이 쓸 수 있는 WarbandCalendar.exe 를 만들어요. 몇 분 걸려요...
%PY% -m pip install --upgrade pip
%PY% -m pip install pyinstaller requests lupa qrcode reportlab
%PY% build_exe.py || (echo. & echo 빌드에 실패했어요. 위 오류를 캡처해 주세요. & pause & exit /b 1)
echo.
echo 완료! dist 폴더의 WarbandCalendar.exe 하나만 다른 사람에게 전해 주면 돼요. (Python 설치 불필요)
pause
