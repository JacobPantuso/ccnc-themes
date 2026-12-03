@echo off
rem Builds a ccNC theme on Windows: mktheme.bat packs\my-theme, or drag the theme's folder onto this file.
setlocal
set PYTHONUTF8=1
if "%~1"=="" (
    echo Usage: tools\mktheme.bat packs\my-theme
    echo Or drag your theme's folder onto this file.
    goto end
)
where py >nul 2>nul
if not errorlevel 1 (
    py -3 "%~dp0mktheme.py" "%~1"
    goto end
)
where python >nul 2>nul
if not errorlevel 1 (
    python "%~dp0mktheme.py" "%~1"
    goto end
)
echo Python 3 is needed. Get it from https://www.python.org/downloads/ and tick "Add python.exe to PATH".
:end
set RC=%errorlevel%
echo.
if not defined CI pause
exit /b %RC%
