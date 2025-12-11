"""
STOCK Tablosu Migration Script'i
Mevcut veritabanına STOCK tablosunu ekler
"""

import psycopg2
from psycopg2 import sql
import sys
import os

# Veritabanı bağlantı bilgileri - backend/config.py'den veya .env'den alınabilir
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME', 'sponge_optimization'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'irem123'),
    'port': int(os.getenv('DB_PORT', 5432))
}

MIGRATION_FILE = 'database_migration_add_stock_safe.sql'


def test_connection(config):
    """PostgreSQL bağlantısını test et"""
    try:
        print(f"\n📡 PostgreSQL bağlantısı test ediliyor...")
        print(f"   Host: {config['host']}")
        print(f"   Port: {config['port']}")
        print(f"   Database: {config['database']}")
        print(f"   User: {config['user']}")
        
        conn = psycopg2.connect(**config)
        conn.close()
        print("✅ PostgreSQL bağlantısı başarılı!\n")
        return True
    except psycopg2.OperationalError as e:
        print(f"\n❌ PostgreSQL bağlantı hatası!")
        error_msg = str(e)
        print(f"   Hata: {error_msg}\n")
        
        if "password authentication failed" in error_msg:
            print("   💡 Şifre yanlış! Lütfen doğru şifreyi girin.")
        elif "could not connect to server" in error_msg:
            print("   💡 PostgreSQL servisine bağlanılamıyor!")
            print("   💡 PostgreSQL servisinin çalıştığından emin olun.")
        elif "database" in error_msg and "does not exist" in error_msg:
            print("   💡 Veritabanı bulunamadı!")
            print("   💡 Önce 'python setup_database.py' ile veritabanını oluşturun.")
        return False
    except Exception as e:
        print(f"\n❌ Beklenmeyen hata: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False


def check_table_exists(config, table_name):
    """Tablonun var olup olmadığını kontrol et"""
    try:
        conn = psycopg2.connect(**config)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = %s
            )
        """, (table_name,))
        
        exists = cursor.fetchone()[0]
        
        cursor.close()
        conn.close()
        
        return exists
    except Exception as e:
        print(f"⚠️  Tablo kontrolü hatası: {e}")
        return False


def run_migration(config):
    """Migration script'ini çalıştır"""
    if not os.path.exists(MIGRATION_FILE):
        print(f"\n❌ Migration dosyası bulunamadı: {MIGRATION_FILE}")
        return False
    
    try:
        print(f"\n📄 Migration dosyası okunuyor: {MIGRATION_FILE}")
        
        # SQL dosyasını oku
        with open(MIGRATION_FILE, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # Veritabanına bağlan
        print(f"\n🔌 Veritabanına bağlanılıyor...")
        conn = psycopg2.connect(**config)
        cursor = conn.cursor()
        
        # STOCK tablosunun zaten var olup olmadığını kontrol et
        if check_table_exists(config, 'stock'):
            print("\n⚠️  STOCK tablosu zaten mevcut!")
            response = input("   Yine de migration'ı çalıştırmak ister misiniz? (e/h): ").strip().lower()
            if response != 'e':
                print("   Migration iptal edildi.")
                cursor.close()
                conn.close()
                return True
        
        print("\n⚙️  Migration script'i çalıştırılıyor...")
        print("   (Bu işlem birkaç saniye sürebilir...)\n")
        
        # SQL komutlarını çalıştır (her komutu ayrı ayrı çalıştır)
        # Çünkü bazı komutlar hata verebilir (IF NOT EXISTS kullanıyoruz)
        sql_statements = sql_script.split(';')
        
        executed = 0
        for i, statement in enumerate(sql_statements, 1):
            statement = statement.strip()
            if not statement or statement.startswith('--'):
                continue
            
            try:
                cursor.execute(statement)
                executed += 1
            except psycopg2.errors.DuplicateTable:
                print(f"   ⏭️  Adım {i}: Tablo zaten var (atlanıyor)")
            except psycopg2.errors.DuplicateObject:
                print(f"   ⏭️  Adım {i}: Nesne zaten var (atlanıyor)")
            except Exception as e:
                # Bazı hatalar normal olabilir (IF NOT EXISTS kullanıyoruz)
                error_msg = str(e).lower()
                if 'already exists' in error_msg or 'duplicate' in error_msg:
                    print(f"   ⏭️  Adım {i}: Zaten mevcut (atlanıyor)")
                else:
                    print(f"   ⚠️  Adım {i}: {type(e).__name__}: {str(e)[:100]}")
                    # Kritik olmayan hatalar için devam et
        
        # Değişiklikleri kaydet
        conn.commit()
        
        print(f"\n✅ Migration tamamlandı! ({executed} komut çalıştırıldı)")
        
        # STOCK tablosunu kontrol et
        if check_table_exists(config, 'stock'):
            cursor.execute("SELECT COUNT(*) FROM stock")
            stock_count = cursor.fetchone()[0]
            print(f"\n📊 STOCK tablosu kontrolü:")
            print(f"   ✅ STOCK tablosu mevcut")
            print(f"   📦 Kayıt sayısı: {stock_count}")
        
        # cutting_plans tablosunda source_stock_id kolonunu kontrol et
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'cutting_plans' 
            AND column_name = 'source_stock_id'
        """)
        if cursor.fetchone():
            print(f"   ✅ cutting_plans.source_stock_id kolonu mevcut")
        
        cursor.close()
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"\n❌ Migration hatası: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        return False


def get_connection_info():
    """Kullanıcıdan bağlantı bilgilerini al (opsiyonel)"""
    print("\n" + "="*60)
    print("PostgreSQL Bağlantı Bilgileri")
    print("="*60)
    print("\nVarsayılan değerleri kullanmak için Enter'a basın.\n")
    
    config = DB_CONFIG.copy()
    
    # Host
    host = input(f"Host [{config['host']}]: ").strip()
    if host:
        config['host'] = host
    
    # Port
    port = input(f"Port [{config['port']}]: ").strip()
    if port:
        try:
            config['port'] = int(port)
        except ValueError:
            print("  ⚠️  Geçersiz port, varsayılan kullanılıyor.")
    
    # User
    user = input(f"Kullanıcı adı [{config['user']}]: ").strip()
    if user:
        config['user'] = user
    
    # Password
    import getpass
    password = getpass.getpass(f"Şifre (görünmez) [{len(config['password'])*'*'}]: ")
    if password:
        config['password'] = password
    
    # Database
    database = input(f"Veritabanı adı [{config['database']}]: ").strip()
    if database:
        config['database'] = database
    
    return config


def main():
    """Ana fonksiyon"""
    print("=" * 60)
    print("STOCK TABLOSU MİGRASYON SCRIPT'İ")
    print("=" * 60)
    print("\nBu script, mevcut veritabanına STOCK tablosunu ekler.")
    print("Kesimden kalan parçaları takip etmek için gereklidir.\n")
    
    # Bağlantı bilgilerini al
    config = get_connection_info()
    
    # Bağlantıyı test et
    max_attempts = 3
    for attempt in range(max_attempts):
        if test_connection(config):
            break
        
        if attempt < max_attempts - 1:
            print(f"\nTekrar denemek ister misiniz? ({attempt + 1}/{max_attempts})")
            retry = input("  Bilgileri tekrar girmek için 'e', çıkmak için 'h': ").strip().lower()
            if retry == 'e':
                config = get_connection_info()
            else:
                print("\nÇıkılıyor...")
                sys.exit(1)
        else:
            print("\n❌ Maksimum deneme sayısına ulaşıldı.")
            print("Lütfen PostgreSQL bağlantı bilgilerinizi kontrol edin.")
            sys.exit(1)
    
    # Migration'ı çalıştır
    if not run_migration(config):
        print("\n❌ Migration başarısız oldu. Çıkılıyor...")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("✅ MİGRASYON TAMAMLANDI!")
    print("=" * 60)
    print("\nSonraki adımlar:")
    print("1. Backend'i yeniden başlatın (eğer çalışıyorsa)")
    print("2. Stok yönetimi artık STOCK tablosunu kullanıyor")
    print("3. Optimizasyon kesimden kalan parçaları otomatik ekleyecek")
    print()


if __name__ == "__main__":
    try:
        import psycopg2
    except ImportError:
        print("\n❌ psycopg2 kütüphanesi bulunamadı!")
        print("Lütfen şu komutu çalıştırın: pip install psycopg2-binary")
        sys.exit(1)
    
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  İşlem kullanıcı tarafından iptal edildi.")
        sys.exit(1)

