# 📋 Projedeki Loglar - Konumlar

## 🔍 Log Türleri ve Konumları

### 1. ✅ Veritabanı Logları (PostgreSQL)

#### A. `error_logs` Tablosu
**Konum:** PostgreSQL veritabanı  
**Tablo:** `error_logs`  
**Ne tutar:** Veritabanı fonksiyonlarından ve trigger'lardan gelen hatalar

**Kolonlar:**
- `id` - Log ID
- `error_type` - Hata tipi
- `error_message` - Hata mesajı
- `error_detail` - Hata detayı
- `table_name` - İlgili tablo
- `function_name` - İlgili fonksiyon
- `sql_state` - SQL state kodu
- `created_at` - Oluşturulma zamanı

**Nasıl Görüntülenir:**
```sql
-- pgAdmin'de veya psql'de:
SELECT * FROM error_logs 
ORDER BY created_at DESC 
LIMIT 100;
```

**Veya:**
```sql
-- Son 24 saatteki hatalar
SELECT * FROM error_logs 
WHERE created_at > NOW() - INTERVAL '24 hours'
ORDER BY created_at DESC;
```

#### B. `cutting_plan_logs` Tablosu
**Konum:** PostgreSQL veritabanı  
**Tablo:** `cutting_plan_logs`  
**Ne tutar:** Kesim planlarındaki değişiklikler (create, update, delete)

**Kolonlar:**
- `id` - Log ID
- `cutting_plan_id` - Kesim planı ID
- `log_type` - Log tipi (create, update, delete)
- `log_message` - Log mesajı
- `old_data` - Eski veri (JSONB)
- `new_data` - Yeni veri (JSONB)
- `created_at` - Oluşturulma zamanı
- `created_by` - Kim tarafından yapıldı

**Nasıl Görüntülenir:**
```sql
-- Tüm loglar
SELECT * FROM cutting_plan_logs 
ORDER BY created_at DESC 
LIMIT 100;
```

**Veya:**
```sql
-- Belirli bir kesim planının logları
SELECT * FROM cutting_plan_logs 
WHERE cutting_plan_id = 1
ORDER BY created_at DESC;
```

---

### 2. ✅ Backend Logları (Python/FastAPI)

#### A. Console/Terminal Çıktıları
**Konum:** Backend terminal penceresi (Backend API yazan pencere)  
**Ne tutar:** 
- Print statement'lar
- Exception traceback'leri
- Optimizasyon durumları
- Excel yükleme bilgileri

**Örnekler:**
- `print("✅ Siparişler başarıyla yüklendi")`
- `print(f"⚠️ CP-SAT hatası: {e}")`
- `print(f"Optimizasyon hatası: {e}")`

**Nasıl Görüntülenir:**
- Backend penceresine bakın (Backend API yazan pencere)
- Terminal'de çıktılar görünür

#### B. FastAPI Logları
**Konum:** Backend terminal çıktısı  
**Ne tutar:**
- HTTP request/response logları
- API endpoint çağrıları
- Status kodları

**Örnek:**
```
INFO:     127.0.0.1:60761 - "GET /api/dashboard/stats HTTP/1.1" 200 OK
INFO:     127.0.0.1:60768 - "POST /api/orders/upload HTTP/1.1" 500 Internal Server Error
```

---

### 3. ✅ Frontend Logları (React)

#### A. Browser Console
**Konum:** Tarayıcı Developer Tools (F12)  
**Ne tutar:**
- JavaScript hataları
- API çağrıları
- React hataları
- Console.log() çıktıları

**Nasıl Görüntülenir:**
1. Tarayıcıda **F12** tuşuna basın
2. **Console** sekmesine gidin
3. Hataları ve logları görün

#### B. Network Tab
**Konum:** Tarayıcı Developer Tools (F12) > Network  
**Ne tutar:**
- API istekleri
- Response'lar
- Hata kodları

**Nasıl Görüntülenir:**
1. Tarayıcıda **F12** tuşuna basın
2. **Network** sekmesine gidin
3. API çağrılarını görün

---

## 📊 Log Görüntüleme Araçları

### 1. Veritabanı Logları İçin

#### A. pgAdmin (Görsel)
1. pgAdmin'i açın
2. `sponge_optimization` veritabanına bağlanın
3. Query Tool'u açın
4. SQL sorgusu çalıştırın:

```sql
-- Error logs
SELECT * FROM error_logs ORDER BY created_at DESC LIMIT 50;

-- Cutting plan logs
SELECT * FROM cutting_plan_logs ORDER BY created_at DESC LIMIT 50;
```

#### B. psql (Komut satırı)
```bash
psql -U postgres -d sponge_optimization

-- Sonra sorguyu çalıştırın:
SELECT * FROM error_logs ORDER BY created_at DESC LIMIT 50;
```

#### C. Python Scripti (Önerilen)
Bir Python scripti ile logları görüntüleyebilirsiniz (oluşturulabilir)

---

### 2. Backend Logları İçin

**Konum:** Backend terminal penceresi  
- Backend'i başlattığınız pencereye bakın
- Tüm print() çıktıları orada görünür

---

### 3. Frontend Logları İçin

**Konum:** Tarayıcı Developer Tools  
1. Tarayıcıda uygulamayı açın (http://localhost:3000)
2. **F12** tuşuna basın
3. **Console** ve **Network** sekmelerine bakın

---

## 🔍 Önemli Log Kaynakları

### ✅ Veritabanı Logları
- `error_logs` - Veritabanı hataları
- `cutting_plan_logs` - Kesim planı değişiklikleri

### ✅ Backend Logları
- Terminal çıktıları (print statements)
- FastAPI request logs
- Exception traceback'leri

### ✅ Frontend Logları
- Browser console
- Network tab (API çağrıları)

---

## 💡 Log Görüntüleme Scripti

Bir Python scripti oluşturulabilir ki logları kolayca görüntüleyebilesiniz!

**İster misiniz?** 🔧

---

## 📝 Özet

1. **Veritabanı Logları:** pgAdmin veya psql ile `error_logs` ve `cutting_plan_logs` tabloları
2. **Backend Logları:** Backend terminal penceresi
3. **Frontend Logları:** Tarayıcı Developer Tools (F12)

