-- =====================================================
-- 3D CUTTING STOCK MIGRATION
-- Height ve Volume desteği ekleme
-- =====================================================

-- 1. cutting_plans tablosuna height ve volume kolonları ekle
ALTER TABLE cutting_plans 
ADD COLUMN IF NOT EXISTS source_height DECIMAL(10, 2),
ADD COLUMN IF NOT EXISTS waste_volume DECIMAL(10, 2) DEFAULT 0,
ADD COLUMN IF NOT EXISTS total_volume DECIMAL(10, 2),
ADD COLUMN IF NOT EXISTS used_volume DECIMAL(10, 2) DEFAULT 0;

-- waste_area ve total_area zaten var, bunları koruyoruz (geriye dönük uyumluluk için)
-- Ama artık volume (hacim) de kullanacağız

-- 2. cutting_plan_items tablosuna height ve z pozisyonu ekle
ALTER TABLE cutting_plan_items 
ADD COLUMN IF NOT EXISTS position_z DECIMAL(10, 2) DEFAULT 0,
ADD COLUMN IF NOT EXISTS cut_height DECIMAL(10, 2);

-- Eğer cut_height NULL ise, ürünün orijinal height'ını kullanacağız
-- Ama şimdilik NULL olabilir (mevcut veriler için)

-- 3. Index ekle (performance için)
CREATE INDEX IF NOT EXISTS idx_cutting_plans_source_height ON cutting_plans(source_height);
CREATE INDEX IF NOT EXISTS idx_cutting_plan_items_position_z ON cutting_plan_items(position_z);

-- 4. Mevcut veriler için default değerler (opsiyonel)
-- Eğer mevcut kayıtlar varsa, height bilgisi yoksa NULL kalacak
-- Bu normal, çünkü 3D kesim yeni bir özellik

COMMENT ON COLUMN cutting_plans.source_height IS 'Kaynak blok yüksekliği (3D kesim için)';
COMMENT ON COLUMN cutting_plans.waste_volume IS 'Fire hacmi (width x length x height)';
COMMENT ON COLUMN cutting_plans.total_volume IS 'Toplam hacim';
COMMENT ON COLUMN cutting_plans.used_volume IS 'Kullanılan hacim';
COMMENT ON COLUMN cutting_plan_items.position_z IS 'Z pozisyonu (3D kesim için)';
COMMENT ON COLUMN cutting_plan_items.cut_height IS 'Kesilecek yükseklik';

