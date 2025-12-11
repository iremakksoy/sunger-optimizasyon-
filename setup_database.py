"""
Veritabanı Kurulum Scripti
PostgreSQL veritabanını oluşturur ve şemayı yükler
"""

import psycopg2
from psycopg2 import sql
import sys
import os

# Veritabanı bağlantı bilgileri - Varsayılan değerler
DB_CONFIG = {
    'host': 'localhost',
    'database': 'postgres',  # Önce postgres DB'sine bağlanıyoruz
    'user': 'postgres',
    'password': 'postgres',  # Kullanıcının girmesi gerekecek
    'port': 5432
}

DB_NAME = 'sponge_optimization'


def test_connection(config):
    """PostgreSQL bağlantısını test et"""
    try:
        print(f"\nPostgreSQL bağlantısı test ediliyor...")
        print(f"  Host: {config['host']}")
        print(f"  Port: {config['port']}")
        print(f"  Database: {config['database']}")
        print(f"  User: {config['user']}")
        
        conn = psycopg2.connect(**config)
        conn.close()
        print("✓ PostgreSQL bağlantısı başarılı!\n")
        return True
    except psycopg2.OperationalError as e:
        print(f"\n✗ PostgreSQL bağlantı hatası!")
        error_msg = str(e)
        print(f"  Hata detayı: {error_msg}\n")
        
        if "password authentication failed" in error_msg:
            print("  → Şifre yanlış! Lütfen doğru şifreyi girin.")
        elif "could not connect to server" in error_msg:
            print("  → PostgreSQL servisine bağlanılamıyor!")
            print("  → PostgreSQL servisinin çalıştığından emin olun.")
        elif "database" in error_msg and "does not exist" in error_msg:
            print("  → Veritabanı bulunamadı (normal, oluşturacağız).")
        else:
            print("  → Lütfen bağlantı bilgilerini kontrol edin.")
        return False
    except Exception as e:
        print(f"\n✗ Beklenmeyen hata: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False


def create_database(config, db_name):
    """Veritabanını oluştur"""
    try:
        print(f"\n'{db_name}' veritabanı oluşturuluyor...")
        conn = psycopg2.connect(**config)
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Veritabanının var olup olmadığını kontrol et
        cursor.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (db_name,)
        )
        
        if cursor.fetchone():
            print(f"⚠ '{db_name}' veritabanı zaten mevcut.")
            response = input("  Silmek ve yeniden oluşturmak ister misiniz? (e/h): ").strip().lower()
            if response == 'e':
                # Mevcut bağlantıları sonlandır
                print("  Mevcut bağlantılar sonlandırılıyor...")
                cursor.execute(f"""
                    SELECT pg_terminate_backend(pg_stat_activity.pid)
                    FROM pg_stat_activity
                    WHERE pg_stat_activity.datname = '{db_name}'
                      AND pid <> pg_backend_pid();
                """)
                cursor.execute(f"DROP DATABASE IF EXISTS {db_name}")
                print(f"  ✓ Mevcut veritabanı silindi.")
            else:
                print("  Mevcut veritabanı korunuyor.")
                cursor.close()
                conn.close()
                return True
        
        # Veritabanını oluştur
        cursor.execute(sql.SQL("CREATE DATABASE {}").format(
            sql.Identifier(db_name)
        ))
        print(f"✓ '{db_name}' veritabanı oluşturuldu!")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ Veritabanı oluşturma hatası: {type(e).__name__}: {e}")
        return False


def load_schema(config, db_name):
    """Şema dosyasını yükle"""
    schema_file = 'database_schema.sql'
    
    if not os.path.exists(schema_file):
        print(f"\n✗ Şema dosyası bulunamadı: {schema_file}")
        return False
    
    try:
        print(f"\nŞema dosyası yükleniyor: {schema_file}")
        
        # Yeni veritabanına bağlan
        db_config = config.copy()
        db_config['database'] = db_name
        
        conn = psycopg2.connect(**db_config)
        cursor = conn.cursor()
        
        # SQL dosyasını oku ve çalıştır
        print("  SQL dosyası okunuyor...")
        with open(schema_file, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # SQL komutlarını çalıştır
        print("  SQL komutları çalıştırılıyor...")
        cursor.execute(sql_script)
        conn.commit()
        
        print("✓ Şema başarıyla yüklendi!")
        
        # Tabloları kontrol et
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)
        
        tables = cursor.fetchall()
        print(f"\n✓ Oluşturulan tablolar ({len(tables)} adet):")
        for i, table in enumerate(tables, 1):
            print(f"  {i:2}. {table[0]}")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"\n✗ Şema yükleme hatası: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False


