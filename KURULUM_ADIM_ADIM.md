# 🚀 GOOGLE LOGIN KURULUMU - ADIM ADIM REHBER

Bu rehber, Google Login sistemini kurmak için yapmanız gereken tüm adımları **çok basit** bir şekilde açıklar.

---

## 📋 ADIM 1: Backend .env Dosyası Oluşturma

### Ne Yapacağız?
Backend klasöründe bir `.env` dosyası oluşturacağız. Bu dosya, uygulamanın ayarlarını içerir.

### Nasıl Yapılır?

1. **Windows Explorer'da açın:**
   ```
   C:\Users\USER\PROJEVTYS\backend
   ```

2. **Yeni bir dosya oluşturun:**
   - Klasörde sağ tıklayın
   - "Yeni" > "Metin Belgesi" seçin
   - Dosya adını tam olarak şöyle yazın: `.env`
   - ⚠️ **ÖNEMLİ:** Nokta (.) ile başlamalı! Dosya adı sadece `.env` olmalı (uzantı yok!)

3. **Dosyayı açıp şu içeriği yazın:**
   ```env
   # PostgreSQL Veritabanı Ayarları
   DB_HOST=localhost
   DB_NAME=sponge_optimization
   DB_USER=postgres
   DB_PASSWORD=irem123
   DB_PORT=5432

   # Uygulama Ayarları
   DEBUG=True

   # Google OAuth Ayarları (Şimdilik boş bırakın, sonra dolduracağız)
   GOOGLE_CLIENT_ID=henuz_eklenmedi
   GOOGLE_CLIENT_SECRET=henuz_eklenmedi

   # JWT Token Ayarları
   JWT_SECRET_KEY=bu_bir_test_secret_key_32_karakter_uzunlugunda_olmali_minimum
   JWT_ALGORITHM=HS256
   JWT_ACCESS_TOKEN_EXPIRE_MINUTES=1440
   ```

4. **Dosyayı kaydedin**

✅ **Adım 1 tamamlandı!**

---

## 📋 ADIM 2: Frontend .env Dosyası Oluşturma

### Ne Yapacağız?
Frontend klasöründe bir `.env` dosyası oluşturacağız.

### Nasıl Yapılır?

1. **Windows Explorer'da açın:**
   ```
   C:\Users\USER\PROJEVTYS\frontend
   ```

2. **Yeni bir dosya oluşturun:**
   - Klasörde sağ tıklayın
   - "Yeni" > "Metin Belgesi" seçin
   - Dosya adını tam olarak şöyle yazın: `.env`

3. **Dosyayı açıp şu içeriği yazın:**
   ```env
   # API URL
   VITE_API_URL=http://localhost:8000/api

   # Google OAuth Client ID (Şimdilik boş bırakın, sonra dolduracağız)
   VITE_GOOGLE_CLIENT_ID=henuz_eklenmedi
   ```

4. **Dosyayı kaydedin**

✅ **Adım 2 tamamlandı!**

---

## 📋 ADIM 3: Veritabanı Migration (Users Tablosu)

### Ne Yapacağız?
Veritabanına "users" (kullanıcılar) tablosunu ekleyeceğiz.

### Nasıl Yapılır?

**Seçenek 1: pgAdmin ile (Önerilen - En Kolay)**

1. **pgAdmin'i açın**
2. **Sol taraftan veritabanınızı bulun:** `sponge_optimization`
3. **Sağ tıklayın > "Query Tool"**
4. **Şu dosyayı açın:**
   ```
   C:\Users\USER\PROJEVTYS\database_migration_add_users.sql
   ```
5. **İçeriğini kopyalayıp Query Tool'a yapıştırın**
6. **F5 tuşuna basın veya "Execute" butonuna tıklayın**
7. **"Success" mesajını görünce tamamlandı!**

**Seçenek 2: Komut satırı ile**

