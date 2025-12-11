-- =====================================================
-- VERİTABANI ERROR HANDLING MİGRATİON
-- Trigger fonksiyonlarına ve stored procedure'lara
-- error handling eklenmesi
-- =====================================================

-- =====================================================
-- 1. generate_remainder_stock_code() - Error Handling Ekleme
-- =====================================================
CREATE OR REPLACE FUNCTION generate_remainder_stock_code()
RETURNS VARCHAR(100) AS $$
DECLARE
    new_code VARCHAR(100);
    date_part VARCHAR(8);
    seq_part INTEGER;
    error_msg TEXT;
BEGIN
    BEGIN
        date_part := TO_CHAR(CURRENT_DATE, 'YYYYMMDD');
        
        -- Bugün oluşturulan remainder sayısını bul
        SELECT COALESCE(MAX(CAST(SUBSTRING(stock_code FROM 18) AS INTEGER)), 0) + 1
        INTO seq_part
        FROM stock
        WHERE stock_code LIKE 'REMAINDER-' || date_part || '-%';
        
        new_code := 'REMAINDER-' || date_part || '-' || LPAD(seq_part::TEXT, 5, '0');
        
        RETURN new_code;
        
    EXCEPTION
        WHEN OTHERS THEN
            error_msg := 'Stok kodu oluşturma hatası: ' || SQLERRM;
            RAISE EXCEPTION '%', error_msg;
    END;
END;
$$ LANGUAGE plpgsql;

-- =====================================================
-- 2. log_cutting_plan_changes() - Error Handling Ekleme
-- =====================================================
CREATE OR REPLACE FUNCTION log_cutting_plan_changes()
RETURNS TRIGGER AS $$
DECLARE
    error_msg TEXT;
BEGIN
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
        
    EXCEPTION
        WHEN foreign_key_violation THEN
            -- Log tablosu yoksa veya ilişki hatası varsa sessizce geç
            RAISE WARNING 'Kesim planı loglama hatası (foreign key): %', SQLERRM;
            IF TG_OP = 'INSERT' OR TG_OP = 'UPDATE' THEN
                RETURN NEW;
            ELSE
                RETURN OLD;
            END IF;
        WHEN OTHERS THEN
            -- Diğer hatalarda uyarı ver ama işlemi durdurma
            RAISE WARNING 'Kesim planı loglama hatası: %', SQLERRM;
            IF TG_OP = 'INSERT' OR TG_OP = 'UPDATE' THEN
                RETURN NEW;
            ELSE
                RETURN OLD;
            END IF;
    END;
END;
$$ LANGUAGE plpgsql;

-- =====================================================
-- 3. update_updated_at_column() - Error Handling Ekleme
-- =====================================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    BEGIN
        NEW.updated_at = CURRENT_TIMESTAMP;
        RETURN NEW;
    EXCEPTION
        WHEN OTHERS THEN
            -- updated_at kolonu yoksa veya hata olursa sessizce geç
            RAISE WARNING 'updated_at güncelleme hatası: %', SQLERRM;
            RETURN NEW;
    END;
END;
$$ LANGUAGE plpgsql;

-- =====================================================
-- 4. YENİ: Stok Silme Kontrolü Fonksiyonu (Error Handling ile)
-- =====================================================
CREATE OR REPLACE FUNCTION check_stock_before_delete()
RETURNS TRIGGER AS $$
DECLARE
    usage_count INTEGER;
    error_msg TEXT;
BEGIN
    BEGIN
        -- Stok kullanılmış mı kontrol et
        SELECT COUNT(*) INTO usage_count
        FROM cutting_plans
        WHERE source_stock_id = OLD.id;
        
        IF usage_count > 0 THEN
            error_msg := format('Bu stok %s kesim planında kullanılıyor. Silinemez!', usage_count);
            RAISE EXCEPTION '%', error_msg;
        END IF;
        
        RETURN OLD;
        
    EXCEPTION
        WHEN OTHERS THEN
            RAISE EXCEPTION 'Stok silme kontrolü hatası: %', SQLERRM;
    END;
END;
$$ LANGUAGE plpgsql;

-- Trigger ekle
DROP TRIGGER IF EXISTS check_stock_delete ON stock;
CREATE TRIGGER check_stock_delete
    BEFORE DELETE ON stock
    FOR EACH ROW
    EXECUTE FUNCTION check_stock_before_delete();

-- =====================================================
-- 5. YENİ: Sipariş Kalemi Validasyon Fonksiyonu (Error Handling ile)
-- =====================================================
CREATE OR REPLACE FUNCTION validate_order_item()
RETURNS TRIGGER AS $$
DECLARE
    product_exists BOOLEAN;
    error_msg TEXT;
