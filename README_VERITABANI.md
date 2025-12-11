# Sünger Kesim Optimizasyonu - Veritabanı Şeması

## Genel Bakış

Bu veritabanı şeması, sünger kesim optimizasyonu problemi için tasarlanmıştır. Amaç, en az fire ile sünger kesim planları oluşturmaktır.

## Veritabanı Yapısı

### Ana Tablolar

#### 1. **products** - Ürün Kataloğu
- Product Excel dosyasındaki tüm bilgileri içerir (BlokEn ve BlokBoy hariç)
- `stock_code`: Ana ürün kodu (Siparişlerdeki "Ana Urun Kodu" ile eşleşir)
- Ürün özellikleri: DNS, Kesim tipi, Renk, Mukavemet, Boyutlar vb.

#### 2. **customers** - Müşteriler
- Cari Kodu ve Cari Adı bilgilerini tutar
- Test Sipariş Dökümü'ndeki müşteri bilgileri

#### 3. **orders** - Siparişler
- Sipariş bilgileri: RefKo, Tarihler, Sipariş No
- `tolerance_min` ve `tolerance_max`: %5-10 arası tolerans ayarları
- Müşteri ile ilişkili

#### 4. **order_items** - Sipariş Kalemleri
- Bir siparişteki her ürün için bir kayıt
- `product_id`: Product tablosu ile eşleşme (stock_code üzerinden)
- `quantity`: Sipariş edilen miktar
- `original_quantity`: Değişmeyecek orijinal miktar

#### 5. **optimization_sessions** - Optimizasyon Seansları
- Her optimizasyon çalıştırması bir session
- Hangi siparişlerin optimizasyona dahil edildiği

#### 6. **cutting_plans** - Kesim Planları
- Optimizasyon sonucunda oluşturulan kesim planları
- Kaynak ürün bilgileri (BlokEn x BlokBoy)
- Fire yüzdesi ve alanı bilgileri

#### 7. **cutting_plan_items** - Kesim Planı Kalemleri
- Bir kesim planında hangi sipariş kalemlerinin nasıl kesileceği
- Pozisyon, boyut, miktar bilgileri

#### 8. **cutting_plan_logs** - Kesim Planı Logları
- Tüm kesim planı değişikliklerinin logları
- Otomatik olarak trigger ile kaydedilir

#### 9. **optimization_reports** - Optimizasyon Raporları
- Optimizasyon sonuçlarının raporları
- Toplam fire, alan, miktar bilgileri
- JSON formatında detaylı rapor verisi

#### 10. **system_settings** - Sistem Ayarları
- Genel sistem ayarları

## İlişkiler

```
customers (1) ──< orders (N)
orders (1) ──< order_items (N)
products (1) ──< order_items (N)
products (1) ──< cutting_plans (N) [source_product_id]

optimization_sessions (1) ──< cutting_plans (N)
cutting_plans (1) ──< cutting_plan_items (N)
cutting_plans (1) ──< cutting_plan_logs (N)
order_items (1) ──< cutting_plan_items (N)

optimization_sessions (1) ──< optimization_reports (1)
```

## Kullanım

### 1. Veritabanını Oluşturma

```sql
-- Yeni veritabanı oluştur
CREATE DATABASE sponge_optimization;

-- Veritabanına bağlan
\c sponge_optimization

-- Şemayı çalıştır
\i database_schema.sql
```

### 2. Ürün Kataloğunu Yükleme

Product Excel dosyasındaki verileri `products` tablosuna yükleyin:

```sql
-- Örnek INSERT
INSERT INTO products (
    logical_ref, drm, stock_code, stock_name, group_code,
    width, length, height, unit, dns, cut_type, color,
    durability, block_quantity, unit_m
) VALUES (
    74649, 'Aktif', '20162GRDZ_00000000000347', 
    '16 DNS SERT GRİ DÜZ BLOK 190x200x103',
    '20162DZ', 140, 200, 103, 'Adet', 16, 'BLOK', 
    'GRİ', 'SERT', 1, NULL
);
```

### 3. Sipariş Yükleme

Test Sipariş Dökümü Excel'den siparişleri yükleyin:

