-- =====================================================
-- VERİTABANI MİGRASYON: STOCK TABLOSU EKLEME
-- Mevcut veritabanına STOCK tablosunu ve ilişkili değişiklikleri ekler
-- =====================================================

-- =====================================================
-- 1. STOK TABLOSU OLUŞTURMA
-- =====================================================
CREATE TABLE IF NOT EXISTS stock (
    id BIGSERIAL PRIMARY KEY,
    stock_code VARCHAR(100) UNIQUE, -- Stok kodu (kesimden kalan parçalar için otomatik oluşturulur: REMAINDER-YYYYMMDD-XXXXX)
    product_id BIGINT REFERENCES products(id) ON DELETE SET NULL, -- Orijinal ürün referansı (ham blok ise)
    stock_type VARCHAR(50) NOT NULL DEFAULT 'original', -- 'original' (ham blok) veya 'remainder' (kesimden kalan)
    width DECIMAL(10, 2) NOT NULL, -- Genişlik (En)
    length DECIMAL(10, 2) NOT NULL, -- Uzunluk (Boy)
    height DECIMAL(10, 2) NOT NULL DEFAULT 0, -- Yükseklik
    source_cutting_plan_id BIGINT, -- Hangi kesim planından kaldı (remainder ise) - önce tablo oluşacak
    source_stock_id BIGINT, -- Hangi stoktan kesildi (remainder ise) - self-reference
    status VARCHAR(50) DEFAULT 'available', -- 'available', 'reserved', 'used', 'discarded'
    notes TEXT, -- Notlar
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CHECK (stock_type IN ('original', 'remainder')),
    CHECK (status IN ('available', 'reserved', 'used', 'discarded'))
);

-- Self-reference için foreign key ekle (tablo oluşturulduktan sonra)
ALTER TABLE stock 
    ADD CONSTRAINT fk_stock_source_cutting_plan 
    FOREIGN KEY (source_cutting_plan_id) 
    REFERENCES cutting_plans(id) ON DELETE SET NULL;

ALTER TABLE stock 
    ADD CONSTRAINT fk_stock_source_stock 
    FOREIGN KEY (source_stock_id) 
    REFERENCES stock(id) ON DELETE SET NULL;

-- Stok için indeksler
CREATE INDEX IF NOT EXISTS idx_stock_stock_code ON stock(stock_code);
CREATE INDEX IF NOT EXISTS idx_stock_product_id ON stock(product_id);
CREATE INDEX IF NOT EXISTS idx_stock_stock_type ON stock(stock_type);
CREATE INDEX IF NOT EXISTS idx_stock_status ON stock(status);
CREATE INDEX IF NOT EXISTS idx_stock_source_cutting_plan_id ON stock(source_cutting_plan_id);
CREATE INDEX IF NOT EXISTS idx_stock_source_stock_id ON stock(source_stock_id);
CREATE INDEX IF NOT EXISTS idx_stock_available ON stock(status, stock_type) WHERE status = 'available';

-- =====================================================
-- 2. STOK KODU OTOMATİK OLUŞTURMA FONKSİYONU
-- =====================================================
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
-- 3. CUTTING_PLANS TABLOSUNA source_stock_id EKLEME
-- =====================================================
ALTER TABLE cutting_plans 
    ADD COLUMN IF NOT EXISTS source_stock_id BIGINT;

-- Foreign key ekle
ALTER TABLE cutting_plans 
    ADD CONSTRAINT fk_cutting_plans_source_stock 
    FOREIGN KEY (source_stock_id) 
    REFERENCES stock(id) ON DELETE SET NULL;

-- İndeks ekle
CREATE INDEX IF NOT EXISTS idx_cutting_plans_source_stock_id ON cutting_plans(source_stock_id);

-- =====================================================
-- 4. STOCK TABLOSU İÇİN TRIGGER EKLEME
-- =====================================================
CREATE TRIGGER update_stock_updated_at 
    BEFORE UPDATE ON stock
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- =====================================================
-- 5. MEVCUT PRODUCTS.BLOCK_QUANTITY VERİLERİNİ STOCK TABLOSUNA AKTARMA
-- (Opsiyonel - Eğer mevcut block_quantity verileri varsa)
-- =====================================================
-- Bu script, mevcut products tablosundaki block_quantity > 0 olan 
-- kayıtları stock tablosuna aktarır (original tipinde)

INSERT INTO stock (
    product_id,
    stock_code,
    stock_type,
    width,
    length,
    height,
    status,
    created_at
)
SELECT 
    p.id,
    p.stock_code || '-STOCK-' || ROW_NUMBER() OVER (PARTITION BY p.id ORDER BY p.id),
    'original',
    COALESCE(p.width, 0),
    COALESCE(p.length, 0),
    COALESCE(p.height, 0),
    'available',
    CURRENT_TIMESTAMP
FROM products p
WHERE p.block_quantity > 0
    AND NOT EXISTS (
        SELECT 1 FROM stock s 
        WHERE s.product_id = p.id 
        AND s.stock_type = 'original'
    )
ON CONFLICT DO NOTHING;

-- =====================================================
-- MİGRASYON TAMAMLANDI
-- =====================================================

