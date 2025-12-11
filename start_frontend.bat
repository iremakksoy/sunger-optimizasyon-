@echo off
echo ========================================
echo FRONTEND BASLATILIYOR...
echo ========================================
cd frontend
echo.
echo Node modulleri kontrol ediliyor...
if not exist node_modules (
    echo npm install calistiriliyor...
    call npm install
)
echo.
echo Frontend baslatiliyor...
echo.
call npm run dev
pause

