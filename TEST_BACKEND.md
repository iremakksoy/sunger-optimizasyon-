# 🔍 BACKEND HATA AYIKLAMA KILAVUZU

## "Hata: 0" Hatası Neden Oluyor?

"Hata: 0" hatası genellikle şu durumlardan kaynaklanır:

1. **Backend çalışmıyor** - Backend servisi başlatılmamış olabilir
2. **Exception mesajı boş** - Hata yakalandı ama mesaj boş
3. **Import hatası** - Python modülü import edilemiyor
4. **Veritabanı bağlantı hatası** - PostgreSQL bağlantısı kurulamıyor

## ✅ ADIM ADIM KONTROL

### 1. Backend'in Çalışıp Çalışmadığını Kontrol Edin

Backend terminal penceresini açın ve şunu kontrol edin:

```
Backend çalışıyor mu?
- Terminal penceresinde "Uvicorn running on http://127.0.0.1:8000" mesajı görünmeli
- Eğer hata varsa, terminal penceresindeki kırmızı hata mesajını okuyun
```

### 2. Excel Yükleme Denemesi Sonrası Terminal Çıktısını Kontrol Edin

Excel dosyasını yüklemeyi denedikten sonra backend terminal penceresinde şunları görmelisiniz:

```
Sipariş Excel dosyası okunuyor: C:\Users\...\tmpXXXX.xlsx
📋 Excel'deki sütunlar: ...
✅ Bulunan sütunlar:
   Sipariş No: ...
   Cari Kodu: ...
   ...
```

**Eğer bu çıktıları görmüyorsanız:**
- Backend dosyayı okuyamıyor demektir
- Excel dosyası path'i yanlış olabilir

**Eğer hata mesajı görüyorsanız:**
- Hata mesajını kopyalayın
- Bu mesajı paylaşın

### 3. Backend Terminal Çıktısını Paylaşın

Excel dosyasını yüklemeyi denedikten sonra backend terminal penceresindeki **TÜM ÇIKTIYI** kopyalayın ve paylaşın.

Özellikle şunları arayın:
- ❌ işareti ile başlayan satırlar
- Traceback (hatanın tam detayı)
- "Error" veya "Exception" kelimeleri

## 🛠️ HIZLI ÇÖZÜM DENEMELERİ

### Deneme 1: Backend'i Yeniden Başlatın

1. Backend terminal penceresini kapatın (Ctrl+C)
2. `BASLA.bat` dosyasını çalıştırın
3. Backend penceresinin açıldığını kontrol edin
4. Excel dosyasını tekrar yüklemeyi deneyin

### Deneme 2: Backend'i Manuel Başlatın

```bash
cd backend
python main.py
```

Backend başlarken hata mesajı görürseniz, o hatayı paylaşın.

### Deneme 3: Python Modüllerini Kontrol Edin

Backend terminalinde şu komutu çalıştırın:

```bash
cd backend
python -c "import pandas; import psycopg2; from config import DB_CONFIG; print('Tüm modüller yüklendi!')"
```

Eğer hata görürseniz, o hatayı paylaşın.

## 📋 PAYLAŞILMASI GEREKEN BİLGİLER

Lütfen şu bilgileri paylaşın:

1. **Backend terminal çıktısı** (Excel yükleme denemesi sonrası)
2. **Backend çalışıyor mu?** (http://localhost:8000/docs açılıyor mu?)
3. **Herhangi bir import hatası var mı?**

## 🚀 SONRAKI ADIM

Backend terminal çıktısını paylaştığınızda, hatanın tam nedenini bulabiliriz!

