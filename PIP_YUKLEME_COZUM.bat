@echo off
chcp 65001 >nul
echo ========================================
echo   PIP YÜKLEME SORUNU ÇÖZÜMÜ
echo ========================================
echo.
echo Python 3.13 ile psycopg2-binary uyumluluk sorunu
echo.
echo [1/3] pip güncelleniyor...
python -m pip install --upgrade pip
echo.

echo [2/3] psycopg2-binary tek başına yükleniyor...
pip install psycopg2-binary --upgrade
echo.

echo [3/3] Diğer paketler yükleniyor...
cd backend
pip install fastapi==0.104.1
pip install "uvicorn[standard]==0.24.0"
pip install pandas>=2.3.0
pip install openpyxl==3.1.2
pip install python-multipart==0.0.6
pip install pydantic==2.5.0
pip install python-dotenv==1.0.0
pip install sqlalchemy==2.0.23
pip install numpy>=1.26.0
pip install google-auth==2.23.4
pip install google-auth-oauthlib==1.1.0
pip install google-auth-httplib2==0.1.1
pip install PyJWT==2.8.0
pip install "python-jose[cryptography]==3.3.0"
pip install "passlib[bcrypt]==1.7.4"
cd ..

echo.
echo ========================================
echo   TAMAMLANDI!
echo ========================================
echo.
pause

