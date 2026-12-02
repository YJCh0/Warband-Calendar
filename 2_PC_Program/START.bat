@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
where python >nul 2>nul && (set PY=python) || (set PY=py -3)
where pythonw >nul 2>nul && (set PYW=pythonw) || (set PYW=py -3w)
%PY% --version >nul 2>nul || (echo Python 3 is required: https://www.python.org/downloads/  ^(tick "Add python.exe to PATH" on the first installer screen^) & echo Python 3 이 필요해요. 설치 첫 화면의 "Add python.exe to PATH" 를 체크하세요. & pause & exit /b 1)
%PY% -c "import requests, lupa, qrcode, reportlab, tkinter" >nul 2>nul || (echo Installing the required components once... / 처음 한 번만 구성요소를 설치해요... & %PY% -m pip install -r requirements.txt)
start "" %PYW% companion.py