```sql
-- Önce müşteriyi ekle (yoksa)
INSERT INTO customers (customer_code, customer_name)
VALUES ('120.01.38013', 'TAMLAS OTO LASTİK MALZ.SAN.TİC.LTD.ŞTİ.')
ON CONFLICT (customer_code) DO NOTHING;

-- Siparişi ekle
INSERT INTO orders (
    order_ref_code, order_date, delivery_date, order_no,
    customer_id, tolerance_min, tolerance_max
)
SELECT 
    'REF001',
    '2025-10-01',
    '2025-10-16',
    '01100019',
    c.id,
    5.00,  -- %5 minimum tolerans
    10.00  -- %10 maksimum tolerans
FROM customers c
WHERE c.customer_code = '120.01.38013'
RETURNING id;

-- Sipariş kalemini ekle (Ana Urun Kodu ile product eşleştirme)
INSERT INTO order_items (
    order_id, product_id, product_name, quantity, original_quantity
)
SELECT 
    o.id,
    p.id,
    '14 DNS STANDART BEYAZ KONTUR44,15x119,8x0,7TMLS-10',
    4,  -- Mik
    4   -- Original quantity
FROM orders o
CROSS JOIN products p
WHERE o.order_no = '01100019'
  AND p.stock_code = '20141BYKN_00000000000083'; -- Ana Urun Kodu
```

### 4. Optimizasyon Çalıştırma

```sql
-- Optimizasyon session'ı oluştur
INSERT INTO optimization_sessions (
    session_name, order_ids, optimization_type, status, started_at
)
VALUES (
    'Optimizasyon - 2025-10-01',
    ARRAY[1, 2, 3],  -- Sipariş ID'leri
    'minimize_waste',
    'processing',
    CURRENT_TIMESTAMP
)
RETURNING id;

-- Optimizasyon algoritması çalıştırılacak (kodunuzda)
-- Sonuçlar cutting_plans ve cutting_plan_items tablolarına kaydedilecek

-- Optimizasyon tamamlandığında
UPDATE optimization_sessions
SET status = 'completed', completed_at = CURRENT_TIMESTAMP
WHERE id = 1;

-- Rapor oluştur
INSERT INTO optimization_reports (
    optimization_session_id,
    total_orders,
    total_order_items,
    total_quantity_ordered,
    total_cutting_plans,
    total_waste_percentage,
    report_data
)
SELECT 
    1,  -- session_id
    COUNT(DISTINCT o.id),
    COUNT(oi.id),
    SUM(oi.quantity),
    COUNT(cp.id),
    AVG(cp.waste_percentage),
    jsonb_build_object(
        'summary', 'Optimizasyon tamamlandı',
        'timestamp', CURRENT_TIMESTAMP
    )
FROM optimization_sessions os
JOIN orders o ON o.id = ANY(os.order_ids)
LEFT JOIN order_items oi ON o.id = oi.order_id
LEFT JOIN cutting_plans cp ON os.id = cp.optimization_session_id
WHERE os.id = 1;
```

### 5. Kesim Planlarını Görüntüleme

```sql
-- Detaylı kesim planı sorgusu
SELECT 
    cp.id AS plan_id,
    cp.plan_no,
    cp.source_width,
    cp.source_length,
    cp.waste_percentage,
    cp.waste_area,
    o.order_no,
    oi.product_name,
    cpi.cut_width,
    cpi.cut_length,
    cpi.cut_quantity,
    cpi.position_x,
    cpi.position_y
FROM cutting_plans cp
JOIN cutting_plan_items cpi ON cp.id = cpi.cutting_plan_id
JOIN order_items oi ON cpi.order_item_id = oi.id
JOIN orders o ON oi.order_id = o.id
WHERE cp.optimization_session_id = 1
ORDER BY cp.id, cpi.id;
```

### 6. Logları Görüntüleme

```sql
-- Kesim planı loglarını görüntüle
SELECT 
    cpl.log_type,
    cpl.log_message,
    cpl.created_at,
    cp.plan_no
FROM cutting_plan_logs cpl
JOIN cutting_plans cp ON cpl.cutting_plan_id = cp.id
WHERE cp.optimization_session_id = 1
ORDER BY cpl.created_at DESC;
```

## Önemli Notlar

1. **BlokEn ve BlokBoy**: Product Excel'deki bu sütunlar veritabanında tutulmuyor. Ancak kesim planlarında kaynak ürün olarak `cutting_plans.source_width` ve `cutting_plans.source_length` olarak kaydedilecek.

2. **Eşleştirme**: Siparişlerdeki "Ana Urun Kodu", `products.stock_code` ile eşleşir.

3. **Tolerans**: Her sipariş yüklemesinde %5-10 arası tolerans belirlenir. Bu tolerans, sipariş kalemlerinin eksik veya fazla teslimat yapılabilmesini sağlar.

4. **Loglama**: Tüm kesim planı değişiklikleri otomatik olarak `cutting_plan_logs` tablosuna kaydedilir.

5. **Optimizasyon Raporu**: Her optimizasyon sonrasında detaylı bir rapor `optimization_reports` tablosuna kaydedilir.

## Sonraki Adımlar

1. Excel'den veri yükleme scriptleri hazırlanmalı
2. Optimizasyon algoritması geliştirilmeli
3. API veya uygulama katmanı oluşturulmalı
4. Kesim planı görselleştirme yapılmalı

