@echo off
REM Double-click to start the whole project. Docker Desktop must be running.
cd /d "%~dp0"
docker compose up -d --build
if errorlevel 1 (
  echo.
  echo Could not start. Is Docker Desktop running?
  pause
  exit /b 1
)
echo.
echo Started. On the very first start the language models are downloaded,
echo this can take several minutes. The page shows "Connected" when the assistant is ready.
start http://localhost:5500
pause
