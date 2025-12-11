-- =====================================================
-- SÜNGER KESİM OPTİMİZASYONU VERİTABANI ŞEMASI
-- PostgreSQL Veritabanı Tasarımı
-- =====================================================

-- Mevcut veritabanını sil ve yeniden oluştur (opsiyonel - dikkatli kullanın!)
-- DROP DATABASE IF EXISTS sponge_optimization;
-- CREATE DATABASE sponge_optimization;

-- Veritabanını kullan
-- \c sponge_optimization;

-- =====================================================
-- 1. ÜRÜN KATALOĞU TABLOSU (PRODUCTS)
-- Product Excel dosyasından alınacak veriler
-- BlokEn ve BlokBoy hariç tüm sütunlar tutulacak
-- =====================================================
CREATE TABLE products (
    id BIGSERIAL PRIMARY KEY,
    logical_ref BIGINT NOT NULL UNIQUE, -- LOGICALREF
    drm VARCHAR(50) NOT NULL, -- DRM (Durum: Aktif, Pasif vb.)
    stock_code VARCHAR(100) NOT NULL UNIQUE, -- Stok Kodu (Ana Urun Kodu ile eşleşecek)
    stock_name TEXT NOT NULL, -- Stok Adı
    group_code VARCHAR(50), -- GrupKodu
    width DECIMAL(10, 2) DEFAULT 0, -- En
    length DECIMAL(10, 2) DEFAULT 0, -- Boy
    height DECIMAL(10, 2) DEFAULT 0, -- Yüks. (Yükseklik)
    unit VARCHAR(20) NOT NULL, -- Birim (Adet, Metre, M3 vb.)
    dns INTEGER, -- DNS değeri
    cut_type VARCHAR(50), -- Kesim (BLOK, RULO, KNTR vb.)
    color VARCHAR(50), -- Renk (GRİ, BEYAZ, BYZ vb.)
    durability VARCHAR(50), -- Mukav. (SERT, NORM vb.)
    block_quantity INTEGER DEFAULT 0, -- BlokÇıkanAdet
    unit_m DECIMAL(10, 2), -- Birim M
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Ürün kataloğu için indeksler
CREATE INDEX idx_products_stock_code ON products(stock_code);
CREATE INDEX idx_products_group_code ON products(group_code);
CREATE INDEX idx_products_dns ON products(dns);
CREATE INDEX idx_products_drm ON products(drm);

-- =====================================================
-- 2. CARİLER (MÜŞTERİLER) TABLOSU
-- Test Sipariş Dökümü'ndeki Cari Kodu ve Cari Adı
-- =====================================================
CREATE TABLE customers (
    id BIGSERIAL PRIMARY KEY,
    customer_code VARCHAR(50) NOT NULL UNIQUE, -- Cari Kodu
    customer_name TEXT NOT NULL, -- Cari Adı
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_customers_code ON customers(customer_code);

-- =====================================================
-- 3. SİPARİŞLER TABLOSU
-- Test Sipariş Dökümü'ndeki sipariş bilgileri
-- =====================================================
CREATE TABLE orders (
    id BIGSERIAL PRIMARY KEY,
    order_ref_code VARCHAR(100) NOT NULL, -- Sipariş RefKo
    order_date DATE NOT NULL, -- Sipariş Tarihi
    delivery_date DATE NOT NULL, -- Teslim Tarihi
    order_no VARCHAR(50) NOT NULL UNIQUE, -- Sipariş No
    customer_id BIGINT NOT NULL REFERENCES customers(id) ON DELETE CASCADE, -- Cari Kodu ile ilişki
    tolerance_min DECIMAL(5, 2) DEFAULT 5.00, -- Tolerans minimum % (varsayılan %5)
    tolerance_max DECIMAL(5, 2) DEFAULT 10.00, -- Tolerans maksimum % (varsayılan %10)
    status VARCHAR(50) DEFAULT 'pending', -- Sipariş durumu: pending, processing, completed, cancelled
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- Sipariş yükleme zamanı
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_orders_order_no ON orders(order_no);
CREATE INDEX idx_orders_order_ref_code ON orders(order_ref_code);
CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_orders_delivery_date ON orders(delivery_date);
CREATE INDEX idx_orders_status ON orders(status);

-- =====================================================
-- 4. SİPARİŞ KALEMLERİ TABLOSU
-- Bir siparişte birden fazla ürün olabilir
-- =====================================================
CREATE TABLE order_items (
    id BIGSERIAL PRIMARY KEY,
    order_id BIGINT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id BIGINT NOT NULL REFERENCES products(id) ON DELETE RESTRICT,
    product_name TEXT NOT NULL, -- Ana Urun Adı (sipariş anındaki isim, ürün katalogundan farklı olabilir)
    quantity INTEGER NOT NULL CHECK (quantity > 0), -- Mik (Miktar)
    original_quantity INTEGER NOT NULL, -- Orijinal sipariş miktarı (değişmeyecek)
    status VARCHAR(50) DEFAULT 'pending', -- Kalem durumu: pending, planned, cut, completed
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(order_id, product_id) -- Aynı siparişte aynı ürün bir kez
);

CREATE INDEX idx_order_items_order_id ON order_items(order_id);
CREATE INDEX idx_order_items_product_id ON order_items(product_id);
CREATE INDEX idx_order_items_status ON order_items(status);

-- =====================================================
-- 5. OPTİMİZASYON SEANSLARI TABLOSU
-- Her optimizasyon çalıştırması bir session
-- =====================================================
CREATE TABLE optimization_sessions (
    id BIGSERIAL PRIMARY KEY,
    session_name VARCHAR(200), -- Oturum adı
    order_ids BIGINT[] NOT NULL, -- Optimizasyona dahil edilen sipariş ID'leri
    optimization_type VARCHAR(50) DEFAULT 'minimize_waste', -- Optimizasyon tipi
    status VARCHAR(50) DEFAULT 'pending', -- pending, processing, completed, failed
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(100) -- Kim tarafından oluşturuldu
);

CREATE INDEX idx_optimization_sessions_status ON optimization_sessions(status);
CREATE INDEX idx_optimization_sessions_created_at ON optimization_sessions(created_at);

-- =====================================================
-- 6. STOK TABLOSU
-- Ham bloklar ve kesimden kalan parçalar
-- Her stok parçası ayrı bir kayıt (yeni ID alır)
-- =====================================================
CREATE TABLE stock (
    id BIGSERIAL PRIMARY KEY,
    stock_code VARCHAR(100) UNIQUE, -- Stok kodu (kesimden kalan parçalar için otomatik oluşturulur: REMAINDER-YYYYMMDD-XXXXX)
    product_id BIGINT REFERENCES products(id) ON DELETE SET NULL, -- Orijinal ürün referansı (ham blok ise)
    stock_type VARCHAR(50) NOT NULL DEFAULT 'original', -- 'original' (ham blok) veya 'remainder' (kesimden kalan)
    width DECIMAL(10, 2) NOT NULL, -- Genişlik (En)
    length DECIMAL(10, 2) NOT NULL, -- Uzunluk (Boy)
    height DECIMAL(10, 2) NOT NULL DEFAULT 0, -- Yükseklik
    source_cutting_plan_id BIGINT REFERENCES cutting_plans(id) ON DELETE SET NULL, -- Hangi kesim planından kaldı (remainder ise)
    source_stock_id BIGINT REFERENCES stock(id) ON DELETE SET NULL, -- Hangi stoktan kesildi (remainder ise)
    status VARCHAR(50) DEFAULT 'available', -- 'available', 'reserved', 'used', 'discarded'
    notes TEXT, -- Notlar
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CHECK (stock_type IN ('original', 'remainder')),
    CHECK (status IN ('available', 'reserved', 'used', 'discarded'))
);

-- Stok için indeksler
CREATE INDEX idx_stock_stock_code ON stock(stock_code);
CREATE INDEX idx_stock_product_id ON stock(product_id);
CREATE INDEX idx_stock_stock_type ON stock(stock_type);
CREATE INDEX idx_stock_status ON stock(status);
CREATE INDEX idx_stock_source_cutting_plan_id ON stock(source_cutting_plan_id);
CREATE INDEX idx_stock_source_stock_id ON stock(source_stock_id);
CREATE INDEX idx_stock_available ON stock(status, stock_type) WHERE status = 'available';

-- Stok kodu otomatik oluşturma fonksiyonu (kesimden kalan parçalar için)
CREATE OR REPLACE FUNCTION generate_remainder_stock_code()
RETURNS VARCHAR(100) AS $$
DECLARE
    new_code VARCHAR(100);
    date_part VARCHAR(8);
    seq_part INTEGER;
BEGIN
    date_part := TO_CHAR(CURRENT_DATE, 'YYYYMMDD');
    
    -- Bugün oluşturulan remainder sayısını bul
    SELECT COALESCE(MAX(CAST(SUBSTRING(stock_code FROM 18) AS INTEGER)), 0) + 1
    INTO seq_part
    FROM stock
    WHERE stock_code LIKE 'REMAINDER-' || date_part || '-%';
    
    new_code := 'REMAINDER-' || date_part || '-' || LPAD(seq_part::TEXT, 5, '0');
    
    RETURN new_code;
END;
$$ LANGUAGE plpgsql;

-- =====================================================
-- 7. KESİM PLANLARI TABLOSU
-- Optimizasyon sonucunda oluşturulan kesim planları
-- =====================================================
CREATE TABLE cutting_plans (
    id BIGSERIAL PRIMARY KEY,
    optimization_session_id BIGINT NOT NULL REFERENCES optimization_sessions(id) ON DELETE CASCADE,
    plan_no VARCHAR(50) NOT NULL, -- Plan numarası
    source_stock_id BIGINT REFERENCES stock(id) ON DELETE SET NULL, -- Hangi stoktan kesildi (STOCK tablosundan)
    source_product_id BIGINT REFERENCES products(id) ON DELETE SET NULL, -- Hangi üründen kesilecek (kaynak ürün - BlokEn x BlokBoy) [DEPRECATED - source_stock_id kullanılacak]
    source_width DECIMAL(10, 2), -- Kaynak ürün genişliği (BlokEn)
    source_length DECIMAL(10, 2), -- Kaynak ürün uzunluğu (BlokBoy)
    waste_percentage DECIMAL(5, 2) DEFAULT 0, -- Bu plan için fire yüzdesi
    waste_area DECIMAL(10, 2) DEFAULT 0, -- Fire alanı
    total_area DECIMAL(10, 2) NOT NULL, -- Toplam alan
    used_area DECIMAL(10, 2) NOT NULL, -- Kullanılan alan
    status VARCHAR(50) DEFAULT 'planned', -- planned, in_progress, completed, cancelled
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_cutting_plans_session_id ON cutting_plans(optimization_session_id);
CREATE INDEX idx_cutting_plans_status ON cutting_plans(status);
CREATE INDEX idx_cutting_plans_plan_no ON cutting_plans(plan_no);
CREATE INDEX idx_cutting_plans_source_stock_id ON cutting_plans(source_stock_id);

-- =====================================================
-- 8. KESİM PLANI KALEMLERİ TABLOSU
-- Bir kesim planında hangi sipariş kalemlerinin nasıl kesileceği
-- =====================================================
CREATE TABLE cutting_plan_items (
    id BIGSERIAL PRIMARY KEY,
    cutting_plan_id BIGINT NOT NULL REFERENCES cutting_plans(id) ON DELETE CASCADE,
    order_item_id BIGINT NOT NULL REFERENCES order_items(id) ON DELETE CASCADE,
    position_x DECIMAL(10, 2) DEFAULT 0, -- X pozisyonu (kesim planındaki konum)
    position_y DECIMAL(10, 2) DEFAULT 0, -- Y pozisyonu
    cut_width DECIMAL(10, 2) NOT NULL, -- Kesilecek genişlik
    cut_length DECIMAL(10, 2) NOT NULL, -- Kesilecek uzunluk
    cut_quantity INTEGER NOT NULL CHECK (cut_quantity > 0), -- Bu planda kesilecek adet
    rotation INTEGER DEFAULT 0, -- Döndürme açısı (0, 90, 180, 270)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_cutting_plan_items_plan_id ON cutting_plan_items(cutting_plan_id);
CREATE INDEX idx_cutting_plan_items_order_item_id ON cutting_plan_items(order_item_id);

-- =====================================================
-- 9. KESİM PLANI LOGLARI TABLOSU
-- Kesim planlarının logları (her değişiklik kaydedilecek)
-- =====================================================
CREATE TABLE cutting_plan_logs (
    id BIGSERIAL PRIMARY KEY,
    cutting_plan_id BIGINT NOT NULL REFERENCES cutting_plans(id) ON DELETE CASCADE,
    log_type VARCHAR(50) NOT NULL, -- create, update, delete, status_change, optimization
    log_message TEXT, -- Log mesajı
    old_data JSONB, -- Eski veri (varsa)
    new_data JSONB, -- Yeni veri (varsa)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(100) -- Kim tarafından yapıldı
);

CREATE INDEX idx_cutting_plan_logs_plan_id ON cutting_plan_logs(cutting_plan_id);
CREATE INDEX idx_cutting_plan_logs_type ON cutting_plan_logs(log_type);
CREATE INDEX idx_cutting_plan_logs_created_at ON cutting_plan_logs(created_at);

-- =====================================================
-- 10. OPTİMİZASYON RAPORLARI TABLOSU
-- Optimizasyon sonuçlarının raporları
-- =====================================================
CREATE TABLE optimization_reports (
    id BIGSERIAL PRIMARY KEY,
    optimization_session_id BIGINT NOT NULL REFERENCES optimization_sessions(id) ON DELETE CASCADE,
    total_orders INTEGER NOT NULL DEFAULT 0, -- Toplam sipariş sayısı
    total_order_items INTEGER NOT NULL DEFAULT 0, -- Toplam sipariş kalemi sayısı
    total_quantity_ordered INTEGER NOT NULL DEFAULT 0, -- Toplam sipariş edilen miktar
    total_quantity_deliverable INTEGER NOT NULL DEFAULT 0, -- Toplam teslim edilebilir miktar (tolerans dahil)
    total_cutting_plans INTEGER NOT NULL DEFAULT 0, -- Toplam kesim planı sayısı
    total_waste_percentage DECIMAL(5, 2) DEFAULT 0, -- Toplam fire yüzdesi
    total_waste_area DECIMAL(10, 2) DEFAULT 0, -- Toplam fire alanı
    total_area DECIMAL(10, 2) DEFAULT 0, -- Toplam alan
    optimization_time_seconds DECIMAL(10, 2), -- Optimizasyon süresi (saniye)
    report_data JSONB, -- Detaylı rapor verisi (JSON formatında)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_optimization_reports_session_id ON optimization_reports(optimization_session_id);
CREATE INDEX idx_optimization_reports_created_at ON optimization_reports(created_at);

-- =====================================================
-- 11. SİSTEM AYARLARI TABLOSU
-- Genel sistem ayarları
-- =====================================================
CREATE TABLE system_settings (
    id BIGSERIAL PRIMARY KEY,
    setting_key VARCHAR(100) NOT NULL UNIQUE,
    setting_value TEXT,
    setting_type VARCHAR(50) DEFAULT 'string', -- string, number, boolean, json
    description TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_by VARCHAR(100)
);

-- Varsayılan ayarlar
INSERT INTO system_settings (setting_key, setting_value, setting_type, description) VALUES
('default_tolerance_min', '5', 'number', 'Varsayılan minimum tolerans yüzdesi'),
('default_tolerance_max', '10', 'number', 'Varsayılan maksimum tolerans yüzdesi'),
('optimization_algorithm', 'minimize_waste', 'string', 'Kullanılacak optimizasyon algoritması');

-- =====================================================
-- TRİGGER FONKSİYONLARI
-- Otomatik timestamp güncelleme ve loglama
-- =====================================================

-- Updated_at otomatik güncelleme fonksiyonu
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Updated_at trigger'larını ekle
CREATE TRIGGER update_products_updated_at BEFORE UPDATE ON products
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_customers_updated_at BEFORE UPDATE ON customers
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_orders_updated_at BEFORE UPDATE ON orders
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_order_items_updated_at BEFORE UPDATE ON order_items
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_cutting_plans_updated_at BEFORE UPDATE ON cutting_plans
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_stock_updated_at BEFORE UPDATE ON stock
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Kesim planı loglama trigger fonksiyonu
CREATE OR REPLACE FUNCTION log_cutting_plan_changes()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        INSERT INTO cutting_plan_logs (cutting_plan_id, log_type, log_message, new_data)
        VALUES (NEW.id, 'create', 'Kesim planı oluşturuldu', row_to_json(NEW));
        RETURN NEW;
    ELSIF TG_OP = 'UPDATE' THEN
        INSERT INTO cutting_plan_logs (cutting_plan_id, log_type, log_message, old_data, new_data)
        VALUES (NEW.id, 'update', 'Kesim planı güncellendi', row_to_json(OLD), row_to_json(NEW));
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        INSERT INTO cutting_plan_logs (cutting_plan_id, log_type, log_message, old_data)
        VALUES (OLD.id, 'delete', 'Kesim planı silindi', row_to_json(OLD));
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

-- Kesim planı loglama trigger
CREATE TRIGGER cutting_plan_log_trigger
    AFTER INSERT OR UPDATE OR DELETE ON cutting_plans
    FOR EACH ROW EXECUTE FUNCTION log_cutting_plan_changes();

-- =====================================================
-- VIEW'LER (Görünümler)
-- Sık kullanılan sorgular için görünümler
-- =====================================================

-- Sipariş detay görünümü (siparişler ve kalemleri)
CREATE OR REPLACE VIEW v_order_details AS
SELECT 
    o.id AS order_id,
    o.order_ref_code,
    o.order_date,
    o.delivery_date,
    o.order_no,
    o.tolerance_min,
    o.tolerance_max,
    o.status AS order_status,
    c.customer_code,
    c.customer_name,
    oi.id AS order_item_id,
    oi.product_id,
    p.stock_code,
    p.stock_name,
    oi.product_name AS order_product_name,
    oi.quantity,
    oi.original_quantity,
    oi.status AS item_status,
    o.uploaded_at
FROM orders o
INNER JOIN customers c ON o.customer_id = c.id
LEFT JOIN order_items oi ON o.id = oi.order_id
LEFT JOIN products p ON oi.product_id = p.id;

-- Optimizasyon özet görünümü
CREATE OR REPLACE VIEW v_optimization_summary AS
SELECT 
    os.id AS session_id,
    os.session_name,
    os.status AS session_status,
    os.started_at,
    os.completed_at,
    COUNT(DISTINCT cp.id) AS total_cutting_plans,
    COUNT(DISTINCT cpi.id) AS total_cutting_items,
    COALESCE(SUM(cp.waste_percentage), 0) AS total_waste_percentage,
    COALESCE(SUM(cp.waste_area), 0) AS total_waste_area,
    COALESCE(SUM(cp.total_area), 0) AS total_area,
    COALESCE(SUM(cp.used_area), 0) AS total_used_area
FROM optimization_sessions os
LEFT JOIN cutting_plans cp ON os.id = cp.optimization_session_id
LEFT JOIN cutting_plan_items cpi ON cp.id = cpi.cutting_plan_id
GROUP BY os.id, os.session_name, os.status, os.started_at, os.completed_at;

-- =====================================================
-- ÖRNEK VERİLER (Opsiyonel - Test için)
-- =====================================================

-- Örnek müşteri ekleme (Test için)
-- INSERT INTO customers (customer_code, customer_name) VALUES
-- ('120.01.38013', 'TAMLAS OTO LASTİK MALZ.SAN.TİC.LTD.ŞTİ.'),
-- ('120.01.21001', 'FLEKSİT BÜRO MOBİLYALARI SAN.TİC.A.Ş.');

-- =====================================================
-- YETKİLER (GRANT) - Kullanıcı ihtiyacına göre düzenlenebilir
-- =====================================================
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO your_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO your_user;

-- =====================================================
-- ŞEMA TAMAMLANDI
-- =====================================================

