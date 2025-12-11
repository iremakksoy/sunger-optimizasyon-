"""
Backend bağlantı testi
"""
import sys
import os

# Backend klasörünü path'e ekle
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

try:
    print("=" * 60)
    print("BACKEND BAĞLANTI TESTİ")
    print("=" * 60)
    print()
    
    # 1. Veritabanı bağlantısı
    print("[1/3] Veritabanı bağlantısı test ediliyor...")
    try:
        from backend.database import Database
        result = Database.execute_one("SELECT 1")
        print("✓ Veritabanı bağlantısı başarılı!")
    except Exception as e:
        print(f"✗ Veritabanı bağlantı hatası: {e}")
        print("\nÇözüm:")
        print("1. PostgreSQL servisinin çalıştığından emin olun")
        print("2. backend/config.py dosyasındaki bağlantı bilgilerini kontrol edin")
        sys.exit(1)
    
    # 2. Config kontrolü
    print("\n[2/3] Yapılandırma kontrol ediliyor...")
    try:
        from backend.config import DB_CONFIG, APP_CONFIG
        print(f"✓ DB Host: {DB_CONFIG['host']}")
        print(f"✓ DB Name: {DB_CONFIG['database']}")
        print(f"✓ DB User: {DB_CONFIG['user']}")
        print(f"✓ Debug Mode: {APP_CONFIG['debug']}")
    except Exception as e:
        print(f"✗ Yapılandırma hatası: {e}")
        sys.exit(1)
    
    # 3. FastAPI import
    print("\n[3/3] FastAPI modülleri kontrol ediliyor...")
    try:
        import fastapi
        print(f"✓ FastAPI versiyonu: {fastapi.__version__}")
    except ImportError:
        print("✗ FastAPI yüklü değil!")
        print("\nÇözüm:")
        print("cd backend")
        print("pip install -r requirements.txt")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("✓ TÜM TESTLER BAŞARILI!")
    print("=" * 60)
    print("\nBackend başlatılmaya hazır!")
    print("\nÇalıştırmak için:")
    print("  cd backend")
    print("  python main.py")
    
except Exception as e:
    print(f"\n✗ Beklenmeyen hata: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

