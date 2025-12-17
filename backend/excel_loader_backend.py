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
    def find_column(df, possible_names, exact_only=False):
        """Sütun adlarını bul (case-insensitive, tam eşleşme öncelikli)
        
        Args:
            df: DataFrame
            possible_names: Olası sütun adları listesi
            exact_only: True ise sadece tam eşleşme kabul et (default: False)
        """
        # Önce tam eşleşme dene (boşluklar normalize edilmiş)
        for col in df.columns:
            col_str = str(col).strip()
            for name in possible_names:
                name_clean = name.strip()
                # Tam eşleşme (büyük/küçük harf duyarsız, boşluk normalize)
                if col_str.lower().replace(' ', '').replace('_', '') == name_clean.lower().replace(' ', '').replace('_', ''):
                    return col
                # Direkt tam eşleşme
                if col_str.lower() == name_clean.lower():
                    return col
        
        if exact_only:
            return None
        
        # Tam eşleşme yoksa, kısmi eşleşme dene (sadece güvenli durumlarda)
        for col in df.columns:
            col_lower = str(col).lower().strip()
            for name in possible_names:
                name_lower = name.lower().strip()
                # Yeterince uzun ve içeriyorsa kabul et (min 5 karakter)
                if len(name_lower) >= 5 and name_lower in col_lower:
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
    # ÜRÜN KODU: Özel mantık - Excel'de sütun adı yanlış olabilir, format kontrolü yapacağız
    # Önce "Ana Urun Kodu" sütununu bul
    product_code_col = None
    for col_name in ['Ana Urun Kodu', 'Ana Ürün Kodu', 'Malz. Kodu', 'Malz Kodu', 'Product Code', 'Urun Kodu', 'Ürün Kodu']:
        product_code_col = find_column(df, [col_name], exact_only=True)
        if product_code_col:
            break
    # Eğer tam eşleşme bulunamadıysa, daha geniş arama yap
    if not product_code_col:
        product_code_col = find_column(df, ['Ana Urun Kodu', 'Ana Ürün Kodu', 'Malz. Kodu', 'Product Code', 'Urun Kodu', 'Ürün Kodu'])
    
    # ÖZEL DURUM: Eğer "Ana Urun Kodu" sütununda ürün kodu formatı yoksa, "Müşter Kodu" sütununu kontrol et
    # (Bazı Excel dosyalarında sütunlar karışık olabilir)
    if product_code_col and len(df) > 0:
        # İlk birkaç satırı kontrol et - ürün kodu formatında mı?
        sample_values = []
        for idx in range(min(5, len(df))):
            try:
                val = str(df.iloc[idx].get(product_code_col, '')).strip()
                if val and val != 'nan' and len(val) > 5:
                    sample_values.append(val)
            except:
                pass
        
        # Ürün kodu formatı kontrolü: _ içermeli, sayı ve harf kombinasyonu olmalı (örn: 20141BYKN_00000000000083)
        has_product_code_format = False
        for val in sample_values[:3]:  # İlk 3 değeri kontrol et
            if val and '_' in val and any(c.isdigit() for c in val) and any(c.isalpha() for c in val) and len(val) > 10:
                has_product_code_format = True
                break
        
        if not has_product_code_format and len(sample_values) > 0:
            # "Ana Urun Kodu" sütununda ürün kodu yok, "Müşter Kodu" sütununu dene
            print(f"⚠️  'Ana Urun Kodu' sütununda ürün kodu formatı bulunamadı (örnek: '{sample_values[0][:50] if sample_values else 'YOK'}'), 'Müşter Kodu' sütunu kontrol ediliyor...")
            muster_kodu_col = find_column(df, ['Müşter Kodu', 'Müşteri Kodu', 'Cari Kodu'])
            if muster_kodu_col:
                # "Müşter Kodu" sütunundaki değerleri kontrol et
                muster_sample_values = []
                for idx in range(min(5, len(df))):
                    try:
                        val = str(df.iloc[idx].get(muster_kodu_col, '')).strip()
                        if val and val != 'nan' and len(val) > 5:
                            muster_sample_values.append(val)
                    except:
                        pass
                
                # Ürün kodu formatı var mı?
                for val in muster_sample_values[:3]:
                    if val and '_' in val and any(c.isdigit() for c in val) and any(c.isalpha() for c in val) and len(val) > 10:
                        print(f"✅ 'Müşter Kodu' sütununda ürün kodu formatı bulundu! (örnek: '{val}') Bu sütun ürün kodu olarak kullanılacak.")
                        product_code_col = muster_kodu_col
                        break
    product_name_col = find_column(df, ['Ana Urun Adı', 'Ana Ürün Adı', 'Product Name', 'Urun Adı', 'Ürün Adı', 'Malz. Adı'])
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
    
    print(f"\n✅ Sütunlar bulundu:")
    print(f"   Sipariş Tarihi: {order_date_col}")
    print(f"   Teslim Tarihi: {delivery_date_col or 'Yok (otomatik hesaplanacak)'}")
    print(f"   Sipariş No: {order_no_col}")
    print(f"   Cari Kodu: {customer_code_col}")
    print(f"   Cari Adı: {customer_name_col}")
    print(f"   ⭐ Ana Ürün Kodu: {product_code_col} ⭐ (ÖNEMLİ: Bu sütun ürün kodlarını içermeli!)")
    print(f"   Ana Ürün Adı: {product_name_col}")
    print(f"   Miktar: {quantity_col}")
    
    # Ürün kodu sütununun müşteri adı ile karışmadığından emin ol (sadece gerçekten aynıysa uyar)
    # NOT: Eğer product_code_col "Müşter Kodu" sütunundan alındıysa, bu normaldir ve uyarı vermeyiz
    original_product_code_col_name = None
    if product_code_col:
        for col_name in ['Ana Urun Kodu', 'Ana Ürün Kodu', 'Malz. Kodu']:
            if find_column(df, [col_name], exact_only=True) == product_code_col:
                original_product_code_col_name = col_name
                break
    
    # Eğer product_code_col "Ana Urun Kodu" gibi normal bir sütunsa ve customer_name_col ile çakışıyorsa uyar
    if (product_code_col and customer_name_col and product_code_col == customer_name_col and 
        original_product_code_col_name):
        error_msg = f"HATA: '{original_product_code_col_name}' sütunu ile 'Müşteri Adı' sütunu aynı sütunu işaret ediyor: '{product_code_col}'. Excel dosyasını kontrol edin!"
        print(f"\n❌ {error_msg}")
        raise ValueError(error_msg)
    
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
            
            # DEBUG: İlk 5 satır için ne okunduğunu göster
            if idx < 5:
                print(f"🔍 DEBUG Satır {idx+1}:")
                print(f"   - Sütun '{product_code_col}' → Ürün Kodu: '{product_stock_code}'")
                print(f"   - Sütun '{customer_name_col}' → Müşteri: '{customer_name[:40] if customer_name else None}...'")
                print(f"   - Sipariş No: '{order_no}'")
                # Ürün kodunun geçerli olup olmadığını kontrol et
                if product_stock_code:
                    # Ürün kodunun tipik formatını kontrol et (örn: harf+sayı kombinasyonu)
                    is_valid_format = len(product_stock_code) > 5 and any(c.isdigit() for c in product_stock_code) and any(c.isalpha() for c in product_stock_code)
                    if not is_valid_format:
                        print(f"   ⚠️  UYARI: Ürün kodu formatı şüpheli görünüyor! (Müşteri adı gibi görünüyor olabilir)")
            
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
            for row_idx, row in enumerate(order_group):
                # Debug: İlk birkaç satır için ne okunduğunu göster
                if row_idx < 2:
                    print(f"🔍 DEBUG order_group[{row_idx}]: product_stock_code='{row.get('product_stock_code', 'YOK')}', customer_name='{row.get('customer_name', 'YOK')[:30]}...'")
                
                product_stock_code_clean = str(row.get('product_stock_code', '')).strip() if row.get('product_stock_code') else ''
                if not product_stock_code_clean or product_stock_code_clean == 'nan' or product_stock_code_clean == '':
                    print(f"  ⚠️  DEBUG: product_stock_code boş! Row keys: {list(row.keys())}")
                    continue
                
                # Ürünü bul (Ana Ürün Kodu ile products.stock_code eşleştirmesi)
                # ÖNCE TAM EŞLEŞME DENE (en hızlı ve güvenli)
                cursor.execute("SELECT id, stock_code FROM products WHERE stock_code = %s LIMIT 1", (product_stock_code_clean,))
                product_result = cursor.fetchone()
                
                if not product_result:
                    # Boşlukları temizleyip tekrar dene
                    cleaned_code = product_stock_code_clean.strip()
                    if cleaned_code != product_stock_code_clean:
                        cursor.execute("SELECT id, stock_code FROM products WHERE stock_code = %s LIMIT 1", (cleaned_code,))
                        product_result = cursor.fetchone()
                
                if not product_result:
                    # Büyük/küçük harf duyarsız arama (son çare)
                    cursor.execute("SELECT id, stock_code FROM products WHERE LOWER(TRIM(stock_code)) = LOWER(TRIM(%s)) LIMIT 1", (product_stock_code_clean,))
                    product_result = cursor.fetchone()
                
                if product_result:
                    product_id = product_result['id'] if isinstance(product_result, dict) else product_result[0]
                    matched_stock_code = product_result['stock_code'] if isinstance(product_result, dict) else product_result[1]
                    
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
                    print(f"  ✅ Kalem eklendi: {product_stock_code_clean} → {matched_stock_code} (Miktar: {row['quantity']})")
                else:
                    skipped_items += 1
                    # Daha detaylı log - toplam ürün sayısı ve örnek kodlar
                    cursor.execute("SELECT COUNT(*) as total FROM products")
                    total_count = cursor.fetchone()
                    # RealDictCursor kullanıldığı için dictionary döner
                    total = total_count['total'] if total_count and isinstance(total_count, dict) else (total_count[0] if total_count else 0)
                    
                    # Benzer kod araması yap (ilk kısmı eşleşen)
                    code_prefix = product_stock_code_clean.split('_')[0] if '_' in product_stock_code_clean else product_stock_code_clean[:10]
                    cursor.execute("SELECT stock_code FROM products WHERE stock_code LIKE %s LIMIT 5", (f"{code_prefix}%",))
                    similar_products = cursor.fetchall()
                    similar_codes = [p['stock_code'] if isinstance(p, dict) else (p[0] if isinstance(p, (list, tuple)) else str(p)) for p in similar_products]
                    
                    print(f"  ❌ Ürün bulunamadı: '{product_stock_code_clean}' (Sipariş: {order_no})")
                    print(f"     Toplam products tablosunda {total} ürün var")
                    if similar_codes:
                        print(f"     Benzer kodlar (ilk {len(similar_codes)}): {similar_codes}")
                    else:
                        # İlk 3 ürün kodunu örnek olarak al
                        cursor.execute("SELECT stock_code FROM products LIMIT 3")
                        sample_products = cursor.fetchall()
                        sample_codes = [p['stock_code'] if isinstance(p, dict) else (p[0] if isinstance(p, (list, tuple)) else str(p)) for p in sample_products]
                        print(f"     Örnek stock_code'lar: {sample_codes}")
        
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
