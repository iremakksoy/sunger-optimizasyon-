# 🚀 PROJEYİ ÇALIŞTIRMA KILAVUZU

## ⚡ EN HIZLI YOL

### Windows'ta:
**`BASLA.bat`** dosyasına çift tıklayın!

VEYA terminalde:
```bash
BASLA.bat
```

Bu kadar! Hem backend hem frontend otomatik başlar.

---

## 📋 ADIM ADIM (İLK KEZ)

### 1️⃣ İlk Kurulum (Sadece İlk Kez)

**Backend için:**
```bash
cd backend
pip install -r requirements.txt
```

**Frontend için:**
```bash
cd frontend
npm install
```

### 2️⃣ Backend'i Başlat

Yeni bir terminal açın:
```bash
cd backend
python main.py
```

✅ Backend başladı! → http://localhost:8000

### 3️⃣ Frontend'i Başlat (Yeni Terminal)

Başka bir terminal açın:
```bash
cd frontend
npm run dev
```

✅ Frontend başladı! → http://localhost:3000

### 4️⃣ Tarayıcıda Aç

http://localhost:3000 adresini açın.

---

## 🎯 KULLANIM

1. **Sipariş Yükle**
   - Sol menüden "Sipariş Yükle" seçin
   - Excel dosyasını sürükle-bırak yapın
   - Tolerans ayarlayın (%5-10)
   - "Siparişleri Yükle" butonuna tıklayın

2. **Optimizasyon Çalıştır**
   - "Optimizasyon" sayfasına gidin
   - Oturum adı girin
   - Optimizasyonu başlatın

3. **Kesim Planlarını Görüntüle**
   - "Kesim Planları" sayfasına gidin
   - Oluşturulan planları görüntüleyin

---

## ⚠️ SORUN GİDERME

### Backend başlamıyor?
- ✅ PostgreSQL servisinin çalıştığından emin olun
- ✅ Port 8000 boş mu kontrol edin

### Frontend başlamıyor?
- ✅ Node.js kurulu mu kontrol edin
- ✅ `npm install` çalıştırdınız mı?
- ✅ Port 3000 boş mu kontrol edin

### Veritabanı hatası?
- ✅ PostgreSQL servisini kontrol edin
- ✅ `backend/config.py` dosyasındaki bağlantı bilgilerini kontrol edin

---

## 🌐 ÖNEMLİ URL'LER

| Servis | URL |
|--------|-----|
| **Frontend** | http://localhost:3000 |
| **Backend API** | http://localhost:8000 |
| **API Docs** | http://localhost:8000/docs |
| **Health Check** | http://localhost:8000/health |

---

## 📞 HIZLI KOMUTLAR

```bash
# Tümünü başlat (Windows)
BASLA.bat

# Sadece backend
cd backend && python main.py

# Sadece frontend
cd frontend && npm run dev
```

---

**Hazır! Projeyi çalıştırmak için `BASLA.bat` dosyasına çift tıklayın! 🎉**

