# 🔍 "Giriş yapılırken hata oluştu" - Olası Nedenler

## ✅ Users Tablosu Var mı?

Eğer users tablosu varsa, sorun başka bir yerde!

---

## 🔍 Olası Nedenler

### 1. Backend Hatası
**Kontrol:** Backend penceresindeki (Backend API yazan pencere) hata mesajlarına bakın.

**Ne aramalısınız:**
- Database bağlantı hatası
- Google token doğrulama hatası
- Exception/Error mesajları

### 2. Google Token Doğrulama Hatası
**Olası nedenler:**
- Google Client ID yanlış
- Google token'ı doğrulanamıyor
- Network hatası

**Çözüm:**
- Backend .env dosyasında `GOOGLE_CLIENT_ID` doğru mu?
- Frontend .env dosyasında `VITE_GOOGLE_CLIENT_ID` doğru mu?
- Google Cloud Console'da OAuth credentials doğru mu?

### 3. Database Bağlantı Sorunu
**Kontrol:**
- PostgreSQL servisi çalışıyor mu?
- Backend .env dosyasındaki veritabanı ayarları doğru mu?

### 4. Backend Çalışmıyor
**Kontrol:**
- Backend penceresi açık mı?
- Backend çalışıyor mu?
- Port 8000 boş mu?

---

## 🎯 HATA TESPİTİ

### Backend Loglarını Kontrol Edin

1. **Backend penceresine bakın** (Backend API yazan pencere)
2. **Hata mesajlarını okuyun**
3. **Tam hata mesajını bana gönderin**

### Tarayıcı Console'unu Kontrol Edin

1. Tarayıcıda **F12** tuşuna basın
2. **Console** sekmesine gidin
3. Hata mesajlarını okuyun
4. Hata mesajlarını bana gönderin

---

## 🔍 Yapılacak Kontroller

### 1. Backend Çalışıyor mu?

Tarayıcıda açın:
```
http://localhost:8000/docs
```

API dokümantasyonu açılıyor mu?

### 2. Backend .env Dosyası Doğru mu?

Kontrol edin:
```env
GOOGLE_CLIENT_ID=507154395418-rrqe8qupi0ubr1jvkb0ub4okaphkuqr9.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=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
```

### 3. Frontend .env Dosyası Doğru mu?

Kontrol edin:
```env
VITE_GOOGLE_CLIENT_ID=507154395418-rrqe8qupi0ubr1jvkb0ub4okaphkuqr9.apps.googleusercontent.com
```

---

## ❓ BANA GÖNDERİN

Lütfen şunları bana gönderin:

1. **Backend penceresindeki hata mesajı** (tam hata)
2. **Tarayıcı console'daki hata mesajı** (F12 > Console)
3. **Backend çalışıyor mu?** (http://localhost:8000/docs açılıyor mu?)

---

**Backend penceresindeki hata mesajını gönderin, birlikte çözelim!**

