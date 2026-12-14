@echo off
cd /d "%~dp0"
start "" http://127.0.0.1:8000
where py >nul 2>nul
if %errorlevel%==0 (py server.py) else (python server.py)
pause
