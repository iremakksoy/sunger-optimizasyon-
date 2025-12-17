-- order_items tablosuna unit (birim) kolonu ekle
ALTER TABLE order_items 
ADD COLUMN IF NOT EXISTS unit VARCHAR(20) DEFAULT 'AD';

-- Birim kolonu için index ekle (opsiyonel, arama için)
CREATE INDEX IF NOT EXISTS idx_order_items_unit ON order_items(unit);

-- Mevcut kayıtlar için varsayılan değer 'AD' olarak ayarla
UPDATE order_items SET unit = 'AD' WHERE unit IS NULL;

