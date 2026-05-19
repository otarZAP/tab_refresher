@echo off
REM Rebuild the standalone TabRefresher.exe. Run this any time main.py, refresher.py,
REM or config_manager.py changes. Output lands in dist\TabRefresher.exe.
cd /d "%~dp0"
pyinstaller TabRefresher.spec --noconfirm
echo.
echo Done. The new .exe is at dist\TabRefresher.exe
pause
