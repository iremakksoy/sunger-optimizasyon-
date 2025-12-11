# 🚀 LOGLARI GÖRÜNTÜLEME - HIZLI BAŞLANGIÇ

## 📋 Projedeki Loglar - 3 Ana Yer

### 1. ✅ Veritabanı Logları (PostgreSQL)

#### A. Error Logs (Hata Logları)
**Tablo:** `error_logs`  
**Ne tutar:** Veritabanı fonksiyonlarından gelen hatalar

**pgAdmin'de görüntüle:**
```sql
-- Son 50 error log
SELECT * FROM error_logs 
ORDER BY created_at DESC 
LIMIT 50;
```

**Python scripti ile:**
```bash
python log_goster.py
# Seçenek 1'i seçin
```

#### B. Cutting Plan Logs (Kesim Planı Logları)
**Tablo:** `cutting_plan_logs`  
**Ne tutar:** Kesim planındaki değişiklikler (create, update, delete)

**pgAdmin'de görüntüle:**
```sql
-- Son 50 cutting plan log
SELECT * FROM cutting_plan_logs 
ORDER BY created_at DESC 
LIMIT 50;
```

**Python scripti ile:**
```bash
python log_goster.py
# Seçenek 2'yi seçin
```

---

### 2. ✅ Backend Logları (Terminal)

**Konum:** Backend terminal penceresi  
**Ne tutar:** 
- Print çıktıları
- Exception traceback'leri
- API istek logları
- Optimizasyon durumları

**Nasıl görüntülenir:**
1. Backend'i çalıştırdığınız terminal penceresine bakın
2. Tüm loglar orada görünür

**Örnek çıktılar:**
```
INFO:     127.0.0.1:60761 - "GET /api/dashboard/stats HTTP/1.1" 200 OK
✅ Siparişler başarıyla yüklendi
⚠️ CP-SAT hatası: ...
Optimizasyon hatası: ...
```

---

### 3. ✅ Frontend Logları (Tarayıcı)

**Konum:** Tarayıcı Developer Tools (F12)  
**Ne tutar:**
- JavaScript hataları
- API çağrıları
- React hataları

**Nasıl görüntülenir:**
1. Tarayıcıda uygulamayı açın (http://localhost:3000)
2. **F12** tuşuna basın
3. **Console** sekmesine gidin → JavaScript hataları
4. **Network** sekmesine gidin → API çağrıları

---

## 🚀 En Kolay Yol: Python Scripti

```bash
python log_goster.py
```

**Menü:**
1. Error Logs (Veritabanı hataları)
2. Cutting Plan Logs (Kesim planı değişiklikleri)
3. Optimization Sessions (Son optimizasyonlar)
4. İstatistikler
5. Hepsini Göster

---

## 📊 Hızlı Sorgular (pgAdmin/psql)

### Error Logs
```sql
-- Son 24 saatteki hatalar
SELECT * FROM error_logs 
WHERE created_at > NOW() - INTERVAL '24 hours'
ORDER BY created_at DESC;

-- Bugünkü hatalar
SELECT * FROM error_logs 
WHERE created_at >= CURRENT_DATE
ORDER BY created_at DESC;
```

### Cutting Plan Logs
```sql
-- Belirli bir kesim planının logları
SELECT * FROM cutting_plan_logs 
WHERE cutting_plan_id = 1
ORDER BY created_at DESC;

-- Son 24 saatteki loglar
SELECT * FROM cutting_plan_logs 
WHERE created_at > NOW() - INTERVAL '24 hours'
ORDER BY created_at DESC;
```

---

## 📝 Özet

| Log Türü | Konum | Nasıl Görüntülenir |
|----------|-------|-------------------|
| Error Logs | PostgreSQL (`error_logs`) | pgAdmin, psql, `log_goster.py` |
| Cutting Plan Logs | PostgreSQL (`cutting_plan_logs`) | pgAdmin, psql, `log_goster.py` |
| Backend Logs | Terminal penceresi | Backend terminal'ine bak |
| Frontend Logs | Browser Console (F12) | F12 tuşuna bas, Console sekmesi |

---

## 💡 İpucu

**En pratik yol:** `python log_goster.py` scriptini kullanın!  
Tüm logları tek bir yerden görüntüleyebilirsiniz.