BEGIN
    BEGIN
        -- Ürün var mı kontrol et
        SELECT EXISTS(SELECT 1 FROM products WHERE id = NEW.product_id)
        INTO product_exists;
        
        IF NOT product_exists THEN
            error_msg := format('Geçersiz ürün ID: %s. Ürün bulunamadı!', NEW.product_id);
            RAISE EXCEPTION '%', error_msg;
        END IF;
        
        -- Miktar kontrolü
        IF NEW.quantity <= 0 THEN
            error_msg := format('Geçersiz miktar: %s. Miktar 0''dan büyük olmalıdır!', NEW.quantity);
            RAISE EXCEPTION '%', error_msg;
        END IF;
        
        RETURN NEW;
        
    EXCEPTION
        WHEN unique_violation THEN
            error_msg := format('Bu ürün (ID: %s) bu siparişte zaten mevcut!', NEW.product_id);
            RAISE EXCEPTION '%', error_msg;
        WHEN foreign_key_violation THEN
            error_msg := 'Geçersiz sipariş veya ürün referansı!';
            RAISE EXCEPTION '%', error_msg;
        WHEN check_violation THEN
            error_msg := 'Miktar kontrolü başarısız! Miktar 0''dan büyük olmalıdır.';
            RAISE EXCEPTION '%', error_msg;
        WHEN OTHERS THEN
            RAISE EXCEPTION 'Sipariş kalemi validasyon hatası: %', SQLERRM;
    END;
END;
$$ LANGUAGE plpgsql;

-- Trigger ekle
DROP TRIGGER IF EXISTS validate_order_item_trigger ON order_items;
CREATE TRIGGER validate_order_item_trigger
    BEFORE INSERT OR UPDATE ON order_items
    FOR EACH ROW
    EXECUTE FUNCTION validate_order_item();

-- =====================================================
-- 6. YENİ: Stok Durumu Güncelleme Fonksiyonu (Error Handling ile)
-- =====================================================
CREATE OR REPLACE FUNCTION update_stock_status()
RETURNS TRIGGER AS $$
DECLARE
    error_msg TEXT;
BEGIN
    BEGIN
        -- Status geçerliliği kontrol et
        IF NEW.status NOT IN ('available', 'reserved', 'used', 'discarded') THEN
            error_msg := format('Geçersiz stok durumu: %s. Geçerli değerler: available, reserved, used, discarded', NEW.status);
            RAISE EXCEPTION '%', error_msg;
        END IF;
        
        -- Stock type geçerliliği kontrol et
        IF NEW.stock_type NOT IN ('original', 'remainder') THEN
            error_msg := format('Geçersiz stok tipi: %s. Geçerli değerler: original, remainder', NEW.stock_type);
            RAISE EXCEPTION '%', error_msg;
        END IF;
        
        RETURN NEW;
        
    EXCEPTION
        WHEN check_violation THEN
            RAISE EXCEPTION 'Stok durumu veya tipi kontrolü başarısız!';
        WHEN OTHERS THEN
            RAISE EXCEPTION 'Stok durumu güncelleme hatası: %', SQLERRM;
    END;
END;
$$ LANGUAGE plpgsql;

