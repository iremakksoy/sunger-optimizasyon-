"""
STOCK tablosunu kontrol et
"""
import psycopg2
import sys

DB_CONFIG = {
    'host': 'localhost',
    'database': 'sponge_optimization',
    'user': 'postgres',
    'password': 'irem123',
    'port': 5432
}

def check_stock_table():
    try:
        print("=" * 60)
        print("STOCK TABLOSU KONTROLÜ")
        print("=" * 60)
        
        # Bağlan
        print("\n📡 Veritabanına bağlanılıyor...")
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Tüm tabloları listele
        print("\n📋 Mevcut tablolar:")
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)
        tables = cursor.fetchall()
        for table in tables:
            print(f"  - {table[0]}")
        
        # STOCK tablosunu kontrol et
        print("\n🔍 STOCK tablosu kontrol ediliyor...")
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = 'stock'
            )
        """)
        stock_exists = cursor.fetchone()[0]
        
        if stock_exists:
            print("  ✅ STOCK tablosu MEVCUT!")
            
            # STOCK tablosundaki kayıt sayısı
            cursor.execute("SELECT COUNT(*) FROM stock")
            count = cursor.fetchone()[0]
            print(f"  📦 Kayıt sayısı: {count}")
            
            # STOCK tablosu kolonlarını göster
            cursor.execute("""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name = 'stock'
                ORDER BY ordinal_position
            """)
            columns = cursor.fetchall()
            print(f"\n  📊 STOCK tablosu kolonları ({len(columns)} adet):")
            for col in columns:
                print(f"     - {col[0]} ({col[1]})")
        else:
            print("  ❌ STOCK tablosu YOK!")
            print("  💡 Migration çalıştırılmalı!")
        
        # cutting_plans.source_stock_id kontrolü
        print("\n🔍 cutting_plans.source_stock_id kolonu kontrol ediliyor...")
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'cutting_plans' 
            AND column_name = 'source_stock_id'
        """)
        source_stock_id_exists = cursor.fetchone()
        
        if source_stock_id_exists:
            print("  ✅ source_stock_id kolonu MEVCUT!")
        else:
            print("  ❌ source_stock_id kolonu YOK!")
        
        cursor.close()
        conn.close()
        
        print("\n" + "=" * 60)
        if stock_exists and source_stock_id_exists:
            print("✅ MİGRASYON TAMAMLANMIŞ GİBİ GÖRÜNÜYOR")
        else:
            print("⚠️  MİGRASYON EKSİK VEYA HATALI")
            print("\nÇözüm:")
            print("  python run_migration_stock.py")
        print("=" * 60)
        
    except psycopg2.OperationalError as e:
        print(f"\n❌ Bağlantı hatası: {e}")
        print("\n💡 Kontrol edin:")
        print("  - PostgreSQL servisi çalışıyor mu?")
        print("  - Şifre doğru mu? (irem123)")
        print("  - Veritabanı adı doğru mu? (sponge_optimization)")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Hata: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    check_stock_table()

