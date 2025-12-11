-- =====================================================
-- Fire Blok Formatı Migration: REMAINDER -> LEFT
-- LEFT-YYYYMMDD-NNN formatına geçiş
-- =====================================================

-- Mevcut REMAINDER kodlarını LEFT formatına çevir (opsiyonel)
-- UPDATE stock 
-- SET stock_code = REPLACE(stock_code, 'REMAINDER-', 'LEFT-')
-- WHERE stock_code LIKE 'REMAINDER-%';

-- Yeni LEFT formatı için fonksiyon oluştur
CREATE OR REPLACE FUNCTION generate_left_stock_code()
RETURNS VARCHAR(100) AS $$
DECLARE
    new_code VARCHAR(100);
    date_part VARCHAR(8);
    seq_part INTEGER;
BEGIN
    date_part := TO_CHAR(CURRENT_DATE, 'YYYYMMDD');
    
    -- Bugün oluşturulan LEFT kodlu stok sayısını bul
    SELECT COALESCE(MAX(CAST(SUBSTRING(stock_code FROM 14 FOR 3) AS INTEGER)), 0) + 1
    INTO seq_part
    FROM stock
    WHERE stock_code LIKE 'LEFT-' || date_part || '-%';
    
    -- Eğer bugün hiç LEFT kodu yoksa, tüm LEFT kodlarına bak
    IF seq_part IS NULL OR seq_part = 1 THEN
        SELECT COALESCE(MAX(CAST(SUBSTRING(stock_code FROM 14 FOR 3) AS INTEGER)), 0) + 1
        INTO seq_part
        FROM stock
        WHERE stock_code LIKE 'LEFT-%';
    END IF;
    
    -- LEFT-YYYYMMDD-NNN formatı (NNN: 001-999)
    new_code := 'LEFT-' || date_part || '-' || LPAD(seq_part::TEXT, 3, '0');
    
    RETURN new_code;
END;
$$ LANGUAGE plpgsql;

-- Eski generate_remainder_stock_code fonksiyonunu LEFT formatına yönlendir
-- (Geriye dönük uyumluluk için)
CREATE OR REPLACE FUNCTION generate_remainder_stock_code()
RETURNS VARCHAR(100) AS $$
BEGIN
    RETURN generate_left_stock_code();
END;
$$ LANGUAGE plpgsql;

