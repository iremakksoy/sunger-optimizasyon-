# 📋 SONRAKİ ADIMLAR - Google Login Kurulumu

## ✅ Adım 4 Tamamlandı! (Backend Paketleri)

Backend paketleri başarıyla yüklendi! 🎉

## 🎯 Şimdi Ne Yapmalısınız?

### ADIM 5: Frontend Paketlerini Yükleme

**PowerShell'de şu komutları çalıştırın:**

```powershell
cd C:\Users\USER\PROJEVTYS\frontend
npm install
```

Bu komut:
- Google OAuth paketini yükler (`@react-oauth/google`)
- Diğer tüm frontend paketlerini yükler

⏱️ **Süre:** 2-3 dakika

---

### ADIM 6: .env Dosyaları Oluşturma

#### 6.1. Backend .env Dosyası

1. Windows Explorer'da açın: `C:\Users\USER\PROJEVTYS\backend`
2. Yeni Metin Belgesi oluşturun
3. Dosya adını değiştirin: `.env` (nokta ile başlamalı!)
4. İçine şunu yazın:

```env
DB_HOST=localhost
DB_NAME=sponge_optimization
DB_USER=postgres
DB_PASSWORD=irem123
DB_PORT=5432
DEBUG=True
GOOGLE_CLIENT_ID=henuz_eklenmedi
GOOGLE_CLIENT_SECRET=henuz_eklenmedi
JWT_SECRET_KEY=bu_bir_test_secret_key_32_karakter_uzunlugunda_olmali_minimum
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

#### 6.2. Frontend .env Dosyası

1. Windows Explorer'da açın: `C:\Users\USER\PROJEVTYS\frontend`
2. Yeni Metin Belgesi oluşturun
3. Dosya adını değiştirin: `.env`
4. İçine şunu yazın:

```env
VITE_API_URL=http://localhost:8000/api
VITE_GOOGLE_CLIENT_ID=henuz_eklenmedi
```

---

### ADIM 7: Veritabanı Migration (Users Tablosu)

**pgAdmin ile (En Kolay):**

1. pgAdmin'i açın
2. `sponge_optimization` veritabanına sağ tıklayın
3. "Query Tool" seçin
4. `database_migration_add_users.sql` dosyasını açın
5. İçeriğini kopyalayıp Query Tool'a yapıştırın
6. **F5** tuşuna basın veya "Execute" butonuna tıklayın

**Komut satırı ile:**

```powershell
psql -U postgres -d sponge_optimization -f database_migration_add_users.sql
```
(Şifre: `irem123`)

---

### ADIM 8: Google Cloud Console (EN ÖNEMLİSİ!)

Bu adım **en önemli** adım! Google'dan OAuth credentials almanız gerekiyor.

**Detaylı rehber:** `KURULUM_ADIM_ADIM.md` dosyasındaki **Adım 6**'yı okuyun.

**Kısa özet:**

1. https://console.cloud.google.com/ adresine gidin
2. Yeni proje oluşturun: "Sünger Optimizasyon"
3. OAuth consent screen ayarları yapın
4. OAuth client ID oluşturun
5. Client ID ve Secret'ı kopyalayın
6. `.env` dosyalarına ekleyin:
   - Backend `.env`: `GOOGLE_CLIENT_ID` ve `GOOGLE_CLIENT_SECRET`
   - Frontend `.env`: `VITE_GOOGLE_CLIENT_ID`

---

## 📚 DETAYLI REHBERLER

- **Tüm adımlar:** `KURULUM_ADIM_ADIM.md`
- **Hızlı başlangıç:** `HIZLI_BASLANGIC.txt`
- **Google Cloud Console:** `KURULUM_ADIM_ADIM.md` - Adım 6

---

## ✅ TAMAMLANMA CHECKLIST

- [x] Adım 4: Backend paketleri yüklendi ✅
- [ ] Adım 5: Frontend paketleri yükleme
- [ ] Adım 6: .env dosyaları oluşturma
- [ ] Adım 7: Veritabanı migration
- [ ] Adım 8: Google Cloud Console ayarları

---

**🎯 Şimdi Adım 5'e geçin: Frontend paketlerini yükleyin!**

```powershell
cd C:\Users\USER\PROJEVTYS\frontend
npm install
```

