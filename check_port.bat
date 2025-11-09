@echo off
echo Checking if Erebos is running on port 8080...
echo.

netstat -an | findstr ":8080" >nul
if %errorlevel% == 0 (
    echo ✅ Port 8080 is in use - Erebos is likely running!
    netstat -an | findstr ":8080"
) else (
    echo ❌ Port 8080 is NOT in use - Erebos is NOT running
    echo.
    echo Start the server with: python erebos.py
)

echo.
pause

