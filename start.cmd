@echo off
setlocal
cd /d "%~dp0"
if not exist ".local\Scripts\python.exe" (
  echo Run the setup steps in README.md first.
  pause
  exit /b 1
)
".local\Scripts\python.exe" -m streamlit run app.py --server.address 127.0.0.1 --server.port 8518 --server.headless false
if errorlevel 1 pause
