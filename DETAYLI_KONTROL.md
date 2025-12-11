# ✅ TÜM ADIMLAR KONTROL LİSTESİ

## KURULUM_ADIM_ADIM.md Dosyasındaki Adımların Kontrolü

### ✅ ADIM 1: Backend .env Dosyası

**Kontrol:**
```powershell
# Windows Explorer'da kontrol edin:
C:\Users\USER\PROJEVTYS\backend\.env
```

**İçinde olması gerekenler:**
- [ ] `DB_HOST=localhost`
- [ ] `DB_NAME=sponge_optimization`
- [ ] `DB_USER=postgres`
- [ ] `DB_PASSWORD=irem123`
- [ ] `DB_PORT=5432`
- [ ] `DEBUG=True`
- [ ] `GOOGLE_CLIENT_ID=...` (henuz_eklenmedi olabilir)
- [ ] `GOOGLE_CLIENT_SECRET=...` (henuz_eklenmedi olabilir)
- [ ] `JWT_SECRET_KEY=...` (en az 32 karakter)
- [ ] `JWT_ALGORITHM=HS256`
- [ ] `JWT_ACCESS_TOKEN_EXPIRE_MINUTES=1440`

---

### ✅ ADIM 2: Frontend .env Dosyası

**Kontrol:**
```powershell
# Windows Explorer'da kontrol edin:
C:\Users\USER\PROJEVTYS\frontend\.env
```

**İçinde olması gerekenler:**
- [ ] `VITE_API_URL=http://localhost:8000/api`
- [ ] `VITE_GOOGLE_CLIENT_ID=...` (henuz_eklenmedi olabilir)

---

### ✅ ADIM 3: Veritabanı Migration (Users Tablosu)

**Kontrol - pgAdmin ile:**
1. pgAdmin'i açın
2. `sponge_optimization` veritabanına bağlanın
3. Sol menüden: `sponge_optimization` > `Schemas` > `public` > `Tables`
4. **`users`** tablosunu görebiliyor musunuz?

**Kontrol - SQL ile:**
```sql
SELECT * FROM users LIMIT 1;
```

Eğer hata alırsanız, tablo yok demektir!

**Çözüm:**
```sql
-- database_migration_add_users.sql dosyasını pgAdmin'de çalıştırın
```

---

### ✅ ADIM 4: Backend Paketleri

**Kontrol:**
```powershell
cd backend
python -c "import fastapi; import uvicorn; import psycopg2; import pandas; import openpyxl; import google.auth; import jwt; print('Tüm paketler OK!')"
```

**Kontrol edilecek paketler:**
- [ ] fastapi
- [ ] uvicorn
- [ ] psycopg2-binary
- [ ] pandas
- [ ] openpyxl
- [ ] google-auth
- [ ] PyJWT
- [ ] python-jose

---

### ✅ ADIM 5: Frontend Paketleri

**Kontrol:**
```powershell
cd frontend
dir node_modules
```

**Kontrol edilecek:**
- [ ] `node_modules` klasörü var mı?
- [ ] `@react-oauth/google` paketi yüklü mü?

**Komut ile kontrol:**
```powershell
cd frontend
npm list @react-oauth/google
```

---

### ✅ ADIM 6: Google Cloud Console (EN ÖNEMLİSİ!)

**Kontrol Listesi:**

#### 6.1. Proje Oluşturuldu mu?
- [ ] Google Cloud Console'da "Sünger Optimizasyon" projesi var mı?

#### 6.2. OAuth Consent Screen Ayarları
- [ ] OAuth consent screen yapılandırıldı mı?
- [ ] App name: "Sünger Optimizasyon" yazıldı mı?
- [ ] User support email eklendi mi?
- [ ] Audience: **External** seçildi mi? ⚠️

#### 6.3. OAuth Credentials (Client ID/Secret)
- [ ] OAuth client ID oluşturuldu mu?
- [ ] Application type: "Web application" seçildi mi?
- [ ] Authorized JavaScript origins eklendi mi?
  - [ ] `http://localhost:3000`
  - [ ] `http://localhost:8000`
- [ ] Authorized redirect URIs eklendi mi?
  - [ ] `http://localhost:3000/auth/google/callback`
  - [ ] `http://localhost:8000/api/auth/google/callback`

#### 6.4. Client ID ve Secret .env Dosyalarına Eklendi mi?
- [ ] Backend `.env` dosyasında `GOOGLE_CLIENT_ID=...` var mı? (henuz_eklenmedi değil)
- [ ] Backend `.env` dosyasında `GOOGLE_CLIENT_SECRET=...` var mı? (henuz_eklenmedi değil)
- [ ] Frontend `.env` dosyasında `VITE_GOOGLE_CLIENT_ID=...` var mı? (henuz_eklenmedi değil)

---

## 🔍 HIZLI KONTROL SCRIPTİ

`KONTROL_TUM_ADIMLAR.bat` dosyasını çalıştırarak otomatik kontrol yapabilirsiniz!

---

## 📝 EKSİK OLAN ADIMLAR

Eğer bir adım eksikse, şu dosyalara bakın:
- **Detaylı rehber:** `KURULUM_ADIM_ADIM.md`
- **Hızlı başlangıç:** `HIZLI_BASLANGIC.txt`
- **Google Cloud Console:** `KURULUM_ADIM_ADIM.md` - Adım 6

---

## ✅ TAMAMLANDI MI?

Tüm adımları tamamladıysanız:
1. Backend'i başlatın: `cd backend && python main.py`
2. Frontend'i başlatın: `cd frontend && npm run dev`
3. Tarayıcıda açın: `http://localhost:3000`
4. Google ile giriş yapmayı deneyin!

---

**Sorun varsa bana yazın, birlikte çözelim!** 😊

