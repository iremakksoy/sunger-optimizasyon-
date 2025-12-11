-- =====================================================
-- ÖRNEK SORGULAR VE KULLANIM SENARYOLARI
-- =====================================================

-- =====================================================
-- 1. ÜRÜN KATALOĞUNU EXCEL'DEN YÜKLEME (Örnek)
-- =====================================================

-- Excel'den CSV'ye dönüştürüldükten sonra COPY komutu ile yükleme
-- Örnek CSV formatı:
-- logical_ref,drm,stock_code,stock_name,group_code,width,length,height,unit,dns,cut_type,color,durability,block_quantity,unit_m
-- 74649,Aktif,20162GRDZ_00000000000347,16 DNS SERT GRİ DÜZ BLOK 190x200x103,20162DZ,140,200,103,Adet,16,BLOK,GRİ,SERT,1,

-- COPY komutu (PostgreSQL)
-- COPY products (logical_ref, drm, stock_code, stock_name, group_code, width, length, height, unit, dns, cut_type, color, durability, block_quantity, unit_m)
-- FROM '/path/to/products.csv' DELIMITER ',' CSV HEADER;

-- =====================================================
-- 2. SİPARİŞ YÜKLEME İŞLEMİ (Test Sipariş Dökümü'nden)
-- =====================================================

-- Adım 1: Müşteriyi ekle veya güncelle
INSERT INTO customers (customer_code, customer_name)
VALUES 
    ('120.01.38013', 'TAMLAS OTO LASTİK MALZ.SAN.TİC.LTD.ŞTİ.'),
    ('120.01.21001', 'FLEKSİT BÜRO MOBİLYALARI SAN.TİC.A.Ş.')
ON CONFLICT (customer_code) 
DO UPDATE SET customer_name = EXCLUDED.customer_name;

-- Adım 2: Siparişi ekle
INSERT INTO orders (
    order_ref_code,
    order_date,
    delivery_date,
    order_no,
    customer_id,
    tolerance_min,
    tolerance_max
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

-- Adım 3: Sipariş kalemlerini ekle
-- Örnek: Ana Urun Kodu = '20141BYKN_00000000000083' için
INSERT INTO order_items (
    order_id,
    product_id,
    product_name,
    quantity,
    original_quantity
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
  AND p.stock_code = '20141BYKN_00000000000083'  -- Ana Urun Kodu ile eşleştirme
RETURNING id;

-- =====================================================
-- 3. TÜM SİPARİŞLERİ BİRDEN YÜKLEME (Fonksiyon)
-- =====================================================

CREATE OR REPLACE FUNCTION load_order_from_data(
    p_order_ref_code VARCHAR(100),
    p_order_date DATE,
    p_delivery_date DATE,
    p_order_no VARCHAR(50),
    p_customer_code VARCHAR(50),
    p_customer_name TEXT,
    p_product_stock_code VARCHAR(100),
    p_product_name TEXT,
    p_quantity INTEGER,
    p_tolerance_min DECIMAL(5,2) DEFAULT 5.00,
    p_tolerance_max DECIMAL(5,2) DEFAULT 10.00
)
RETURNS TABLE(order_id BIGINT, order_item_id BIGINT) AS $$
DECLARE
    v_customer_id BIGINT;
    v_order_id BIGINT;
    v_product_id BIGINT;
    v_order_item_id BIGINT;
BEGIN
    -- Müşteriyi ekle veya güncelle
    INSERT INTO customers (customer_code, customer_name)
    VALUES (p_customer_code, p_customer_name)
    ON CONFLICT (customer_code)
    DO UPDATE SET customer_name = EXCLUDED.customer_name
    RETURNING id INTO v_customer_id;
    
    IF v_customer_id IS NULL THEN
        SELECT id INTO v_customer_id FROM customers WHERE customer_code = p_customer_code;
    END IF;
    
    -- Siparişi ekle
    INSERT INTO orders (
        order_ref_code, order_date, delivery_date, order_no,
        customer_id, tolerance_min, tolerance_max
    )
    VALUES (
        p_order_ref_code, p_order_date, p_delivery_date, p_order_no,
        v_customer_id, p_tolerance_min, p_tolerance_max
    )
    ON CONFLICT DO NOTHING
    RETURNING id INTO v_order_id;
    
    IF v_order_id IS NULL THEN
        SELECT id INTO v_order_id FROM orders WHERE order_no = p_order_no;
    END IF;
    
    -- Ürünü bul
    SELECT id INTO v_product_id FROM products WHERE stock_code = p_product_stock_code;
    
    IF v_product_id IS NULL THEN
        RAISE EXCEPTION 'Ürün bulunamadı: %', p_product_stock_code;
    END IF;
    
    -- Sipariş kalemini ekle
    INSERT INTO order_items (
        order_id, product_id, product_name, quantity, original_quantity
    )
    VALUES (
        v_order_id, v_product_id, p_product_name, p_quantity, p_quantity
    )
    ON CONFLICT (order_id, product_id)
    DO UPDATE SET quantity = EXCLUDED.quantity
    RETURNING id INTO v_order_item_id;
    
    RETURN QUERY SELECT v_order_id, v_order_item_id;
END;
$$ LANGUAGE plpgsql;

-- Kullanım örneği:
-- SELECT * FROM load_order_from_data(
--     'REF001', 
--     '2025-10-01', 
--     '2025-10-16', 
--     '01100019',
--     '120.01.38013',
--     'TAMLAS OTO LASTİK MALZ.SAN.TİC.LTD.ŞTİ.',
--     '20141BYKN_00000000000083',
--     '14 DNS STANDART BEYAZ KONTUR44,15x119,8x0,7TMLS-10',
--     4,
--     5.00,
--     10.00
-- );

-- =====================================================
-- 4. OPTİMİZASYON SESSION'I OLUŞTURMA
-- =====================================================

CREATE OR REPLACE FUNCTION create_optimization_session(
    p_session_name VARCHAR(200),
    p_order_ids BIGINT[],
    p_optimization_type VARCHAR(50) DEFAULT 'minimize_waste',
    p_created_by VARCHAR(100) DEFAULT 'system'
)
RETURNS BIGINT AS $$
DECLARE
    v_session_id BIGINT;
BEGIN
    INSERT INTO optimization_sessions (
        session_name,
        order_ids,
        optimization_type,
        status,
        started_at,
        created_by
    )
    VALUES (
        p_session_name,
        p_order_ids,
        p_optimization_type,
        'pending',
        CURRENT_TIMESTAMP,
        p_created_by
    )
    RETURNING id INTO v_session_id;
    
    RETURN v_session_id;
END;
$$ LANGUAGE plpgsql;

-- Kullanım örneği:
-- SELECT create_optimization_session(
--     'Optimizasyon - 2025-10-01',
--     ARRAY[1, 2, 3],
--     'minimize_waste',
--     'admin'
-- );

-- =====================================================
-- 5. KESİM PLANI OLUŞTURMA
-- =====================================================

CREATE OR REPLACE FUNCTION create_cutting_plan(
    p_session_id BIGINT,
    p_plan_no VARCHAR(50),
    p_source_product_id BIGINT,
    p_source_width DECIMAL(10,2),
    p_source_length DECIMAL(10,2),
    p_waste_percentage DECIMAL(5,2),
    p_waste_area DECIMAL(10,2),
    p_total_area DECIMAL(10,2),
    p_used_area DECIMAL(10,2)
)
RETURNS BIGINT AS $$
DECLARE
    v_plan_id BIGINT;
BEGIN
    INSERT INTO cutting_plans (
        optimization_session_id,
        plan_no,
        source_product_id,
        source_width,
        source_length,
        waste_percentage,
        waste_area,
        total_area,
        used_area,
        status
    )
    VALUES (
        p_session_id,
        p_plan_no,
        p_source_product_id,
        p_source_width,
        p_source_length,
        p_waste_percentage,
        p_waste_area,
        p_total_area,
        p_used_area,
        'planned'
    )
    RETURNING id INTO v_plan_id;
    
    RETURN v_plan_id;
END;
$$ LANGUAGE plpgsql;

-- =====================================================
-- 6. KESİM PLANI KALEMİ EKLEME
-- =====================================================

CREATE OR REPLACE FUNCTION add_cutting_plan_item(
    p_cutting_plan_id BIGINT,
    p_order_item_id BIGINT,
    p_position_x DECIMAL(10,2),
    p_position_y DECIMAL(10,2),
    p_cut_width DECIMAL(10,2),
    p_cut_length DECIMAL(10,2),
    p_cut_quantity INTEGER,
    p_rotation INTEGER DEFAULT 0
)
RETURNS BIGINT AS $$
DECLARE
    v_item_id BIGINT;
BEGIN
    INSERT INTO cutting_plan_items (
        cutting_plan_id,
        order_item_id,
        position_x,
        position_y,
        cut_width,
        cut_length,
        cut_quantity,
        rotation
    )
    VALUES (
        p_cutting_plan_id,
        p_order_item_id,
        p_position_x,
        p_position_y,
        p_cut_width,
        p_cut_length,
        p_cut_quantity,
        p_rotation
    )
    RETURNING id INTO v_item_id;
    
    RETURN v_item_id;
END;
$$ LANGUAGE plpgsql;

-- =====================================================
-- 7. OPTİMİZASYON RAPORU OLUŞTURMA
-- =====================================================

CREATE OR REPLACE FUNCTION generate_optimization_report(p_session_id BIGINT)
RETURNS BIGINT AS $$
DECLARE
    v_report_id BIGINT;
    v_total_orders INTEGER;
    v_total_order_items INTEGER;
    v_total_quantity_ordered INTEGER;
    v_total_quantity_deliverable INTEGER;
    v_total_cutting_plans INTEGER;
    v_total_waste_percentage DECIMAL(5,2);
    v_total_waste_area DECIMAL(10,2);
    v_total_area DECIMAL(10,2);
    v_total_used_area DECIMAL(10,2);
    v_report_data JSONB;
BEGIN
    -- İstatistikleri hesapla
    SELECT 
        COUNT(DISTINCT o.id),
        COUNT(oi.id),
        SUM(oi.quantity),
        SUM(oi.quantity) + SUM(oi.quantity * o.tolerance_max / 100),
        COUNT(DISTINCT cp.id),
        AVG(cp.waste_percentage),
        SUM(cp.waste_area),
        SUM(cp.total_area),
        SUM(cp.used_area)
    INTO
        v_total_orders,
        v_total_order_items,
        v_total_quantity_ordered,
        v_total_quantity_deliverable,
        v_total_cutting_plans,
        v_total_waste_percentage,
        v_total_waste_area,
        v_total_area,
        v_total_used_area
    FROM optimization_sessions os
    JOIN orders o ON o.id = ANY(os.order_ids)
    LEFT JOIN order_items oi ON o.id = oi.order_id
    LEFT JOIN cutting_plans cp ON os.id = cp.optimization_session_id
    WHERE os.id = p_session_id;
    
    -- Rapor verisini oluştur
    SELECT jsonb_build_object(
        'summary', jsonb_build_object(
            'total_orders', v_total_orders,
            'total_order_items', v_total_order_items,
            'total_quantity_ordered', v_total_quantity_ordered,
            'total_quantity_deliverable', v_total_quantity_deliverable,
            'total_cutting_plans', v_total_cutting_plans,
            'total_waste_percentage', v_total_waste_percentage,
            'total_waste_area', v_total_waste_area,
            'total_area', v_total_area,
            'total_used_area', v_total_used_area
        ),
        'timestamp', CURRENT_TIMESTAMP,
        'session_id', p_session_id
    ) INTO v_report_data;
    
    -- Raporu kaydet
    INSERT INTO optimization_reports (
        optimization_session_id,
        total_orders,
        total_order_items,
        total_quantity_ordered,
        total_quantity_deliverable,
        total_cutting_plans,
        total_waste_percentage,
        total_waste_area,
        total_area,
        report_data
    )
    VALUES (
        p_session_id,
        v_total_orders,
        v_total_order_items,
        v_total_quantity_ordered,
        v_total_quantity_deliverable,
        v_total_cutting_plans,
        v_total_waste_percentage,
        v_total_waste_area,
        v_total_area,
        v_report_data
    )
    RETURNING id INTO v_report_id;
    
    RETURN v_report_id;
END;
$$ LANGUAGE plpgsql;

-- =====================================================
-- 8. SİPARİŞ DETAYLARINI GÖRÜNTÜLEME
-- =====================================================

-- View kullanarak (önerilen)
SELECT * FROM v_order_details
WHERE order_id = 1;

-- Manuel sorgu
SELECT 
    o.id AS order_id,
    o.order_ref_code,
    o.order_date,
    o.delivery_date,
    o.order_no,
    o.tolerance_min,
    o.tolerance_max,
    c.customer_code,
    c.customer_name,
    p.stock_code AS product_stock_code,
    p.stock_name AS product_stock_name,
    oi.product_name AS order_product_name,
    oi.quantity,
    oi.original_quantity,
    oi.status AS item_status,
    -- Tolerans hesaplamaları
    oi.quantity * (1 - o.tolerance_min / 100) AS min_deliverable,
    oi.quantity * (1 + o.tolerance_max / 100) AS max_deliverable
FROM orders o
INNER JOIN customers c ON o.customer_id = c.id
LEFT JOIN order_items oi ON o.id = oi.order_id
LEFT JOIN products p ON oi.product_id = p.id
WHERE o.id = 1;

-- =====================================================
-- 9. OPTİMİZASYON ÖZETİNİ GÖRÜNTÜLEME
-- =====================================================

-- View kullanarak
SELECT * FROM v_optimization_summary
WHERE session_id = 1;

-- =====================================================
-- 10. KESİM PLANI DETAYLARI
-- =====================================================

SELECT 
    cp.id AS plan_id,
    cp.plan_no,
    cp.source_width AS block_width,
    cp.source_length AS block_length,
    cp.waste_percentage,
    cp.waste_area,
    cp.used_area,
    cp.total_area,
    p.stock_code AS source_product_code,
    p.stock_name AS source_product_name,
    o.order_no,
    o.order_ref_code,
    c.customer_name,
    oi.product_name AS order_product_name,
    cpi.cut_width,
    cpi.cut_length,
    cpi.cut_quantity,
    cpi.position_x,
    cpi.position_y,
    cpi.rotation
FROM cutting_plans cp
LEFT JOIN products p ON cp.source_product_id = p.id
JOIN cutting_plan_items cpi ON cp.id = cpi.cutting_plan_id
JOIN order_items oi ON cpi.order_item_id = oi.id
JOIN orders o ON oi.order_id = o.id
JOIN customers c ON o.customer_id = c.id
WHERE cp.optimization_session_id = 1
ORDER BY cp.id, cpi.id;

-- =====================================================
-- 11. LOGLARI GÖRÜNTÜLEME
-- =====================================================

SELECT 
    cpl.id,
    cpl.log_type,
    cpl.log_message,
    cpl.old_data,
    cpl.new_data,
    cpl.created_at,
    cpl.created_by,
    cp.plan_no,
    os.session_name
FROM cutting_plan_logs cpl
JOIN cutting_plans cp ON cpl.cutting_plan_id = cp.id
JOIN optimization_sessions os ON cp.optimization_session_id = os.id
WHERE cp.optimization_session_id = 1
ORDER BY cpl.created_at DESC
LIMIT 100;

-- =====================================================
-- 12. FİRE İSTATİSTİKLERİ
-- =====================================================

SELECT 
    os.id AS session_id,
    os.session_name,
    COUNT(DISTINCT cp.id) AS total_plans,
    ROUND(AVG(cp.waste_percentage)::numeric, 2) AS avg_waste_percentage,
    ROUND(MIN(cp.waste_percentage)::numeric, 2) AS min_waste_percentage,
    ROUND(MAX(cp.waste_percentage)::numeric, 2) AS max_waste_percentage,
    ROUND(SUM(cp.waste_area)::numeric, 2) AS total_waste_area,
    ROUND(SUM(cp.total_area)::numeric, 2) AS total_area,
    ROUND((SUM(cp.waste_area) / NULLIF(SUM(cp.total_area), 0) * 100)::numeric, 2) AS overall_waste_percentage
FROM optimization_sessions os
LEFT JOIN cutting_plans cp ON os.id = cp.optimization_session_id
WHERE os.status = 'completed'
GROUP BY os.id, os.session_name
ORDER BY os.created_at DESC;

-- =====================================================
-- 13. SİPARİŞLERİN DURUMU
-- =====================================================

SELECT 
    o.id,
    o.order_no,
    o.order_ref_code,
    o.delivery_date,
    c.customer_name,
    o.status AS order_status,
    COUNT(oi.id) AS total_items,
    SUM(oi.quantity) AS total_quantity,
    COUNT(CASE WHEN oi.status = 'completed' THEN 1 END) AS completed_items,
    COUNT(CASE WHEN oi.status = 'cut' THEN 1 END) AS cut_items,
    COUNT(CASE WHEN oi.status = 'planned' THEN 1 END) AS planned_items,
    COUNT(CASE WHEN oi.status = 'pending' THEN 1 END) AS pending_items
FROM orders o
JOIN customers c ON o.customer_id = c.id
LEFT JOIN order_items oi ON o.id = oi.order_id
GROUP BY o.id, o.order_no, o.order_ref_code, o.delivery_date, c.customer_name, o.status
ORDER BY o.delivery_date, o.id;

-- =====================================================
-- 14. ÜRÜN KULLANIM İSTATİSTİKLERİ
-- =====================================================

SELECT 
    p.id,
    p.stock_code,
    p.stock_name,
    COUNT(DISTINCT cp.id) AS usage_count,
    SUM(cpi.cut_quantity) AS total_cut_quantity
FROM products p
JOIN cutting_plans cp ON p.id = cp.source_product_id
JOIN cutting_plan_items cpi ON cp.id = cpi.cutting_plan_id
GROUP BY p.id, p.stock_code, p.stock_name
ORDER BY usage_count DESC, total_cut_quantity DESC;

-- =====================================================
-- 15. TEMİZLİK FONKSİYONLARI (Test amaçlı)
-- =====================================================

-- Tüm verileri temizle (DİKKAT: Sadece test için!)
-- DELETE FROM cutting_plan_logs;
-- DELETE FROM cutting_plan_items;
-- DELETE FROM cutting_plans;
-- DELETE FROM optimization_reports;
-- DELETE FROM optimization_sessions;
-- DELETE FROM order_items;
-- DELETE FROM orders;
-- DELETE FROM customers;
-- DELETE FROM products;
-- ALTER SEQUENCE products_id_seq RESTART WITH 1;
-- ALTER SEQUENCE customers_id_seq RESTART WITH 1;
-- ALTER SEQUENCE orders_id_seq RESTART WITH 1;
-- ALTER SEQUENCE order_items_id_seq RESTART WITH 1;
-- ALTER SEQUENCE optimization_sessions_id_seq RESTART WITH 1;
-- ALTER SEQUENCE cutting_plans_id_seq RESTART WITH 1;
-- ALTER SEQUENCE cutting_plan_items_id_seq RESTART WITH 1;
-- ALTER SEQUENCE cutting_plan_logs_id_seq RESTART WITH 1;
-- ALTER SEQUENCE optimization_reports_id_seq RESTART WITH 1;

