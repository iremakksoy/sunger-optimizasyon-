# ✅ Frontend .env Dosyası Oluşturuldu!

## 📁 Dosya Konumu

```
C:\Users\USER\PROJEVTYS\frontend\.env
```

## 📝 İçerik

Şu an dosyada şu var:
```env
VITE_API_URL=http://localhost:8000/api
VITE_GOOGLE_CLIENT_ID=henuz_eklenmedi
```

## ⚠️ ŞİMDİ YAPMANIZ GEREKEN

### ADIM 1: .env Dosyasını Açın

1. Windows Explorer'da açın:
   ```
   C:\Users\USER\PROJEVTYS\frontend
   ```

2. `.env` dosyasını Notepad ile açın
   - Gizli dosya olabilir, "Gizli öğeleri göster" seçeneğini açın

### ADIM 2: Google Client ID'yi Ekleyin

Dosyada şu satırı bulun:
```env
VITE_GOOGLE_CLIENT_ID=henuz_eklenmedi
```

`henuz_eklenmedi` kısmını silip, Google Cloud Console'dan aldığınız Client ID'yi yazın:

```env
VITE_GOOGLE_CLIENT_ID=xxxxxx-xxxxxx.apps.googleusercontent.com
```

**Örnek:**
```env
VITE_GOOGLE_CLIENT_ID=123456789-abcdefghijklmnop.apps.googleusercontent.com
```

### ADIM 3: Dosyayı Kaydedin

- `Ctrl+S` ile kaydedin
- Dosyayı kapatın

### ADIM 4: Frontend'i YENİDEN BAŞLATIN! ⚠️

**.env dosyasını değiştirdikten sonra mutlaka frontend'i yeniden başlatmalısınız!**

1. **Frontend penceresini kapatın:**
   - Frontend çalışan pencerede `Ctrl+C` yapın

2. **Yeniden başlatın:**
   ```powershell
   cd C:\Users\USER\PROJEVTYS\frontend
   npm run dev
   ```

3. **Tarayıcıyı yenileyin:**
   - `F5` ile yenileyin
   - VEYA tarayıcıyı tamamen kapatıp yeniden açın

---

## 🔍 Google Client ID'yi Nereden Bulacaksınız?

1. Google Cloud Console'a gidin: https://console.cloud.google.com/
2. Projenizi seçin: "Sünger Optimizasyon"
3. Sol menüden: "APIs & Services" > "Credentials"
4. OAuth client ID'nizi bulun (şu formatta görünür):
   ```
   xxxxxx-xxxxxx.apps.googleusercontent.com
   ```
5. Bu Client ID'yi kopyalayın
6. Frontend `.env` dosyasına yapıştırın

---

## ✅ Kontrol

Dosya şöyle görünmelidir:
```env
VITE_API_URL=http://localhost:8000/api
VITE_GOOGLE_CLIENT_ID=xxxxxx-xxxxxx.apps.googleusercontent.com
```

**ÖNEMLİ:**
- `=` işaretinden sonra boşluk olmamalı
- Client ID tırnak işareti içinde olmamalı
- `henuz_eklenmedi` yazmamalı

---

**Şimdi .env dosyasını açıp Client ID'yi ekleyin, sonra frontend'i yeniden başlatın!**

