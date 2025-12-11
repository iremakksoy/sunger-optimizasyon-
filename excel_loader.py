"""
Excel'den PostgreSQL Veritabanına Veri Yükleme Scripti
Product Excel ve Test Sipariş Dökümü Excel dosyalarını yükler
"""

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from psycopg2 import sql
import sys
from datetime import datetime
import os

# Veritabanı bağlantı bilgileri
DB_CONFIG = {
    'host': 'localhost',
    'database': 'sponge_optimization',
    'user': 'postgres',
    'password': 'irem123',
    'port': 5432
}


def connect_db():
    """Veritabanına bağlan"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"Veritabanı bağlantı hatası: {e}")
        sys.exit(1)


def load_products_from_excel(excel_path):
    """
    Product Excel dosyasından ürün kataloğunu yükler
    BlokEn ve BlokBoy hariç tüm sütunları yükler
    """
    print(f"Product Excel dosyası okunuyor: {excel_path}")
    
    # Excel dosyasını oku
    df = pd.read_excel(excel_path)
    
    # Sütun adlarını temizle ve eşleştir
    column_mapping = {
        'LOGICALREF': 'logical_ref',
        'DRM': 'drm',
        'Stok Kodu': 'stock_code',
        'Stok Adı': 'stock_name',
        'GrupKodu': 'group_code',
        'En': 'width',
        'Boy': 'length',
        'Yüks.': 'height',
        'Birim': 'unit',
        'DNS': 'dns',
        'Kesim': 'cut_type',
        'Renk': 'color',
        'Mukav.': 'durability',
        'BlokÇıkanAdet': 'block_quantity',
        'Birim M': 'unit_m'
    }
    
    # Sütun adlarını kontrol et
    df.columns = df.columns.str.strip()
    available_columns = df.columns.tolist()
    
    # Eşleşen sütunları seç
    selected_data = {}
    for excel_col, db_col in column_mapping.items():
        if excel_col in available_columns:
            selected_data[db_col] = df[excel_col]
    
    # DataFrame'i oluştur
    products_df = pd.DataFrame(selected_data)
    
    # NaN değerleri temizle
    # Önce sıfır ile doldurulacakları doldur
    fill_zero_cols = ['width', 'length', 'height', 'block_quantity']
    for col in fill_zero_cols:
        if col in products_df.columns:
            products_df[col] = products_df[col].fillna(0)
    
    # None kalması gerekenler zaten None olacak (fillna yapmıyoruz)
    
    # Veri tiplerini düzelt
    numeric_columns = ['logical_ref', 'width', 'length', 'height', 'dns', 'block_quantity', 'unit_m']
    for col in numeric_columns:
        if col in products_df.columns:
            products_df[col] = pd.to_numeric(products_df[col], errors='coerce')
    
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        # Mevcut ürünleri kontrol et (upsert)
        print(f"Toplam {len(products_df)} ürün kaydı yükleniyor...")
        
        inserted = 0
        updated = 0
        
        for _, row in products_df.iterrows():
            # NULL kontrolü
            logical_ref = int(row['logical_ref']) if pd.notna(row['logical_ref']) else None
            stock_code = str(row['stock_code']).strip() if pd.notna(row['stock_code']) else None
            
            if not logical_ref or not stock_code:
                continue
            
            # Ürün var mı kontrol et
            cursor.execute(
                "SELECT id FROM products WHERE logical_ref = %s OR stock_code = %s",
                (logical_ref, stock_code)
            )
            existing = cursor.fetchone()
            
            if existing:
                # Güncelle
                cursor.execute("""
                    UPDATE products SET
                        drm = %s,
                        stock_code = %s,
                        stock_name = %s,
                        group_code = %s,
                        width = %s,
                        length = %s,
                        height = %s,
                        unit = %s,
                        dns = %s,
                        cut_type = %s,
                        color = %s,
                        durability = %s,
                        block_quantity = %s,
                        unit_m = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE logical_ref = %s
                """, (
                    str(row.get('drm', 'Aktif')),
                    stock_code,
                    str(row.get('stock_name', '')),
                    str(row.get('group_code', '')) if pd.notna(row.get('group_code')) else None,
                    float(row.get('width', 0)) if pd.notna(row.get('width')) else 0,
                    float(row.get('length', 0)) if pd.notna(row.get('length')) else 0,
                    float(row.get('height', 0)) if pd.notna(row.get('height')) else 0,
                    str(row.get('unit', 'Adet')),
                    int(row.get('dns')) if pd.notna(row.get('dns')) else None,
                    str(row.get('cut_type', '')) if pd.notna(row.get('cut_type')) else None,
                    str(row.get('color', '')) if pd.notna(row.get('color')) else None,
                    str(row.get('durability', '')) if pd.notna(row.get('durability')) else None,
                    int(row.get('block_quantity', 0)) if pd.notna(row.get('block_quantity')) else 0,
                    float(row.get('unit_m')) if pd.notna(row.get('unit_m')) else None,
                    logical_ref
                ))
                updated += 1
            else:
                # Ekle
                cursor.execute("""
                    INSERT INTO products (
                        logical_ref, drm, stock_code, stock_name, group_code,
                        width, length, height, unit, dns, cut_type, color,
                        durability, block_quantity, unit_m
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    logical_ref,
                    str(row.get('drm', 'Aktif')),
                    stock_code,
                    str(row.get('stock_name', '')),
                    str(row.get('group_code', '')) if pd.notna(row.get('group_code')) else None,
                    float(row.get('width', 0)) if pd.notna(row.get('width')) else 0,
                    float(row.get('length', 0)) if pd.notna(row.get('length')) else 0,
                    float(row.get('height', 0)) if pd.notna(row.get('height')) else 0,
                    str(row.get('unit', 'Adet')),
                    int(row.get('dns')) if pd.notna(row.get('dns')) else None,
                    str(row.get('cut_type', '')) if pd.notna(row.get('cut_type')) else None,
                    str(row.get('color', '')) if pd.notna(row.get('color')) else None,
                    str(row.get('durability', '')) if pd.notna(row.get('durability')) else None,
                    int(row.get('block_quantity', 0)) if pd.notna(row.get('block_quantity')) else 0,
                    float(row.get('unit_m')) if pd.notna(row.get('unit_m')) else None
                ))
                inserted += 1
        
        conn.commit()
        print(f"✓ Ürün kataloğu yüklendi: {inserted} yeni, {updated} güncellendi")
        
    except Exception as e:
        conn.rollback()
        print(f"✗ Hata: {e}")
        raise
    finally:
        cursor.close()
        conn.close()


