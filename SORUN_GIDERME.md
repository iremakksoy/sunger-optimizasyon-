# 🔧 SORUN GİDERME REHBERİ

## ❌ "localhost bağlanmayı reddetti" Hatası

Bu hata genellikle backend'in çalışmadığı anlamına gelir.

---

## ✅ ADIM ADIM ÇÖZÜM

### 1. PostgreSQL Servisini Kontrol Et

**Windows:**
```powershell
Get-Service -Name *postgres*
```

PostgreSQL servisi çalışıyor olmalı. Eğer çalışmıyorsa:
```powershell
Start-Service postgresql-x64-14
```

---

### 2. Backend Bağımlılıklarını Yükle

```bash
cd backend
pip install -r requirements.txt
```

---

### 3. Backend'i Manuel Başlat (Test)

**Terminal 1 - Backend:**
```bash
cd backend
python main.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

---

### 4. Port Kontrolü

**Port 8000 kontrol:**
```bash
netstat -ano | findstr :8000
```

Eğer port kullanımdaysa, başka bir program kullanıyor olabilir.

**Port 3000 kontrol:**
```bash
netstat -ano | findstr :3000
```

---

### 5. Backend'i Test Et

Tarayıcıda şu adresleri aç:
- http://localhost:8000/docs
- http://localhost:8000/health

Eğer açılmıyorsa backend çalışmıyor demektir.

---

## 🔍 DETAYLI KONTROL

### Backend Loglarını Kontrol Et

Backend'i başlattığınızda şu mesajları görmelisiniz:

```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

Eğer hata görüyorsanız, hatayı not edin.

---

### Yaygın Hatalar

#### 1. "ModuleNotFoundError"
**Sorun:** Python paketi yüklü değil
**Çözüm:**
```bash
cd backend
pip install -r requirements.txt
```

#### 2. "connection refused" veya "could not connect"
**Sorun:** PostgreSQL çalışmıyor
**Çözüm:**
```powershell
Start-Service postgresql-x64-14
```

#### 3. "Address already in use"
**Sorun:** Port 8000 kullanımda
**Çözüm:** 
- Başka bir backend process'i kapatın
- Veya portu değiştirin (main.py'de)

---

## 🚀 HIZLI TEST

Backend'in çalışıp çalışmadığını test etmek için:

```bash
curl http://localhost:8000/health
```

VEYA tarayıcıda aç:
http://localhost:8000/health

**Başarılı yanıt:**
```json
{"status": "healthy", "database": "connected"}
```

---

## 📞 YARDIM

Sorun devam ediyorsa:

1. Backend terminal çıktısını kontrol edin
2. Hata mesajını not edin
3. PostgreSQL servis durumunu kontrol edin
4. Port'ların boş olduğundan emin olun

---

## ✅ BAŞARILI BAŞLATMA KONTROL LİSTESİ

- [ ] PostgreSQL servisi çalışıyor
- [ ] Backend bağımlılıkları yüklü
- [ ] Port 8000 boş
- [ ] Backend başlatıldı (terminal'de log görünüyor)
- [ ] http://localhost:8000/docs açılıyor
- [ ] http://localhost:8000/health çalışıyor

---

**Tüm bu adımları tamamladıysanız ve hala sorun varsa, backend terminal çıktısındaki hata mesajını paylaşın.**

