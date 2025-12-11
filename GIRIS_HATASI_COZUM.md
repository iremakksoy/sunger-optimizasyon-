# ❌ "Giriş yapılırken hata oluştu" - ÇÖZÜM

## 🔍 Olası Nedenler

### 1. Users Tablosu Yok
**Sorun:** Veritabanında `users` tablosu oluşturulmamış.

**Çözüm:**
```sql
-- pgAdmin'de database_migration_add_users.sql dosyasını çalıştırın
```

### 2. Backend Çalışmıyor
**Sorun:** Backend servisi durmuş veya hata veriyor.

**Çözüm:**
- Backend penceresini kontrol edin
- Hata mesajlarını okuyun
- Backend'i yeniden başlatın

### 3. Google Token Doğrulama Hatası
**Sorun:** Google OAuth token'ı doğrulanamıyor.

**Çözüm:**
- Backend .env dosyasında `GOOGLE_CLIENT_ID` doğru mu kontrol edin
- Frontend .env dosyasında `VITE_GOOGLE_CLIENT_ID` doğru mu kontrol edin

### 4. Database Bağlantı Hatası
**Sorun:** Backend veritabanına bağlanamıyor.

**Çözüm:**
- PostgreSQL servisi çalışıyor mu kontrol edin
- Backend .env dosyasındaki veritabanı ayarlarını kontrol edin

---

## 🔍 HATA TESPİTİ

### Adım 1: Backend Loglarını Kontrol Edin

Backend penceresinde (Backend API penceresi) hata mesajlarını okuyun.

**Ne aramalısınız:**
- `users` tablosu yok hatası
- Database bağlantı hatası
- Google token doğrulama hatası

### Adım 2: Users Tablosunu Kontrol Edin

pgAdmin'de kontrol edin:
```sql
SELECT * FROM users LIMIT 1;
```

Eğer hata alırsanız, tablo yok demektir!

**Çözüm:**
```sql
-- database_migration_add_users.sql dosyasını çalıştırın
```

### Adım 3: Backend'i Test Edin

Tarayıcıda açın:
```
http://localhost:8000/docs
```

Auth endpoint'lerini görebiliyor musunuz?

---

## ✅ HIZLI ÇÖZÜMLER

### Çözüm 1: Users Tablosunu Oluşturun

1. pgAdmin'i açın
2. `sponge_optimization` veritabanına bağlanın
3. Query Tool açın
4. `database_migration_add_users.sql` dosyasını açın
5. İçeriğini kopyalayıp Query Tool'a yapıştırın
6. F5 ile çalıştırın

### Çözüm 2: Backend'i Yeniden Başlatın

```powershell
cd C:\Users\USER\PROJEVTYS\backend
python main.py
```

### Çözüm 3: .env Dosyalarını Kontrol Edin

**Backend .env:**
```env
GOOGLE_CLIENT_ID=507154395418-rrqe8qupi0ubr1jvkb0ub4okaphkuqr9.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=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
```

**Frontend .env:**
```env
VITE_GOOGLE_CLIENT_ID=507154395418-rrqe8qupi0ubr1jvkb0ub4okaphkuqr9.apps.googleusercontent.com
```

---

## 📋 KONTROL LİSTESİ

- [ ] Users tablosu veritabanında var mı?
- [ ] Backend çalışıyor mu?
- [ ] Backend .env dosyasında GOOGLE_CLIENT_ID doğru mu?
- [ ] Frontend .env dosyasında VITE_GOOGLE_CLIENT_ID doğru mu?
- [ ] PostgreSQL servisi çalışıyor mu?
- [ ] Backend loglarında hata var mı?

---

**Backend penceresindeki hata mesajını bana gönderin, birlikte çözelim!**