def load_orders_from_excel(excel_path, tolerance_min=5.0, tolerance_max=10.0):
    """
    Test Sipariş Dökümü Excel dosyasından siparişleri yükler
    Ana Urun Kodu ile products.stock_code eşleştirmesi yapar
    Excel formatı: Header satırı 3. satırda (index 2)
    """
    print(f"Sipariş Excel dosyası okunuyor: {excel_path}")
    
    # Excel dosyasını header olmadan oku
    df_raw = pd.read_excel(excel_path, header=None)
    
    # Header satırını bul (3. satır - index 2)
    header_row = 2  # 0-indexed, yani 3. satır
    
    if header_row >= len(df_raw):
        raise ValueError("Excel dosyasında header satırı bulunamadı!")
    
    # Header'ı al ve sütun adlarını ayarla
    headers = df_raw.iloc[header_row].tolist()
    
    # Veri satırlarını al (header'dan sonra)
    df = df_raw.iloc[header_row + 1:].copy()
    df.columns = headers
    
    # Sütun adlarını temizle
    df.columns = df.columns.astype(str).str.strip()
    
    # Excel'deki sütun yapısına göre eşleştirme
    # Sütun 1: Fiş Tarihi, Sütun 2: Fiş No, Sütun 3: Müşteri Kodu, Sütun 4: Müşteri Adı
    # Sütun 7: Ana Urun Kodu, Sütun 8: Ana Urun Adı, Sütun 9: Miktar
    
    # Sütun indekslerini kullanarak veriyi çıkar
    orders_data = []
    
    for idx, row in df.iterrows():
        # Boş satırları atla
        if pd.isna(row.iloc[0]) or str(row.iloc[0]).strip() == '':
            continue
        
        # Tarih kontrolü (tarih olmayan satırları atla - grup başlıkları vb.)
        try:
            order_date = pd.to_datetime(row.iloc[0], errors='coerce')
            if pd.isna(order_date):
                continue
        except:
            continue
        
        # Veriyi çıkar
        try:
            order_date_val = pd.to_datetime(row.iloc[0], errors='coerce')
            order_no = str(row.iloc[1]).strip() if pd.notna(row.iloc[1]) else None
            customer_code = str(row.iloc[2]).strip() if pd.notna(row.iloc[2]) else None
            customer_name = str(row.iloc[3]).strip() if pd.notna(row.iloc[3]) else None
            product_stock_code = str(row.iloc[6]).strip() if pd.notna(row.iloc[6]) and len(row) > 6 else None
            product_name = str(row.iloc[7]).strip() if pd.notna(row.iloc[7]) and len(row) > 7 else None
            quantity = row.iloc[8] if pd.notna(row.iloc[8]) and len(row) > 8 else None
            
            # Geçerli veri kontrolü
            if not order_no or order_no == 'nan' or order_no == '0':
                continue
            if not product_stock_code or product_stock_code == 'nan':
                continue
            if not quantity or quantity == 0:
                continue
            
            # Miktarı sayısal yap
            try:
                quantity = int(float(quantity))
            except:
                continue
            
            if quantity <= 0:
                continue
            
            # Teslim tarihi yoksa sipariş tarihini kullan (varsayılan +15 gün)
            delivery_date_val = order_date_val + pd.Timedelta(days=15) if pd.notna(order_date_val) else None
            
            orders_data.append({
                'order_ref_code': f"REF_{order_no}",
                'order_date': order_date_val.date() if pd.notna(order_date_val) else None,
                'delivery_date': delivery_date_val.date() if pd.notna(delivery_date_val) else None,
                'order_no': order_no,
                'customer_code': customer_code,
                'customer_name': customer_name,
                'product_stock_code': product_stock_code,
                'product_name': product_name,
                'quantity': quantity
            })
        except Exception as e:
            # Hatalı satırları atla
            continue
    
    orders_df = pd.DataFrame(orders_data)
    
    # Boş kayıtları temizle
    orders_df = orders_df.dropna(subset=['order_no', 'product_stock_code', 'quantity'])
    orders_df = orders_df[orders_df['quantity'] > 0]
    
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        print(f"Toplam {len(orders_df)} sipariş kalemi yükleniyor...")
        
        inserted_orders = 0
        inserted_customers = 0
        inserted_items = 0
        skipped_items = 0
        
        # Siparişleri grupla (aynı sipariş no'lu kayıtlar birleştirilecek)
        grouped_orders = orders_df.groupby('order_no')
        
        for order_no, order_group in grouped_orders:
            # İlk satırdan sipariş bilgilerini al
            first_row = order_group.iloc[0]
            
            order_ref_code = str(first_row.get('order_ref_code', order_no)).strip()
            order_date = first_row.get('order_date')
            delivery_date = first_row.get('delivery_date')
            customer_code = str(first_row.get('customer_code', '')).strip()
            customer_name = str(first_row.get('customer_name', '')).strip()
            
            # Müşteriyi ekle veya güncelle
            cursor.execute("""
                INSERT INTO customers (customer_code, customer_name)
                VALUES (%s, %s)
                ON CONFLICT (customer_code)
                DO UPDATE SET customer_name = EXCLUDED.customer_name
                RETURNING id
            """, (customer_code, customer_name))
            
            customer_id = cursor.fetchone()[0]
            if customer_id:
                inserted_customers += 1
            
            # Siparişi ekle veya güncelle
            cursor.execute("""
                INSERT INTO orders (
                    order_ref_code, order_date, delivery_date, order_no,
                    customer_id, tolerance_min, tolerance_max
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (order_no) DO NOTHING
                RETURNING id
            """, (
                order_ref_code,
                order_date,
                delivery_date,
                order_no,
                customer_id,
                tolerance_min,
                tolerance_max
            ))
            
            result = cursor.fetchone()
            if result:
                order_id = result[0]
                inserted_orders += 1
            else:
                # Sipariş zaten varsa ID'sini al
                cursor.execute("SELECT id FROM orders WHERE order_no = %s", (order_no,))
                order_id = cursor.fetchone()[0]
            
            # Sipariş kalemlerini ekle
            for _, row in order_group.iterrows():
                product_stock_code = str(row.get('product_stock_code', '')).strip()
                product_name = str(row.get('product_name', '')).strip()
                quantity = int(row.get('quantity', 0))
                
                if not product_stock_code or quantity <= 0:
                    skipped_items += 1
                    continue
                
                # Ürünü bul
                cursor.execute("SELECT id FROM products WHERE stock_code = %s", (product_stock_code,))
                product_result = cursor.fetchone()
                
                if not product_result:
                    print(f"  ⚠ Uyarı: Ürün bulunamadı - Stock Code: {product_stock_code}, Sipariş: {order_no}")
                    skipped_items += 1
                    continue
                
                product_id = product_result[0]
                
                # Sipariş kalemini ekle
                cursor.execute("""
                    INSERT INTO order_items (
                        order_id, product_id, product_name, quantity, original_quantity
                    )
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (order_id, product_id)
                    DO UPDATE SET 
                        quantity = EXCLUDED.quantity,
                        product_name = EXCLUDED.product_name
                """, (order_id, product_id, product_name, quantity, quantity))
                
                inserted_items += 1
            
            # Her 100 kayıtta bir commit (performans için)
            if inserted_items % 100 == 0:
                conn.commit()
        
        conn.commit()
        print(f"✓ Siparişler yüklendi:")
        print(f"  - {inserted_customers} müşteri eklendi/güncellendi")
        print(f"  - {inserted_orders} yeni sipariş eklendi")
        print(f"  - {inserted_items} sipariş kalemi eklendi")
        if skipped_items > 0:
            print(f"  - ⚠ {skipped_items} kalem atlandı (ürün bulunamadı veya geçersiz)")
        
    except Exception as e:
        conn.rollback()
        print(f"✗ Hata: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        cursor.close()
        conn.close()


def main():
    """Ana fonksiyon"""
    print("=" * 60)
    print("Excel'den Veritabanına Veri Yükleme")
    print("=" * 60)
    print()
    
    # Excel dosya yolları
    product_excel = input("Product Excel dosyası yolunu girin (veya Enter'a basın): ").strip()
    order_excel = input("Test Sipariş Dökümü Excel dosyası yolunu girin (veya Enter'a basın): ").strip()
    
    # Tolerans ayarları
    tolerance_input = input("Tolerans yüzdesi (min-max, örn: 5-10) [varsayılan: 5-10]: ").strip()
    if tolerance_input:
        try:
            min_val, max_val = map(float, tolerance_input.split('-'))
            tolerance_min, tolerance_max = min_val, max_val
        except:
            tolerance_min, tolerance_max = 5.0, 10.0
    else:
        tolerance_min, tolerance_max = 5.0, 10.0
    
    print()
    print(f"Tolerans: %{tolerance_min} - %{tolerance_max}")
    print()
    
    # Ürün kataloğunu yükle
    if product_excel and os.path.exists(product_excel):
        try:
            load_products_from_excel(product_excel)
            print()
        except Exception as e:
            print(f"Ürün yükleme hatası: {e}")
            return
    else:
        print("⚠ Product Excel dosyası atlandı (dosya bulunamadı)")
        print()
    
    # Siparişleri yükle
    if order_excel and os.path.exists(order_excel):
        try:
            load_orders_from_excel(order_excel, tolerance_min, tolerance_max)
            print()
        except Exception as e:
            print(f"Sipariş yükleme hatası: {e}")
            return
    else:
        print("⚠ Sipariş Excel dosyası atlandı (dosya bulunamadı)")
        print()
    
    print("=" * 60)
    print("Veri yükleme tamamlandı!")
    print("=" * 60)


if __name__ == "__main__":
    # Gerekli kütüphaneleri kontrol et
    try:
        import pandas as pd
        import psycopg2
        import openpyxl  # Excel okuma için
    except ImportError as e:
        print(f"Eksik kütüphane: {e}")
        print("Lütfen şu komutla yükleyin: pip install pandas psycopg2-binary openpyxl")
        sys.exit(1)
    
    main()

