"""
Backend başlatma scripti - Hata kontrolü ile
"""
import sys
import os

def check_dependencies():
    """Bağımlılıkları kontrol et"""
    missing = []
    
    try:
        import fastapi
    except ImportError:
        missing.append("fastapi")
    
    try:
        import uvicorn
    except ImportError:
        missing.append("uvicorn")
    
    try:
        import psycopg2
    except ImportError:
        missing.append("psycopg2-binary")
    
    try:
        import pandas
    except ImportError:
        missing.append("pandas")
    
    try:
        from dotenv import load_dotenv
    except ImportError:
        missing.append("python-dotenv")
    
    if missing:
        print(f"✗ Eksik paketler: {', '.join(missing)}")
        print("\nYüklemek için:")
        print("pip install -r requirements.txt")
        return False
    
    print("✓ Tüm bağımlılıklar yüklü")
    return True

def check_database():
    """Veritabanı bağlantısını kontrol et"""
    try:
        from database import Database
        result = Database.execute_one("SELECT 1")
        print("✓ Veritabanı bağlantısı başarılı")
        return True
    except Exception as e:
        print(f"✗ Veritabanı bağlantı hatası: {e}")
        print("\nÇözüm:")
        print("1. PostgreSQL servisinin çalıştığından emin olun")
        print("2. config.py dosyasındaki bağlantı bilgilerini kontrol edin")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("BACKEND BAŞLATMA HAZIRLIKLARI")
    print("=" * 60)
    print()
    
    # Bağımlılıkları kontrol et
    print("[1/2] Bağımlılıklar kontrol ediliyor...")
    if not check_dependencies():
        sys.exit(1)
    
    print()
    
    # Veritabanını kontrol et
    print("[2/2] Veritabanı bağlantısı kontrol ediliyor...")
    if not check_database():
        print("\n⚠ Uyarı: Veritabanı bağlantısı yok ama devam ediliyor...")
        print("   (Backend başlatılabilir ama API çalışmayabilir)")
    
    print()
    print("=" * 60)
    print("Backend başlatılıyor...")
    print("=" * 60)
    print()
    
    # Backend'i başlat
    import uvicorn
    from config import APP_CONFIG
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=APP_CONFIG['debug']
    )