-- Trigger ekle (CHECK constraint'ler zaten var ama ek kontrol için)
DROP TRIGGER IF EXISTS update_stock_status_trigger ON stock;
CREATE TRIGGER update_stock_status_trigger
    BEFORE INSERT OR UPDATE ON stock
    FOR EACH ROW
    EXECUTE FUNCTION update_stock_status();

-- =====================================================
-- 7. YENİ: Optimizasyon Session Validasyon Fonksiyonu
-- =====================================================
CREATE OR REPLACE FUNCTION validate_optimization_session()
RETURNS TRIGGER AS $$
DECLARE
    order_count INTEGER;
    error_msg TEXT;
BEGIN
    BEGIN
        -- Session name kontrolü
        IF NEW.session_name IS NULL OR TRIM(NEW.session_name) = '' THEN
            error_msg := 'Session adı boş olamaz!';
            RAISE EXCEPTION '%', error_msg;
        END IF;
        
        -- Order IDs kontrolü
        IF NEW.order_ids IS NULL OR array_length(NEW.order_ids, 1) = 0 THEN
            error_msg := 'En az bir sipariş ID''si gerekli!';
            RAISE EXCEPTION '%', error_msg;
        END IF;
        
        -- Siparişlerin varlığını kontrol et
        SELECT COUNT(*) INTO order_count
        FROM orders
        WHERE id = ANY(NEW.order_ids);
        
        IF order_count != array_length(NEW.order_ids, 1) THEN
            error_msg := format('Bazı sipariş ID''leri bulunamadı! Beklenen: %s, Bulunan: %s', 
                               array_length(NEW.order_ids, 1), order_count);
            RAISE EXCEPTION '%', error_msg;
        END IF;
        
        RETURN NEW;
        
    EXCEPTION
        WHEN OTHERS THEN
            RAISE EXCEPTION 'Optimizasyon session validasyon hatası: %', SQLERRM;
    END;
END;
$$ LANGUAGE plpgsql;

-- Trigger ekle
DROP TRIGGER IF EXISTS validate_optimization_session_trigger ON optimization_sessions;
CREATE TRIGGER validate_optimization_session_trigger
    BEFORE INSERT OR UPDATE ON optimization_sessions
    FOR EACH ROW
    EXECUTE FUNCTION validate_optimization_session();

-- =====================================================
-- 8. YENİ: Hata Loglama Tablosu
-- =====================================================
CREATE TABLE IF NOT EXISTS error_logs (
    id BIGSERIAL PRIMARY KEY,
    error_type VARCHAR(100) NOT NULL,
    error_message TEXT NOT NULL,
    error_detail TEXT,
    table_name VARCHAR(100),
    function_name VARCHAR(100),
    sql_state VARCHAR(10),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_error_logs_created_at ON error_logs(created_at);
CREATE INDEX IF NOT EXISTS idx_error_logs_error_type ON error_logs(error_type);
CREATE INDEX IF NOT EXISTS idx_error_logs_table_name ON error_logs(table_name);

-- =====================================================
-- 9. YENİ: Genel Error Logging Fonksiyonu
-- =====================================================
CREATE OR REPLACE FUNCTION log_error(
    p_error_type VARCHAR(100),
    p_error_message TEXT,
    p_error_detail TEXT DEFAULT NULL,
    p_table_name VARCHAR(100) DEFAULT NULL,
    p_function_name VARCHAR(100) DEFAULT NULL,
    p_sql_state VARCHAR(10) DEFAULT NULL
)
RETURNS VOID AS $$
BEGIN
    BEGIN
        INSERT INTO error_logs (
            error_type,
            error_message,
            error_detail,
            table_name,
            function_name,
            sql_state,
            created_at
        ) VALUES (
            p_error_type,
            p_error_message,
            p_error_detail,
            p_table_name,
            p_function_name,
            p_sql_state,
            CURRENT_TIMESTAMP
        );
    EXCEPTION
        WHEN OTHERS THEN
            -- Error loglama hatası - sessizce geç (sonsuz döngüyü önle)
            RAISE WARNING 'Error loglama hatası: %', SQLERRM;
    END;
END;
$$ LANGUAGE plpgsql;

-- =====================================================
-- 10. Yorumlar Ekleme
-- =====================================================
COMMENT ON FUNCTION generate_remainder_stock_code() IS 'Kesimden kalan parçalar için otomatik stok kodu oluşturur. Error handling ile korumalıdır.';
COMMENT ON FUNCTION log_cutting_plan_changes() IS 'Kesim planı değişikliklerini loglar. Error handling ile korumalıdır.';
COMMENT ON FUNCTION update_updated_at_column() IS 'updated_at kolonunu otomatik günceller. Error handling ile korumalıdır.';
COMMENT ON FUNCTION check_stock_before_delete() IS 'Stok silinmeden önce kullanım kontrolü yapar. Error handling ile korumalıdır.';
COMMENT ON FUNCTION validate_order_item() IS 'Sipariş kalemi validasyonu yapar. Error handling ile korumalıdır.';
COMMENT ON FUNCTION update_stock_status() IS 'Stok durumu güncellemelerini validasyon eder. Error handling ile korumalıdır.';
COMMENT ON FUNCTION validate_optimization_session() IS 'Optimizasyon session validasyonu yapar. Error handling ile korumalıdır.';
COMMENT ON FUNCTION log_error(VARCHAR, TEXT, TEXT, VARCHAR, VARCHAR, VARCHAR) IS 'Genel error logging fonksiyonu. Hata kayıtlarını error_logs tablosuna yazar.';
COMMENT ON TABLE error_logs IS 'Sistem hatalarını loglayan tablo. Veritabanı fonksiyonları ve trigger''lardan gelen hataları saklar.';

-- =====================================================
-- MİGRATİON TAMAMLANDI
-- =====================================================

-- Kontrol sorguları
DO $$
BEGIN
    RAISE NOTICE '✅ Error handling migration başarıyla tamamlandı!';
    RAISE NOTICE '✅ Tüm trigger fonksiyonlarına EXCEPTION blokları eklendi';
    RAISE NOTICE '✅ Yeni validasyon fonksiyonları eklendi';
    RAISE NOTICE '✅ Error logging sistemi eklendi';
END $$;