def get_connection_info():
    """Kullanıcıdan bağlantı bilgilerini al"""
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
            print("  ⚠ Geçersiz port, varsayılan kullanılıyor.")
    
    # User
    user = input(f"Kullanıcı adı [{config['user']}]: ").strip()
    if user:
        config['user'] = user
    
    # Password
    password = input(f"Şifre (görünmez): ").strip()
    if password:
        config['password'] = password
    else:
        print("  ⚠ Şifre girilmedi, varsayılan şifre kullanılıyor.")
    
    return config


def main():
    """Ana fonksiyon"""
    print("=" * 60)
    print("SÜNGER KESİM OPTİMİZASYONU - VERİTABANI KURULUMU")
    print("=" * 60)
    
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
            print("\n✗ Maksimum deneme sayısına ulaşıldı.")
            print("Lütfen PostgreSQL bağlantı bilgilerinizi kontrol edin ve tekrar deneyin.")
            sys.exit(1)
    
    # Veritabanını oluştur
    if not create_database(config, DB_NAME):
        print("\n✗ Veritabanı oluşturulamadı. Çıkılıyor...")
        sys.exit(1)
    
    # Şemayı yükle
    if not load_schema(config, DB_NAME):
        print("\n✗ Şema yüklenemedi. Çıkılıyor...")
        sys.exit(1)
    
    # excel_loader.py dosyasını güncelle
    update_excel_loader_config(config)
    
    print("\n" + "=" * 60)
    print("✓ VERİTABANI KURULUMU TAMAMLANDI!")
    print("=" * 60)
    print("\nSonraki adımlar:")
    print("1. Excel dosyalarınızı hazırlayın:")
    print("   - Product Excel (ürün kataloğu)")
    print("   - Test Sipariş Dökümü Excel")
    print("2. python excel_loader.py komutu ile Excel dosyalarını yükleyin")
    print(f"\nVeritabanı adı: {DB_NAME}")
    print(f"Bağlantı: {config['user']}@{config['host']}:{config['port']}")
    print()


def update_excel_loader_config(db_config):
    """excel_loader.py dosyasındaki DB_CONFIG'i güncelle"""
    excel_loader_file = 'excel_loader.py'
    
    if not os.path.exists(excel_loader_file):
        return
    
    try:
        with open(excel_loader_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # DB_CONFIG bölümünü güncelle
        new_config = f"""DB_CONFIG = {{
    'host': '{db_config['host']}',
    'database': '{DB_NAME}',
    'user': '{db_config['user']}',
    'password': '{db_config['password']}',
    'port': {db_config['port']}
}}"""
        
        # Eski DB_CONFIG'i bul ve değiştir
        import re
        pattern = r"DB_CONFIG\s*=\s*\{[^}]+\}"
        if re.search(pattern, content):
            content = re.sub(pattern, new_config, content)
            
            with open(excel_loader_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"\n✓ {excel_loader_file} dosyasındaki bağlantı bilgileri güncellendi!")
        else:
            print(f"\n⚠ {excel_loader_file} dosyasında DB_CONFIG bulunamadı.")
            print("   Lütfen manuel olarak güncelleyin.")
            
    except Exception as e:
        print(f"\n⚠ excel_loader.py güncellenemedi: {e}")
        print("   Lütfen manuel olarak güncelleyin.")


if __name__ == "__main__":
    try:
        import psycopg2
    except ImportError:
        print("\n✗ psycopg2 kütüphanesi bulunamadı!")
        print("Lütfen şu komutu çalıştırın: pip install psycopg2-binary")
        sys.exit(1)
    
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nİşlem kullanıcı tarafından iptal edildi.")
        sys.exit(1)
