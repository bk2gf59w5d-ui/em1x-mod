@echo off
setlocal
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo Python 3 was not found.
  echo Install Python 3 from https://www.python.org/ and run this file again.
  pause
  exit /b 1
)

python scripts\make_stage13.py --download out\E1349999.BIN
if errorlevel 1 (
  echo.
  echo Stage13 generation failed.
  pause
  exit /b 1
)

echo.
echo Output: %CD%\out\E1349999.BIN
echo Verify the SHA-256 before using the file.
pause
