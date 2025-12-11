@echo off
chcp 65001 >nul
echo ========================================
echo   PAKET KONTROLÜ
echo ========================================
echo.

cd backend

echo [Kontrol] Python paketleri kontrol ediliyor...
echo.

python -c "import fastapi; print('✅ fastapi yüklü')" 2>nul || echo "❌ fastapi yüklü değil"
python -c "import uvicorn; print('✅ uvicorn yüklü')" 2>nul || echo "❌ uvicorn yüklü değil"
python -c "import psycopg2; print('✅ psycopg2-binary yüklü')" 2>nul || echo "❌ psycopg2-binary yüklü değil"
python -c "import pandas; print('✅ pandas yüklü')" 2>nul || echo "❌ pandas yüklü değil"
python -c "import openpyxl; print('✅ openpyxl yüklü')" 2>nul || echo "❌ openpyxl yüklü değil"
python -c "import google.auth; print('✅ google-auth yüklü')" 2>nul || echo "❌ google-auth yüklü değil"
python -c "import jwt; print('✅ PyJWT yüklü')" 2>nul || echo "❌ PyJWT yüklü değil"

echo.
echo ========================================
echo   KONTROL TAMAMLANDI
echo ========================================
echo.
pause

