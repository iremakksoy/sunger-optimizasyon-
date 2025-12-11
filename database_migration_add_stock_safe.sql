-- =====================================================
-- VERİTABANI MİGRASYON: STOCK TABLOSU EKLEME (GÜVENLİ VERSİYON)
-- Mevcut veritabanına STOCK tablosunu ve ilişkili değişiklikleri ekler
-- =====================================================

-- =====================================================
-- 1. STOK TABLOSU OLUŞTURMA
-- =====================================================
CREATE TABLE IF NOT EXISTS stock (
    id BIGSERIAL PRIMARY KEY,
    stock_code VARCHAR(100) UNIQUE,
    product_id BIGINT REFERENCES products(id) ON DELETE SET NULL,
    stock_type VARCHAR(50) NOT NULL DEFAULT 'original',
    width DECIMAL(10, 2) NOT NULL,
    length DECIMAL(10, 2) NOT NULL,
    height DECIMAL(10, 2) NOT NULL DEFAULT 0,
    source_cutting_plan_id BIGINT,
    source_stock_id BIGINT,
    status VARCHAR(50) DEFAULT 'available',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CHECK (stock_type IN ('original', 'remainder')),
    CHECK (status IN ('available', 'reserved', 'used', 'discarded'))
);

-- Self-reference için foreign key ekle (sadece yoksa)
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'fk_stock_source_cutting_plan'
    ) THEN
        ALTER TABLE stock 
        ADD CONSTRAINT fk_stock_source_cutting_plan 
        FOREIGN KEY (source_cutting_plan_id) 
        REFERENCES cutting_plans(id) ON DELETE SET NULL;
    END IF;
    
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'fk_stock_source_stock'
    ) THEN
        ALTER TABLE stock 
        ADD CONSTRAINT fk_stock_source_stock 
        FOREIGN KEY (source_stock_id) 
        REFERENCES stock(id) ON DELETE SET NULL;
    END IF;
END $$;

-- Stok için indeksler
CREATE INDEX IF NOT EXISTS idx_stock_stock_code ON stock(stock_code);
CREATE INDEX IF NOT EXISTS idx_stock_product_id ON stock(product_id);
CREATE INDEX IF NOT EXISTS idx_stock_stock_type ON stock(stock_type);
CREATE INDEX IF NOT EXISTS idx_stock_status ON stock(status);
CREATE INDEX IF NOT EXISTS idx_stock_source_cutting_plan_id ON stock(source_cutting_plan_id);
CREATE INDEX IF NOT EXISTS idx_stock_source_stock_id ON stock(source_stock_id);

-- Partial index (WHERE koşulu ile)
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_indexes 
        WHERE indexname = 'idx_stock_available'
    ) THEN
        CREATE INDEX idx_stock_available ON stock(status, stock_type) 
        WHERE status = 'available';
    END IF;
END $$;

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

-- Foreign key ekle (sadece yoksa)
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'fk_cutting_plans_source_stock'
    ) THEN
        ALTER TABLE cutting_plans 
        ADD CONSTRAINT fk_cutting_plans_source_stock 
        FOREIGN KEY (source_stock_id) 
        REFERENCES stock(id) ON DELETE SET NULL;
    END IF;
END $$;

-- İndeks ekle
CREATE INDEX IF NOT EXISTS idx_cutting_plans_source_stock_id ON cutting_plans(source_stock_id);

-- =====================================================
-- 4. STOCK TABLOSU İÇİN TRIGGER EKLEME
-- =====================================================
DROP TRIGGER IF EXISTS update_stock_updated_at ON stock;
CREATE TRIGGER update_stock_updated_at 
    BEFORE UPDATE ON stock
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- =====================================================
-- MİGRASYON TAMAMLANDI
-- =====================================================

