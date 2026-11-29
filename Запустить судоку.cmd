@echo off
cd /d "%~dp0"
where py.exe >nul 2>nul
if not errorlevel 1 (
    py -3 -c "import tkinter" >nul 2>nul
    if not errorlevel 1 (
        py -3 main.py
        goto result
    )
)
for /f "delims=" %%D in ('dir /b /ad /o-n "%LocalAppData%\Programs\Python\Python3*" 2^>nul') do (
    if exist "%LocalAppData%\Programs\Python\%%D\python.exe" (
        "%LocalAppData%\Programs\Python\%%D\python.exe" -c "import tkinter" >nul 2>nul
        if not errorlevel 1 (
            "%LocalAppData%\Programs\Python\%%D\python.exe" main.py
            goto result
        )
    )
)
python -c "import tkinter" >nul 2>nul
if not errorlevel 1 (
    python main.py
    goto result
)
echo Python 3 with Tkinter is required.
pause
exit /b 1

:result
if errorlevel 1 (
    pause
    exit /b 1
)
