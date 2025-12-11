@echo off
echo ========================================
echo BACKEND BASLATILIYOR...
echo ========================================
cd backend
echo.
echo Python paketleri kontrol ediliyor...
python -m pip install -r requirements.txt --quiet
echo.
echo Backend baslatiliyor...
echo.
python main.py
pause

