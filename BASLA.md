# 🚀 PROJEYI BAŞLATMA KILAVUZU

## Hızlı Başlangıç

### 1. Backend'i Başlat

**Windows:**
```bash
start_backend.bat
```

**Linux/Mac:**
```bash
chmod +x start_backend.sh
./start_backend.sh
```

Backend: `http://localhost:8000`

### 2. Frontend'i Başlat (Yeni Terminal)

**Windows:**
```bash
start_frontend.bat
```

**Linux/Mac:**
```bash
chmod +x start_frontend.sh
./start_frontend.sh
```

Frontend: `http://localhost:3000`

## Tümünü Birlikte Başlat

**Windows:**
```bash
start_all.bat
```

**Linux/Mac:**
```bash
chmod +x start_all.sh
./start_all.sh
```

## Manuel Başlatma

### Backend
```bash
cd backend
pip install -r requirements.txt
python main.py
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Kontrol

- ✅ Backend: http://localhost:8000/docs (API dokümantasyonu)
- ✅ Frontend: http://localhost:3000 (Web uygulaması)
- ✅ Health Check: http://localhost:8000/health

## Sorun Giderme

### Backend çalışmıyor
- PostgreSQL servisinin çalıştığından emin olun
- `backend/.env` dosyasını kontrol edin
- Port 8000'in boş olduğundan emin olun

### Frontend çalışmıyor
- Node.js kurulu olduğundan emin olun
- `npm install` çalıştırın
- Port 3000'in boş olduğundan emin olun

## İlk Kullanım

1. Frontend'i açın: http://localhost:3000
2. "Sipariş Yükle" sayfasına gidin
3. Excel dosyasını yükleyin
4. Optimizasyon çalıştırın
5. Kesim planlarını görüntüleyin

---

**Hazır! 🎉**

