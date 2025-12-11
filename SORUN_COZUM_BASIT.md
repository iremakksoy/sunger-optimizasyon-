# 🔧 PROJE BAŞLATMA - BASIT ÇÖZÜM

## SORUN:
Proje başlatılamıyor

## ÇÖZÜM:

### Seçenek 1: BASLA_MANUAL.bat Dosyasını Kullanın
1. `BASLA_MANUAL.bat` dosyasına **çift tıklayın**
2. İki pencere açılacak (Backend ve Frontend)
3. Pencere içindeki hataları kontrol edin

### Seçenek 2: Manuel Başlatma

**Terminal 1 - Backend:**
```
cd backend
python main.py
```

**Terminal 2 - Frontend (YENİ TERMINAL):**
```
cd frontend
npm run dev
```

### Seçenek 3: BASLA.bat Dosyası
`BASLA.bat` dosyasına **çift tıklayın**

---

## ⚠️ ÖNEMLİ:

1. **Backend çalışıyor mu kontrol:**
   - Tarayıcıda açın: http://localhost:8000/docs
   - Açılıyorsa çalışıyor demektir

2. **Frontend çalışıyor mu kontrol:**
   - Tarayıcıda açın: http://localhost:3000
   - Açılıyorsa çalışıyor demektir

3. **Hata var mı?**
   - Backend penceresinde kırmızı hata mesajı var mı?
   - Frontend penceresinde kırmızı hata mesajı var mı?
   - Hata mesajını not edin

---

## 📋 SIK KARŞILAŞILAN SORUNLAR:

1. **Port zaten kullanımda:**
   - Port 8000 veya 3000 başka bir uygulama tarafından kullanılıyor olabilir
   - O uygulamayı kapatın

2. **Database bağlantı hatası:**
   - PostgreSQL servisi çalışıyor mu kontrol edin
   - Veritabanı bilgilerini kontrol edin

3. **Module bulunamadı hatası:**
   - Backend: `pip install -r requirements.txt`
   - Frontend: `npm install`

---

**En basit çözüm:** `BASLA_MANUAL.bat` dosyasına çift tıklayın!

