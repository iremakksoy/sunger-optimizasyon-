"""
Excel yükleme - Backend versiyonu
Test Sipariş Dökümü Excel dosyasından siparişleri yükler
"""
import pandas as pd
import psycopg2
from psycopg2.extras import RealDictCursor
from config import DB_CONFIG

def load_orders_from_excel(excel_path, tolerance_min=5.0, tolerance_max=10.0, excel_upload_id=None):
    """
    Test Sipariş Dökümü Excel dosyasından siparişleri yükler
    
    Excel formatı:
    - Header satırı 1. satırda olabilir veya daha aşağıda
    - Sütunlar: Sipariş RefKo, Sipariş Tarihi, Teslim Tarihi, Sipariş No, 
                Cari Kodu, Cari Adı, Ana Ürün Kodu, Ana Ürün Adı, Mik (Miktar)
    """
    print(f"Sipariş Excel dosyası okunuyor: {excel_path}")
    
    # Excel dosyasını header olmadan oku
    df_raw = pd.read_excel(excel_path, header=None)
    
    # Header satırını bul (Excel'de genellikle 1. satırda - index 0)
    header_row = None
    header_keywords = ['Sipariş', 'sipariş', 'RefKo', 'Tarihi', 'No', 'Cari', 'Ürün', 'Urun', 'Ana', 'Mik', 'Miktar', 'Sevk', 'Bekleyen']
    
    for i in range(min(10, len(df_raw))):  # İlk 10 satırda header ara
        row_values = [str(val).lower() if pd.notna(val) else '' for val in df_raw.iloc[i]]
        # Header olup olmadığını kontrol et - en az 3 keyword eşleşmeli
        matches = sum(1 for kw in header_keywords if any(kw.lower() in str(v).lower() for v in row_values))
        if matches >= 3:  # En az 3 keyword eşleşirse header olabilir
            header_row = i
            print(f"✅ Header satırı bulundu: Satır {header_row + 1}")
            break
    
    if header_row is None:
        # Varsayılan olarak 1. satırı (index 0) header olarak kabul et
        header_row = 0
        print("⚠️  Header satırı otomatik bulunamadı, 1. satır (index 0) kullanılıyor")
    
    if header_row >= len(df_raw):
        raise ValueError("Excel dosyasında header satırı bulunamadı!")
    
    # Header'ı al ve sütun adlarını ayarla
    headers = df_raw.iloc[header_row].tolist()
    
    # Veri satırlarını al (header'dan sonra)
    df = df_raw.iloc[header_row + 1:].copy()
    df.columns = headers
    
    # Sütun adlarını temizle ve normalize et
    df.columns = df.columns.astype(str).str.strip()
    
    # Debug: Mevcut sütunları yazdır
    print(f"\n📋 Excel'deki sütunlar: {', '.join(df.columns.tolist())}")
    
    # Sütun adlarını eşleştir (farklı varyasyonları kontrol et)
    def find_column(df, possible_names):
        """Sütun adlarını bul (case-insensitive, kısmi eşleşme)"""
        for col in df.columns:
            col_lower = str(col).lower().strip()
            for name in possible_names:
                name_lower = name.lower().strip()
                # Tam eşleşme veya kısmi eşleşme kontrolü
                if name_lower == col_lower or name_lower in col_lower or col_lower in name_lower:
                    return col
        return None
    
    # Sütun eşleştirmeleri (Excel'deki gerçek sütun adlarına göre)
    # Excel görüntülerine göre sütunlar:
    # - Sipariş No (D sütunu) - ZORUNLU
    # - Cari Kodu (E sütunu) - ZORUNLU
    # - Cari Adı (F sütunu) - ZORUNLU
    # - Ana Urun Kodu (G sütunu) - ZORUNLU
    # - Ana Urun Adı (H sütunu) - ZORUNLU
    # - Miktar (K sütunu) veya Mik (I sütunu) - ZORUNLU
    # - Sipariş RefKo (A sütunu) - OPSİYONEL
    # - Sipariş Tarihi (B sütunu) - OPSİYONEL
    # - Teslim Tarihi (C sütunu) - OPSİYONEL
    
    order_ref_col = find_column(df, ['Sipariş RefKo', 'RefKo', 'Sipariş Ref', 'Ref'])
    order_date_col = find_column(df, ['Sipariş Tarihi', 'Fiş Tarihi', 'Tarih', 'Sipariş Tarih'])
    delivery_date_col = find_column(df, ['Teslim Tarihi', 'Teslim Tarih', 'Delivery Date'])
    order_no_col = find_column(df, ['Sipariş No', 'Fiş No', 'Order No', 'No'])
    # Cari Kodu - Excel'deki gerçek adı
    customer_code_col = find_column(df, ['Cari Kodu', 'Müşter Kodu', 'Müşteri Kodu', 'Customer Code'])
    customer_name_col = find_column(df, ['Cari Adı', 'Müşteri Adı', 'Customer Name', 'Cari Ad'])
    product_code_col = find_column(df, ['Ana Urun Kodu', 'Ana Ürün Kodu', 'Product Code', 'Urun Kodu', 'Ürün Kodu'])
    product_name_col = find_column(df, ['Ana Urun Adı', 'Ana Ürün Adı', 'Product Name', 'Urun Adı', 'Ürün Adı'])
    # Miktar - "Miktar" veya "Mik" olabilir
    quantity_col = find_column(df, ['Miktar', 'Mik', 'Quantity', 'Mik.', 'Qty'])
    
    # Debug: Bulunan sütunları yazdır
    print(f"✅ Bulunan sütunlar:")
    print(f"   Sipariş Tarihi: {order_date_col}")
    print(f"   Sipariş No: {order_no_col}")
    print(f"   Cari Kodu: {customer_code_col}")
    print(f"   Cari Adı: {customer_name_col}")
    print(f"   Ana Ürün Kodu: {product_code_col}")
    print(f"   Ana Ürün Adı: {product_name_col}")
    print(f"   Miktar: {quantity_col}")
    
    # Eksik sütunları kontrol et (sadece zorunlu olanlar)
    missing_cols = []
    if not order_no_col:
        missing_cols.append('Sipariş No')
    if not customer_code_col:
        missing_cols.append('Cari Kodu')
    if not customer_name_col:
        missing_cols.append('Cari Adı')
    if not product_code_col:
        missing_cols.append('Ana Ürün Kodu')
    if not product_name_col:
        missing_cols.append('Ana Ürün Adı')
    if not quantity_col:
        missing_cols.append('Miktar (veya Mik)')
    
    if missing_cols:
        available_cols = ', '.join(df.columns.tolist())
        error_msg = (
            f"Gerekli sütunlar bulunamadı: {', '.join(missing_cols)}\n"
            f"Mevcut sütunlar: {available_cols}"
        )
        print(f"\n❌ HATA: {error_msg}")
        raise ValueError(error_msg)
    
    # Opsiyonel sütunlar için uyarı
    if not order_date_col:
        print("⚠️  'Sipariş Tarihi' sütunu bulunamadı, bugünün tarihi kullanılacak")
    if not delivery_date_col:
        print("⚠️  'Teslim Tarihi' sütunu bulunamadı, sipariş tarihinden 15 gün sonra hesaplanacak")
    
    print(f"✅ Sütunlar bulundu:")
    print(f"   Sipariş Tarihi: {order_date_col}")
    print(f"   Teslim Tarihi: {delivery_date_col or 'Yok (otomatik hesaplanacak)'}")
    print(f"   Sipariş No: {order_no_col}")
    print(f"   Cari Kodu: {customer_code_col}")
    print(f"   Cari Adı: {customer_name_col}")
    print(f"   Ana Ürün Kodu: {product_code_col}")
    print(f"   Ana Ürün Adı: {product_name_col}")
    print(f"   Miktar: {quantity_col}")
    
    # Veriyi çıkar
    orders_data = []
    from datetime import datetime
    
    for idx, row in df.iterrows():
        # Veriyi çıkar
        try:
            # Zorunlu alanlar
            order_no = str(row[order_no_col]).strip() if pd.notna(row[order_no_col]) else None
            customer_code = str(row[customer_code_col]).strip() if pd.notna(row[customer_code_col]) else None
            customer_name = str(row[customer_name_col]).strip() if pd.notna(row[customer_name_col]) else None
            product_stock_code = str(row[product_code_col]).strip() if pd.notna(row[product_code_col]) else None
            product_name = str(row[product_name_col]).strip() if pd.notna(row[product_name_col]) else None
            
            # Opsiyonel alanlar
            order_ref_code = str(row[order_ref_col]).strip() if order_ref_col and pd.notna(row[order_ref_col]) else None
            
            # Miktarı al ve temizle
            quantity_raw = row[quantity_col]
            if pd.isna(quantity_raw):
                continue
            
            # Miktarı sayısal yap (virgül veya nokta ayırıcı olabilir)
            try:
                if isinstance(quantity_raw, str):
                    quantity_raw = quantity_raw.replace(',', '.').strip()
                quantity = int(float(quantity_raw))
            except:
                continue
            
            # Geçerli veri kontrolü (zorunlu alanlar)
            if not order_no or order_no == 'nan' or order_no == '0' or order_no == '':
                continue
            if not product_stock_code or product_stock_code == 'nan' or product_stock_code == '':
                continue
            if quantity <= 0:
                continue
            
            # Sipariş tarihi (opsiyonel)
            order_date_val = None
            if order_date_col and pd.notna(row[order_date_col]):
                try:
                    order_date_val = pd.to_datetime(row[order_date_col], errors='coerce')
                    if pd.isna(order_date_val):
                        order_date_val = None
                except:
                    order_date_val = None
            
            # Sipariş tarihi yoksa bugünün tarihi kullan
            if order_date_val is None:
                order_date_val = pd.Timestamp.now()
            
            # Teslim tarihi (opsiyonel)
            delivery_date_val = None
            if delivery_date_col and pd.notna(row[delivery_date_col]):
                try:
                    delivery_date_val = pd.to_datetime(row[delivery_date_col], errors='coerce')
                    if pd.isna(delivery_date_val):
                        delivery_date_val = None
                except:
                    delivery_date_val = None
            
            # Teslim tarihi yoksa sipariş tarihinden +15 gün
            if delivery_date_val is None:
                delivery_date_val = order_date_val + pd.Timedelta(days=15)
            
            # Order ref code yoksa sipariş no'dan oluştur
            if not order_ref_code or order_ref_code == 'nan' or order_ref_code == '':
                order_ref_code = f"REF_{order_no}"
            
            orders_data.append({
                'order_ref_code': order_ref_code,
                'order_date': order_date_val.date() if pd.notna(order_date_val) else datetime.now().date(),
                'delivery_date': delivery_date_val.date() if pd.notna(delivery_date_val) else (order_date_val + pd.Timedelta(days=15)).date(),
                'order_no': order_no,
                'customer_code': customer_code,
                'customer_name': customer_name,
                'product_stock_code': product_stock_code,
                'product_name': product_name,
                'quantity': quantity
            })
        except Exception as e:
            # Hatalı satırları atla
            print(f"⚠️  Satır {idx + header_row + 2} atlandı: {str(e)}")
            continue
    
    print(f"\n📊 Toplam {len(orders_data)} sipariş kalemi bulundu")
    
    if len(orders_data) == 0:
        raise ValueError("Excel dosyasında geçerli sipariş verisi bulunamadı!")
    
    # Veritabanına kaydet
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        inserted_orders = 0
        inserted_items = 0
        skipped_items = 0
        
        # Siparişleri grupla (order_no'ya göre)
        from collections import defaultdict
        grouped_orders = defaultdict(list)
        
        for order_data in orders_data:
            key = order_data['order_no']
            grouped_orders[key].append(order_data)
        
        print(f"\n📦 {len(grouped_orders)} farklı sipariş numarası bulundu")
        
        for order_no, order_group in grouped_orders.items():
            first_row = order_group[0]
            
            # Müşteriyi ekle/güncelle
            cursor.execute("""
                INSERT INTO customers (customer_code, customer_name)
                VALUES (%s, %s)
                ON CONFLICT (customer_code)
                DO UPDATE SET customer_name = EXCLUDED.customer_name
                RETURNING id
            """, (first_row['customer_code'], first_row['customer_name']))
            
            customer_result = cursor.fetchone()
            customer_id = customer_result['id'] if customer_result else None
            
            # Siparişi ekle
            if excel_upload_id:
                cursor.execute("""
                    INSERT INTO orders (
                        order_ref_code, order_date, delivery_date, order_no,
                        customer_id, tolerance_min, tolerance_max, excel_upload_id
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (order_no) DO UPDATE SET
                        order_ref_code = EXCLUDED.order_ref_code,
                        order_date = EXCLUDED.order_date,
                        delivery_date = EXCLUDED.delivery_date,
                        tolerance_min = EXCLUDED.tolerance_min,
                        tolerance_max = EXCLUDED.tolerance_max,
                        excel_upload_id = EXCLUDED.excel_upload_id
                    RETURNING id
                """, (
                    first_row['order_ref_code'],
                    first_row['order_date'],
                    first_row['delivery_date'],
                    order_no,
                    customer_id,
                    tolerance_min,
                    tolerance_max,
                    excel_upload_id
                ))
            else:
                cursor.execute("""
                    INSERT INTO orders (
                        order_ref_code, order_date, delivery_date, order_no,
                        customer_id, tolerance_min, tolerance_max
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (order_no) DO UPDATE SET
                        order_ref_code = EXCLUDED.order_ref_code,
                        order_date = EXCLUDED.order_date,
                        delivery_date = EXCLUDED.delivery_date,
                        tolerance_min = EXCLUDED.tolerance_min,
                        tolerance_max = EXCLUDED.tolerance_max
                    RETURNING id
                """, (
                    first_row['order_ref_code'],
                    first_row['order_date'],
                    first_row['delivery_date'],
                    order_no,
                    customer_id,
                    tolerance_min,
                    tolerance_max
                ))
            
            result = cursor.fetchone()
            if result:
                order_id = result['id'] if isinstance(result, dict) else result[0]
                if cursor.rowcount > 0:
                    inserted_orders += 1
            else:
                cursor.execute("SELECT id FROM orders WHERE order_no = %s", (order_no,))
                result = cursor.fetchone()
                if result:
                    order_id = result['id'] if isinstance(result, dict) else result[0]
            
            # Sipariş kalemlerini ekle
            for row in order_group:
                # Ürünü bul (Ana Ürün Kodu ile products.stock_code eşleştirmesi)
                cursor.execute("SELECT id FROM products WHERE stock_code = %s", (row['product_stock_code'],))
                product_result = cursor.fetchone()
                
                if product_result:
                    product_id = product_result['id'] if isinstance(product_result, dict) else product_result[0]
                    
                    cursor.execute("""
                        INSERT INTO order_items (
                            order_id, product_id, product_name, quantity, original_quantity
                        )
                        VALUES (%s, %s, %s, %s, %s)
                        ON CONFLICT (order_id, product_id)
                        DO UPDATE SET 
                            quantity = EXCLUDED.quantity,
                            original_quantity = EXCLUDED.original_quantity,
                            product_name = EXCLUDED.product_name
                    """, (
                        order_id, 
                        product_id, 
                        row['product_name'], 
                        row['quantity'], 
                        row['quantity']
                    ))
                    
                    inserted_items += 1
                else:
                    skipped_items += 1
                    print(f"⚠️  Ürün bulunamadı: {row['product_stock_code']} (Sipariş: {order_no})")
        
        conn.commit()
        
        result_msg = f"{inserted_orders} sipariş, {inserted_items} sipariş kalemi yüklendi"
        if skipped_items > 0:
            result_msg += f" ({skipped_items} kalem ürün bulunamadığı için atlandı)"
        
        print(f"\n✅ {result_msg}")
        
        return {
            'orders': inserted_orders,
            'items': inserted_items,
            'skipped_items': skipped_items,
            'message': result_msg
        }
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()