1. **Windows Terminal veya PowerShell'i açın**
2. **Şu komutu çalıştırın:**
   ```powershell
   cd C:\Users\USER\PROJEVTYS
   psql -U postgres -d sponge_optimization -f database_migration_add_users.sql
   ```
3. **Şifre istenirse:** `irem123` yazın

✅ **Adım 3 tamamlandı!**

---

## 📋 ADIM 4: Backend Paketlerini Yükleme

### Ne Yapacağız?
Google Login için gerekli Python paketlerini yükleyeceğiz.

### Nasıl Yapılır?

1. **Terminal/PowerShell'i açın**
2. **Şu komutları sırayla çalıştırın:**
   ```powershell
   cd C:\Users\USER\PROJEVTYS\backend
   pip install -r requirements.txt
   ```

✅ **Adım 4 tamamlandı!**

---

## 📋 ADIM 5: Frontend Paketlerini Yükleme

### Ne Yapacağız?
Google Login için gerekli Node.js paketlerini yükleyeceğiz.

### Nasıl Yapılır?

1. **Terminal/PowerShell'i açın**
2. **Şu komutları sırayla çalıştırın:**
   ```powershell
   cd C:\Users\USER\PROJEVTYS\frontend
   npm install
   ```

✅ **Adım 5 tamamlandı!**

---

## 📋 ADIM 6: Google Cloud Console'da OAuth Ayarları (EN ÖNEMLİSİ)

### Ne Yapacağız?
Google'dan giriş yapabilmek için Google Cloud Console'da bir proje oluşturup OAuth ayarlarını yapacağız.

### Nasıl Yapılır?

#### 6.1. Google Cloud Console'a Git

1. **Tarayıcınızda açın:** https://console.cloud.google.com/
2. **Gmail hesabınızla giriş yapın**

#### 6.2. Yeni Proje Oluştur

1. **Üst kısımda proje seçici'ye tıklayın** (varsayılan proje adının yanında)
2. **"New Project" (Yeni Proje) butonuna tıklayın**
3. **Proje adını yazın:** `Sünger Optimizasyon`
4. **"Create" (Oluştur) butonuna tıklayın**
5. **Projenin oluşturulmasını bekleyin (10-20 saniye)**
6. **Proje seçici'den yeni projeyi seçin**

#### 6.3. OAuth Onay Ekranı Ayarları

