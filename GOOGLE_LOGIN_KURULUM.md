# 🔐 GOOGLE LOGIN (GMAIL) KURULUM KILAVUZU

## 📋 Yapılacaklar

### 1. Google Cloud Console'da OAuth Credentials Oluşturma

1. **Google Cloud Console'a git:** https://console.cloud.google.com/
2. **Yeni proje oluştur** veya mevcut projeyi seç
3. **API'ler ve Servisler > OAuth onay ekranı** ayarları:
   - Uygulama adı: "Sünger Optimizasyon"
   - Kullanıcı desteği e-postası: (sizin e-postanız)
   - Geliştirici iletişim bilgileri: (sizin e-postanız)
   - **Kaydet ve Devam**
4. **Kimlik bilgileri** sayfasına git
5. **Kimlik bilgileri oluştur > OAuth istemci kimliği** seç:
   - Uygulama türü: **Web uygulaması**
   - Ad: "Sünger Optimizasyon Web Client"
   - Yetkili JavaScript kaynakları:
     - `http://localhost:3000`
     - `http://localhost:8000`
   - Yetkili yönlendirme URI'leri:
     - `http://localhost:3000/auth/google/callback`
     - `http://localhost:8000/api/auth/google/callback`
   - **Oluştur**
6. **Client ID** ve **Client Secret** değerlerini kopyala

### 2. Backend'de Environment Variables

`.env` dosyasına ekle:
```env
GOOGLE_CLIENT_ID=your_client_id_here
GOOGLE_CLIENT_SECRET=your_client_secret_here
JWT_SECRET_KEY=your_secret_key_here_min_32_chars
JWT_ALGORITHM=HS256
```

### 3. Backend Paketleri

```bash
pip install google-auth google-auth-oauthlib google-auth-httplib2 PyJWT python-jose[cryptography]
```

### 4. Frontend Paketleri

```bash
npm install @react-oauth/google
```

## 🔄 Kurulum Adımları

### Adım 1: Users Tablosu Oluştur
```bash
psql -U postgres -d sponge_optimization -f database_migration_add_users.sql
```

### Adım 2: Backend'i Güncelle
- Auth router ekle
- JWT token sistemi
- Google OAuth endpoint'leri

### Adım 3: Frontend'i Güncelle
- Login sayfası
- Google OAuth butonu
- Protected routes
- User context

## ✅ Sonuç

- Kullanıcılar Gmail hesapları ile giriş yapabilir
- JWT token ile oturum yönetimi
- Protected routes ile yetkilendirme

