@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
    py insta_indirici.py
) else (
    python insta_indirici.py
)
if errorlevel 1 (
    echo.
    echo Uygulama baslatilamadi. Python kurulu mu? https://www.python.org/downloads/
    pause
)
