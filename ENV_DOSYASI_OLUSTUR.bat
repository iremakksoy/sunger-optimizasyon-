@echo off
chcp 65001 >nul
echo ========================================
echo   FRONTEND .env DOSYASI OLUŞTURULUYOR
echo ========================================
echo.

cd frontend

if exist ".env" (
    echo ⚠️  .env dosyası zaten var!
    echo.
    echo Mevcut içerik:
    type .env
    echo.
    echo Üzerine yazmak istiyor musunuz? (E/H)
    set /p CEVAP=
    if /i not "%CEVAP%"=="E" (
        echo İptal edildi.
        pause
        exit /b
    )
)

echo.
echo Google Client ID'nizi girin:
echo (Örnek: xxxxxx-xxxxxx.apps.googleusercontent.com)
set /p CLIENT_ID=

echo.
echo .env dosyası oluşturuluyor...

(
echo VITE_API_URL=http://localhost:8000/api
echo VITE_GOOGLE_CLIENT_ID=%CLIENT_ID%
) > .env

echo.
echo ✅ .env dosyası oluşturuldu!
echo.
echo İçerik:
type .env
echo.
echo ⚠️  ŞİMDİ FRONTEND'İ YENİDEN BAŞLATIN!
echo.
pause

