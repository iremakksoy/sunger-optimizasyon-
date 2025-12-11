# ✅ KURULUM ADIMLARI KONTROL LİSTESİ

## Her Adımı Kontrol Edelim

### ✅ ADIM 1: Backend .env Dosyası

**Kontrol:**
1. Windows Explorer'da açın: `C:\Users\USER\PROJEVTYS\backend`
2. `.env` dosyası var mı? (Gizli dosya olabilir, "Gizli öğeleri göster" seçeneğini açın)

**İçinde olması gerekenler:**
```
DB_HOST=localhost
DB_NAME=sponge_optimization
DB_USER=postgres
DB_PASSWORD=irem123
DB_PORT=5432
DEBUG=True
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
JWT_SECRET_KEY=...
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

**Durum:** ☐ Tamamlandı / ☐ Eksik

---

### ✅ ADIM 2: Frontend .env Dosyası

**Kontrol:**
1. Windows Explorer'da açın: `C:\Users\USER\PROJEVTYS\frontend`
2. `.env` dosyası var mı?

**İçinde olması gerekenler:**
```
VITE_API_URL=http://localhost:8000/api
VITE_GOOGLE_CLIENT_ID=...
```

**Durum:** ☐ Tamamlandı / ☐ Eksik

---

### ✅ ADIM 3: Veritabanı Migration (Users Tablosu)

**Kontrol - pgAdmin ile:**
1. pgAdmin'i açın
2. `sponge_optimization` veritabanına bağlanın
3. Sol menüden: `Schemas` > `public` > `Tables`
4. **`users`** tablosunu görüyor musunuz?

**Veya SQL ile kontrol:**
```sql
SELECT * FROM users LIMIT 1;
```

**Durum:** ☐ Tamamlandı / ☐ Eksik

---

### ✅ ADIM 4: Backend Paketleri

**Kontrol:**
PowerShell'de şu komutu çalıştırın:
```powershell
cd C:\Users\USER\PROJEVTYS\backend
python -c "import fastapi, uvicorn, psycopg2, google.auth, jwt; print('OK')"
```

Hata alırsanız paketler eksik demektir.

**Durum:** ☐ Tamamlandı / ☐ Eksik

---

### ✅ ADIM 5: Frontend Paketleri

**Kontrol:**
1. Windows Explorer'da açın: `C:\Users\USER\PROJEVTYS\frontend`
2. `node_modules` klasörü var mı?

**Veya PowerShell ile:**
```powershell
cd C:\Users\USER\PROJEVTYS\frontend
dir node_modules
```

**Durum:** ☐ Tamamlandı / ☐ Eksik

---

### ✅ ADIM 6: Google Cloud Console

#### 6.1. Proje Oluşturuldu mu?
- [ ] Google Cloud Console'da "Sünger Optimizasyon" projesi var

#### 6.2. OAuth Consent Screen
- [ ] OAuth consent screen yapılandırıldı
- [ ] Audience: **External** seçildi ⚠️ ÖNEMLİ!

#### 6.3. OAuth Credentials
- [ ] OAuth client ID oluşturuldu
- [ ] Application type: "Web application"
- [ ] Authorized JavaScript origins eklendi:
  - [ ] `http://localhost:3000`
  - [ ] `http://localhost:8000`
- [ ] Authorized redirect URIs eklendi:
  - [ ] `http://localhost:3000/auth/google/callback`
  - [ ] `http://localhost:8000/api/auth/google/callback`

#### 6.4. Client ID ve Secret Eklendi mi?
- [ ] Backend `.env` dosyasında `GOOGLE_CLIENT_ID` var (henuz_eklenmedi değil)
- [ ] Backend `.env` dosyasında `GOOGLE_CLIENT_SECRET` var (henuz_eklenmedi değil)
- [ ] Frontend `.env` dosyasında `VITE_GOOGLE_CLIENT_ID` var (henuz_eklenmedi değil)

**Durum:** ☐ Tamamlandı / ☐ Eksik

---

## 🎯 HIZLI KONTROL

### Otomatik Kontrol Scripti

`KONTROL_TUM_ADIMLAR.bat` dosyasına çift tıklayın!

---

## 📋 TAMAMLAMA DURUMU

Toplam: 6 adım
- [ ] Adım 1: Backend .env
- [ ] Adım 2: Frontend .env
- [ ] Adım 3: Veritabanı migration
- [ ] Adım 4: Backend paketleri
- [ ] Adım 5: Frontend paketleri
- [ ] Adım 6: Google Cloud Console

---

## ❓ EKSİK OLAN ADIMLAR VARSA

Detaylı rehber için: `KURULUM_ADIM_ADIM.md` dosyasını açın!

---

## ✅ TÜM ADIMLAR TAMAMLANDIYSA

Test edelim:

1. **Backend'i başlatın:**
   ```powershell
   cd C:\Users\USER\PROJEVTYS\backend
   python main.py
   ```

2. **Frontend'i başlatın (yeni terminal):**
   ```powershell
   cd C:\Users\USER\PROJEVTYS\frontend
   npm run dev
   ```

3. **Tarayıcıda açın:**
   - `http://localhost:3000`
   - Google ile giriş yapmayı deneyin!

---

**Hangi adımda sorun var? Bana yazın, birlikte çözelim!** 😊