1. **Sol menüden:** "APIs & Services" (API'ler ve Servisler) > "OAuth consent screen" (OAuth onay ekranı)
2. **User Type seçin:** "External" (Harici) > "Create" (Oluştur)
3. **Uygulama bilgilerini doldurun:**
   - **App name (Uygulama adı):** `Sünger Optimizasyon`
   - **User support email (Kullanıcı desteği e-postası):** Sizin Gmail adresiniz
   - **Developer contact information (Geliştirici iletişim bilgileri):** Sizin Gmail adresiniz
4. **"Save and Continue" (Kaydet ve Devam) butonuna tıklayın**
5. **Scopes (Kapsamlar) sayfasında:** "Save and Continue" (Değişiklik yapmaya gerek yok)
6. **Test users (Test kullanıcıları) sayfasında:** "Save and Continue" (Değişiklik yapmaya gerek yok)
7. **Summary (Özet) sayfasında:** "Back to Dashboard" (Panoya Dön)

#### 6.4. OAuth Credentials (Kimlik Bilgileri) Oluştur

1. **Sol menüden:** "APIs & Services" > "Credentials" (Kimlik Bilgileri)
2. **Üstte "Create Credentials" (Kimlik Bilgileri Oluştur) butonuna tıklayın**
3. **"OAuth client ID" (OAuth istemci kimliği) seçin**
4. **Application type (Uygulama türü):** "Web application" (Web uygulaması)
5. **Name (Ad):** `Sünger Optimizasyon Web Client`
6. **Authorized JavaScript origins (Yetkili JavaScript kaynakları) - "ADD URI" butonuna tıklayın ve ekleyin:**
   - `http://localhost:3000`
   - `http://localhost:8000`
7. **Authorized redirect URIs (Yetkili yönlendirme URI'leri) - "ADD URI" butonuna tıklayın ve ekleyin:**
   - `http://localhost:3000/auth/google/callback`
   - `http://localhost:8000/api/auth/google/callback`
8. **"Create" (Oluştur) butonuna tıklayın**
9. **ÖNEMLİ: Açılan pencerede şu bilgileri görüceksiniz:**
   - **Your Client ID** (İstemci kimliğiniz) - Bunu kopyalayın!
   - **Your Client Secret** (İstemci gizli anahtarınız) - Bunu kopyalayın!
10. **"OK" butonuna tıklayın**

#### 6.5. Client ID ve Secret'ı .env Dosyalarına Ekle

**Backend .env dosyasını açın** (`C:\Users\USER\PROJEVTYS\backend\.env`) ve şu satırları güncelleyin:

```env
GOOGLE_CLIENT_ID=kopyaladiginiz_client_id_buraya_yapistirin
GOOGLE_CLIENT_SECRET=kopyaladiginiz_client_secret_buraya_yapistirin
```

**Frontend .env dosyasını açın** (`C:\Users\USER\PROJEVTYS\frontend\.env`) ve şu satırı güncelleyin:

```env
VITE_GOOGLE_CLIENT_ID=kopyaladiginiz_client_id_buraya_yapistirin
```

⚠️ **ÖNEMLİ:** 
- Client ID ve Secret çok hassas bilgilerdir! Kimseyle paylaşmayın!
- Client ID her iki dosyada da aynı olmalı
- Client Secret sadece backend .env dosyasında olmalı

✅ **Adım 6 tamamlandı!**

---

## 🎉 TAMAMLANDI!

Artık tüm kurulum adımları tamamlandı. Şimdi test edelim:

### Test Etme

1. **Backend'i başlatın:**
   ```powershell
   cd C:\Users\USER\PROJEVTYS\backend
   python main.py
   ```

2. **Yeni bir terminal penceresi açın ve Frontend'i başlatın:**
   ```powershell
   cd C:\Users\USER\PROJEVTYS\frontend
   npm run dev
   ```

3. **Tarayıcıda açın:**
   - `http://localhost:3000`
   - Otomatik olarak login sayfasına yönlendirileceksiniz
   - "Sign in with Google" butonuna tıklayın
   - Gmail hesabınızı seçin
   - İzin verin
   - Dashboard'a yönlendirileceksiniz! 🎉

---

## ❓ Sorun mu Yaşıyorsunuz?

### "Users table does not exist" hatası
→ Adım 3'ü (Veritabanı migration) tekrar yapın

### "Invalid client ID" hatası
→ Adım 6'yı kontrol edin, Client ID'nin doğru kopyalandığından emin olun

### "Token doğrulanamadı" hatası
→ Backend .env dosyasında `GOOGLE_CLIENT_ID` ve `GOOGLE_CLIENT_SECRET` doğru mu kontrol edin

### Başka sorunlar?
→ Bana yazın, birlikte çözelim! 😊

---

## 📝 Özet Checklist

- [ ] Backend .env dosyası oluşturuldu
- [ ] Frontend .env dosyası oluşturuldu
- [ ] Veritabanı migration yapıldı (users tablosu eklendi)
- [ ] Backend paketleri yüklendi (`pip install -r requirements.txt`)
- [ ] Frontend paketleri yüklendi (`npm install`)
- [ ] Google Cloud Console'da proje oluşturuldu
- [ ] OAuth credentials oluşturuldu
- [ ] Client ID ve Secret .env dosyalarına eklendi
- [ ] Test edildi - Giriş yapılabildi!

---

**🎯 Başarılar! Artık Gmail ile giriş yapabilirsiniz!**

