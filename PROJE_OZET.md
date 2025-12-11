# 📍 PROJE KONUMU VE YAPISI

## 🗂️ Proje Klasörü
```
C:\Users\USER\PROJEVTYS\
```

## 📁 Dosya Yapısı

### 🗄️ VERİTABANI DOSYALARI
- `database_schema.sql` - PostgreSQL veritabanı şeması (Tüm tablolar, trigger'lar, view'ler)
- `example_queries.sql` - Örnek SQL sorguları ve fonksiyonlar

### 🐍 PYTHON SCRIPTLERİ
- `setup_database.py` - Veritabanı kurulum scripti
- `excel_loader.py` - Excel dosyalarını veritabanına yükleyen ana script
- `load_excel_data.py` - Excel verilerini otomatik yükleyen script
- `check_excel_columns.py` - Excel sütun kontrolü
- `check_excel_detailed.py` - Detaylı Excel analizi

### 📊 VERİ DOSYALARI
- `Produc.xlsx` - Ürün kataloğu (34,609 ürün)
- `test_siparis_dokumu.xlsx` - Test sipariş verileri (451 sipariş)

### 📚 DOKÜMANTASYON
- `README.md` - Ana proje dokümantasyonu
- `README_VERITABANI.md` - Detaylı veritabanı dokümantasyonu
- `PROJE_DURUMU.md` - Proje durum raporu
- `PROJE_KONUMU.txt` - Bu dosya (konum bilgileri)

### ⚙️ YAPILANDIRMA
- `requirements.txt` - Python bağımlılıkları (pandas, psycopg2, openpyxl)

## 💾 VERİTABANI BİLGİLERİ

```
Veritabanı:  sponge_optimization
Host:        localhost
Port:        5432
User:        postgres
Password:    irem123
```

## 📊 VERİ DURUMU

- ✅ **34,609** Ürün
- ✅ **116** Müşteri  
- ✅ **451** Sipariş
- ✅ **1,369** Sipariş Kalemi

## 🚀 HIZLI ERİŞİM

### Windows Explorer'da Aç:
```
explorer C:\Users\USER\PROJEVTYS
```

### Terminal/CMD'de Aç:
```cmd
cd C:\Users\USER\PROJEVTYS
```

### PowerShell'de Aç:
```powershell
cd C:\Users\USER\PROJEVTYS
```

## 📝 ÖNEMLİ DOSYALAR

### Veritabanına Bağlanmak:
```bash
psql -U postgres -d sponge_optimization
```

### Verileri Yeniden Yüklemek:
```bash
python load_excel_data.py
```

### Veritabanını Yeniden Kurmak:
```bash
python setup_database.py
```

## ✅ PROJE DURUMU

**TAMAMLANDI:**
- ✅ Veritabanı şeması hazır
- ✅ Veriler yüklendi
- ✅ Excel loader çalışıyor
- ✅ Tüm scriptler hazır

**SIRADA:**
- ⏳ Optimizasyon algoritması geliştirilecek
- ⏳ Kesim planı optimizasyonu yapılacak
- ⏳ Raporlama arayüzü oluşturulacak

---
**Son Güncelleme:** 3 Aralık 2025
**Proje Konumu:** `C:\Users\USER\PROJEVTYS\`

