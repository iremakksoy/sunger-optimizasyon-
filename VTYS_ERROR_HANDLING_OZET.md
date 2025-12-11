# 🔍 Veritabanında (VTYS) Error Handling Durumu

## 📊 Mevcut Durum

### ❌ Veritabanında Error Handling YOK

#### 1. **Trigger Fonksiyonları**
- `generate_remainder_stock_code()` - EXCEPTION handling yok
- `log_cutting_plan_changes()` - EXCEPTION handling yok  
- `update_updated_at_column()` - EXCEPTION handling yok

#### 2. **Stored Procedure'lar**
- Hiç stored procedure yok

---

## ✅ Backend'de Error Handling VAR

### 1. **database.py**
```python
try:
    conn = psycopg2.connect(**DB_CONFIG)
    yield conn
    conn.commit()
except Exception as e:
    if conn:
        conn.rollback()
    raise e
```

### 2. **Router'larda**
```python
try:
    # İşlemler
    return result
except Exception as e:
    raise HTTPException(status_code=500, detail=str(e))
```

---

## 🎯 Öneri: Veritabanında Error Handling Ekleyelim

### 1. Trigger Fonksiyonlarına EXCEPTION Eklemek

**Örnek:**
```sql
CREATE OR REPLACE FUNCTION generate_remainder_stock_code()
RETURNS VARCHAR(100) AS $$
DECLARE
    new_code VARCHAR(100);
    date_part VARCHAR(8);
    seq_part INTEGER;
BEGIN
    date_part := TO_CHAR(CURRENT_DATE, 'YYYYMMDD');
    
    SELECT COALESCE(MAX(...), 0) + 1
    INTO seq_part
    FROM stock
    WHERE stock_code LIKE 'REMAINDER-' || date_part || '-%';
    
    new_code := 'REMAINDER-' || date_part || '-' || LPAD(seq_part::TEXT, 5, '0');
    
    RETURN new_code;
EXCEPTION
    WHEN OTHERS THEN
        RAISE EXCEPTION 'Stok kodu oluşturma hatası: %', SQLERRM;
END;
$$ LANGUAGE plpgsql;
```

### 2. Stored Procedure'lar Ekleme (Error Handling ile)

**Örnek:**
```sql
CREATE OR REPLACE FUNCTION create_order_with_items(...)
RETURNS INTEGER AS $$
DECLARE
    order_id INTEGER;
BEGIN
    BEGIN
        -- İşlemler
        RETURN order_id;
    EXCEPTION
        WHEN unique_violation THEN
            RAISE EXCEPTION 'Bu sipariş numarası zaten mevcut!';
        WHEN foreign_key_violation THEN
            RAISE EXCEPTION 'Geçersiz müşteri veya ürün referansı!';
        WHEN OTHERS THEN
            RAISE EXCEPTION 'Sipariş oluşturma hatası: %', SQLERRM;
    END;
END;
$$ LANGUAGE plpgsql;
```

---

## 📋 Yapılacaklar

1. ✅ Trigger fonksiyonlarına EXCEPTION blokları ekle
2. ✅ Stored procedure'lar oluştur (error handling ile)
3. ✅ Veritabanı constraint error'larını düzgün handle et
4. ✅ Detaylı hata mesajları

---

**Sonuç: Backend'de var, Veritabanında yok! Ekleyelim mi?**

