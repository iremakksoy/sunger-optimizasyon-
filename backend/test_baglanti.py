"""
Backend bağlantı testi - Detaylı
"""
import sys

print("=" * 60)
print("BACKEND BAĞLANTI TESTİ")
print("=" * 60)
print()

# 1. Python versiyonu
print("[1/6] Python versiyonu kontrol ediliyor...")
print(f"   Python: {sys.version}")
print("   ✓ Python OK")

# 2. Bağımlılıklar
print("\n[2/6] Bağımlılıklar kontrol ediliyor...")
missing = []

try:
    import fastapi
    print(f"   ✓ FastAPI {fastapi.__version__}")
except ImportError:
    print("   ✗ FastAPI yüklü değil!")
    missing.append("fastapi")

try:
    import uvicorn
    print(f"   ✓ Uvicorn {uvicorn.__version__}")
except ImportError:
    print("   ✗ Uvicorn yüklü değil!")
    missing.append("uvicorn")

try:
    import psycopg2
    print("   ✓ psycopg2 yüklü")
except ImportError:
    print("   ✗ psycopg2 yüklü değil!")
    missing.append("psycopg2-binary")

try:
    import pandas
    print(f"   ✓ Pandas {pandas.__version__}")
except ImportError:
    print("   ✗ Pandas yüklü değil!")
    missing.append("pandas")

if missing:
    print(f"\n   ✗ Eksik paketler: {', '.join(missing)}")
    print("\n   Çözüm:")
    print("   pip install -r requirements.txt")
    sys.exit(1)
else:
    print("   ✓ Tüm bağımlılıklar yüklü")

# 3. Config
print("\n[3/6] Yapılandırma kontrol ediliyor...")
try:
    from config import DB_CONFIG, APP_CONFIG
    print(f"   ✓ DB Host: {DB_CONFIG['host']}")
    print(f"   ✓ DB Name: {DB_CONFIG['database']}")
    print(f"   ✓ DB User: {DB_CONFIG['user']}")
except Exception as e:
    print(f"   ✗ Config hatası: {e}")
    sys.exit(1)

# 4. Veritabanı bağlantısı
print("\n[4/6] Veritabanı bağlantısı test ediliyor...")
try:
    from database import Database
    result = Database.execute_one("SELECT 1")
    print("   ✓ Veritabanı bağlantısı başarılı!")
except Exception as e:
    print(f"   ✗ Veritabanı hatası: {e}")
    print("\n   Çözüm:")
    print("   1. PostgreSQL servisinin çalıştığından emin olun")
    print("   2. config.py dosyasındaki bağlantı bilgilerini kontrol edin")
    sys.exit(1)

# 5. Router'lar
print("\n[5/6] Router'lar kontrol ediliyor...")
try:
    from routers import orders, products, optimization
    print("   ✓ Router'lar yüklendi")
except Exception as e:
    print(f"   ✗ Router hatası: {e}")
    sys.exit(1)

# 6. FastAPI app
print("\n[6/6] FastAPI uygulaması kontrol ediliyor...")
try:
    from main import app
    print("   ✓ FastAPI uygulaması hazır")
except Exception as e:
    print(f"   ✗ FastAPI hatası: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("✓ TÜM TESTLER BAŞARILI! Backend başlatılabilir.")
print("=" * 60)
print("\nBackend'i başlatmak için:")
print("  python main.py")
print("\nVEYA")
print("  python baslat.py")
print("\nBackend başladıktan sonra:")
print("  http://localhost:8000/docs")
print("=" * 60)

