-- =====================================================
-- Excel Yükleme Geçmişi Tablosu
-- Yüklenen Excel dosyalarını takip etmek için
-- =====================================================

CREATE TABLE IF NOT EXISTS excel_uploads (
    id BIGSERIAL PRIMARY KEY,
    upload_type VARCHAR(50) NOT NULL, -- 'stock' veya 'orders'
    file_name VARCHAR(255) NOT NULL,
    file_size BIGINT, -- Dosya boyutu (bytes)
    uploaded_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    records_count INTEGER DEFAULT 0, -- Kaç kayıt yüklendi
    status VARCHAR(50) DEFAULT 'completed', -- completed, failed, partial
    error_message TEXT, -- Hata varsa
    metadata JSONB, -- Ek bilgiler (tolerance_min, tolerance_max, format_type vb.)
    UNIQUE(upload_type, file_name, uploaded_at) -- Aynı dosya aynı anda 2 kez yüklenemez
);

CREATE INDEX idx_excel_uploads_type ON excel_uploads(upload_type);
CREATE INDEX idx_excel_uploads_uploaded_at ON excel_uploads(uploaded_at DESC);
CREATE INDEX idx_excel_uploads_uploaded_by ON excel_uploads(uploaded_by);

-- Stock tablosuna upload_id ekle
ALTER TABLE stock 
ADD COLUMN IF NOT EXISTS excel_upload_id BIGINT REFERENCES excel_uploads(id) ON DELETE SET NULL;

CREATE INDEX IF NOT EXISTS idx_stock_excel_upload_id ON stock(excel_upload_id);

-- Orders tablosuna upload_id ekle
ALTER TABLE orders 
ADD COLUMN IF NOT EXISTS excel_upload_id BIGINT REFERENCES excel_uploads(id) ON DELETE SET NULL;

CREATE INDEX IF NOT EXISTS idx_orders_excel_upload_id ON orders(excel_upload_id);

-- View: Yüklenen Excel özeti
CREATE OR REPLACE VIEW v_excel_uploads_summary AS
SELECT 
    eu.id,
    eu.upload_type,
    eu.file_name,
    eu.uploaded_at,
    eu.records_count,
    eu.status,
    u.name as uploaded_by_name,
    u.email as uploaded_by_email,
    CASE 
        WHEN eu.upload_type = 'stock' THEN 
            (SELECT COUNT(*) FROM stock WHERE excel_upload_id = eu.id)
        WHEN eu.upload_type = 'orders' THEN 
            (SELECT COUNT(*) FROM orders WHERE excel_upload_id = eu.id)
        ELSE 0
    END as current_records_count
FROM excel_uploads eu
LEFT JOIN users u ON eu.uploaded_by = u.id
ORDER BY eu.uploaded_at DESC;

