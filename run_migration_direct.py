"""
STOCK Tablosu Migration Script'i - Direkt Çalıştırma
"""
import psycopg2
import sys
import os

DB_CONFIG = {
    'host': 'localhost',
    'database': 'sponge_optimization',
    'user': 'postgres',
    'password': 'irem123',
    'port': 5432
}

def run_migration():
    try:
        print("=" * 60)
        print("STOCK TABLOSU MİGRASYONU")
        print("=" * 60)
        
        # Migration dosyasını oku
        migration_file = 'database_migration_add_stock_safe.sql'
        if not os.path.exists(migration_file):
            print(f"\n❌ Migration dosyası bulunamadı: {migration_file}")
            return False
        
        print(f"\n📄 Migration dosyası okunuyor: {migration_file}")
        with open(migration_file, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # Veritabanına bağlan
        print(f"\n🔌 Veritabanına bağlanılıyor...")
        conn = psycopg2.connect(**DB_CONFIG)
        conn.autocommit = False  # Transaction modunda
        
        cursor = conn.cursor()
        
        # SQL script'ini çalıştır
        print("\n⚙️  Migration çalıştırılıyor...")
        print("   (Her adım kontrol ediliyor...)\n")
        
        try:
            # Script'i çalıştır
            cursor.execute(sql_script)
            conn.commit()
            print("✅ Migration başarıyla tamamlandı!\n")
        except Exception as e:
            conn.rollback()
            print(f"\n❌ Migration hatası: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        # Kontrol et
        print("🔍 Kontrol ediliyor...")
        
        # STOCK tablosunu kontrol et
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = 'stock'
            )
        """)
        stock_exists = cursor.fetchone()[0]
        
        if stock_exists:
            cursor.execute("SELECT COUNT(*) FROM stock")
            count = cursor.fetchone()[0]
            print(f"  ✅ STOCK tablosu mevcut (Kayıt sayısı: {count})")
        else:
            print(f"  ❌ STOCK tablosu oluşturulamadı!")
            return False
        
        # source_stock_id kolonunu kontrol et
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'cutting_plans' 
            AND column_name = 'source_stock_id'
        """)
        if cursor.fetchone():
            print(f"  ✅ cutting_plans.source_stock_id kolonu mevcut")
        else:
            print(f"  ❌ source_stock_id kolonu eklenemedi!")
            return False
        
        cursor.close()
        conn.close()
        
        print("\n" + "=" * 60)
        print("✅ MİGRASYON BAŞARILI!")
        print("=" * 60)
        print("\nArtık pgAdmin'de STOCK tablosunu görebilirsiniz!")
        print("   Veritabanı: sponge_optimization")
        print("   Schema: public")
        print("   Tablo: stock\n")
        
        return True
        
    except psycopg2.OperationalError as e:
        print(f"\n❌ Bağlantı hatası: {e}")
        print("\n💡 Kontrol edin:")
        print("  - PostgreSQL servisi çalışıyor mu?")
        print("  - Şifre doğru mu? (irem123)")
        return False
    except Exception as e:
        print(f"\n❌ Beklenmeyen hata: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    try:
        import psycopg2
    except ImportError:
        print("\n❌ psycopg2 kütüphanesi bulunamadı!")
        print("Lütfen şu komutu çalıştırın: pip install psycopg2-binary")
        sys.exit(1)
    
    success = run_migration()
    sys.exit(0 if success else 1)

