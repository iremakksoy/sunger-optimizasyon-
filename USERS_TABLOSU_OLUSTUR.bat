@echo off
chcp 65001 >nul
echo ========================================
echo   USERS TABLOSU OLUŞTURMA
echo ========================================
echo.

echo Users tablosunu oluşturmak için pgAdmin kullanın!
echo.
echo ADIMLAR:
echo 1. pgAdmin'i açın
echo 2. sponge_optimization veritabanına bağlanın
echo 3. Query Tool açın
echo 4. database_migration_add_users.sql dosyasını açın
echo 5. İçeriğini kopyalayıp Query Tool'a yapıştırın
echo 6. F5 ile çalıştırın
echo.
echo VEYA komut satırı ile:
echo psql -U postgres -d sponge_optimization -f database_migration_add_users.sql
echo.
pause

