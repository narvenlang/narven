@echo off
REM Check if any arguments were passed
if "%*"=="" (
    REM No flags, just run nvc.py
    python nvc.py
) else (
    REM Run nvc.py with flags
    python nvc.py %*
)