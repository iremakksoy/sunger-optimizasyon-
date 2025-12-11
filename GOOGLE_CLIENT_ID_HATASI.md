# ❌ Google OAuth Hatası - "Missing required parameter: client_id"

## 🔍 SORUN

Gördüğünüz hata:
```
Missing required parameter: client_id
Hata 400: invalid_request
```

Bu hata, **frontend .env dosyasında Google Client ID'nin eksik veya yanlış** olduğu anlamına gelir.

---

## ✅ ÇÖZÜM

### ADIM 1: Frontend .env Dosyasını Kontrol Edin

1. Windows Explorer'da açın:
   ```
   C:\Users\USER\PROJEVTYS\frontend
   ```

2. `.env` dosyasını açın (Notepad ile)

3. İçinde şu satır olmalı:
   ```env
   VITE_GOOGLE_CLIENT_ID=your_client_id_here.apps.googleusercontent.com
   ```

### ADIM 2: Google Client ID'yi Kontrol Edin

**Eğer `VITE_GOOGLE_CLIENT_ID=henuz_eklenmedi` yazıyorsa:**

1. Google Cloud Console'a gidin: https://console.cloud.google.com/
2. Projenizi seçin: "Sünger Optimizasyon"
3. Sol menüden: "APIs & Services" > "Credentials"
4. OAuth client ID'nizi bulun ve kopyalayın
5. Frontend `.env` dosyasına yapıştırın:
   ```env
   VITE_GOOGLE_CLIENT_ID=kopyaladiginiz_client_id_buraya
   ```

### ADIM 3: Frontend'i Yeniden Başlatın

**.env dosyasını değiştirdikten sonra frontend'i mutlaka yeniden başlatın!**

1. Frontend penceresini kapatın (Ctrl+C)
2. Yeniden başlatın:
   ```powershell
   cd C:\Users\USER\PROJEVTYS\frontend
   npm run dev
   ```

---

## ⚠️ ÖNEMLİ NOTLAR

1. **Client ID şu şekilde görünmelidir:**
   ```
   xxxxxx-xxxxxx.apps.googleusercontent.com
   ```

2. **Backend .env dosyasında da aynı Client ID olmalı:**
   ```env
   GOOGLE_CLIENT_ID=xxxxxx-xxxxxx.apps.googleusercontent.com
   ```

3. **Frontend .env dosyasında:**
   ```env
   VITE_GOOGLE_CLIENT_ID=xxxxxx-xxxxxx.apps.googleusercontent.com
   ```

4. **.env dosyasını değiştirdikten sonra mutlaka frontend'i yeniden başlatın!**

---

## 🔍 KONTROL LİSTESİ

- [ ] Frontend `.env` dosyası var mı?
- [ ] `VITE_GOOGLE_CLIENT_ID` değişkeni var mı?
- [ ] Client ID doğru mu? (henuz_eklenmedi değil)
- [ ] Client ID formatı doğru mu? (xxxxx.apps.googleusercontent.com)
- [ ] Frontend yeniden başlatıldı mı?

---

## 📝 ADIM ADIM ÇÖZÜM

1. **Frontend .env dosyasını açın**
2. **Google Cloud Console'dan Client ID'yi kopyalayın**
3. **Frontend .env dosyasına yapıştırın**
4. **Frontend'i yeniden başlatın**
5. **Tarayıcıyı yenileyin (F5)**

---

**Sorun devam ederse, .env dosyasının içeriğini kontrol edelim!**

