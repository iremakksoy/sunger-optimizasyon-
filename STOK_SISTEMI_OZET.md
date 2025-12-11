# 📦 STOK SİSTEMİ GÜNCELLEME ÖZETİ

## ✅ TAMAMLANAN DEĞİŞİKLİKLER

### 1. Backend Güncellemeleri

#### `backend/routers/stock.py`
- ✅ `StockCreate` modeli güncellendi:
  - `product_id`: **Opsiyonel** (ham süngerler için NULL olabilir)
  - `width`, `length`: **Zorunlu** (product_id yoksa)
  - `height`: Opsiyonel (varsayılan: 0)
  - `stock_code`: Opsiyonel (otomatik oluşturulabilir)
  - `notes`: Opsiyonel

- ✅ `POST /stock` endpoint'i güncellendi:
  - Hem `product_id` ile ekleme (mevcut özellik)
  - Hem de sadece boyutlarla ekleme (yeni özellik)

- ✅ `POST /stock/upload` endpoint'i tamamen yeniden yazıldı:
  - Artık product_id gerekmez
  - Sadece boyutlarla (En, Boy, Yükseklik) çalışır
  - Excel formatı: En, Boy, Yükseklik, Miktar, Stok Kodu (opsiyonel), Notlar (opsiyonel)

#### `backend/services/stock_service.py`
- ✅ `create_raw_stock()` fonksiyonu eklendi:
  - Product_id olmadan ham sünger ekleme
  - Otomatik stok kodu oluşturma: `HAM-YYYYMMDD-XXXXX`
  - Sadece boyutlar (en, boy, yükseklik) gerektirir

#### `backend/services/optimization_service.py`
- ✅ `get_available_source_products()` fonksiyonu düzeltildi:
  - **Önce ham bloklar (original)**, sonra kalan parçalar (remainder)
  - Sıralama: `0 if x['stock_type'] == 'original' else 1`

### 2. Frontend Güncellemeleri

#### `frontend/src/pages/Stock.jsx`
- ✅ Manuel ekleme formu güncellendi:
  - İki mod seçeneği:
    1. **Manuel Boyutlarla Ekle** (varsayılan, zorunlu)
    2. **Ürün Kodu ile Ekle** (opsiyonel)
  - Manuel mod için alanlar:
    - En (Width): Zorunlu
    - Boy (Length): Zorunlu
    - Yükseklik (Height): Opsiyonel (varsayılan: 0)
    - Miktar: Zorunlu
    - Stok Kodu: Opsiyonel
    - Notlar: Opsiyonel

#### `frontend/src/pages/StockUpload.jsx`
- ✅ Excel formatı açıklaması güncellendi:
  - Artık boyutlarla (En, Boy, Yükseklik) yükleme yapılıyor
  - Product_id gerekmiyor
  - Örnek Excel yapısı güncellendi

## 🎯 YENİ İŞ AKIŞI

### Ham Sünger Ekleme

#### Yöntem 1: Manuel Ekleme (Arayüz)
1. "Stok" sayfasına git
2. "Stok Ekle" butonuna tıkla
3. "Manuel Boyutlarla Ekle" modunu seç
4. En, Boy, Yükseklik (opsiyonel), Miktar gir
5. "Ekle" butonuna tıkla

#### Yöntem 2: Excel ile Yükleme
1. "Stok Yükle" sayfasına git
2. Excel dosyasını hazırla:
   - Zorunlu sütunlar: En, Boy, Miktar
   - Opsiyonel sütunlar: Yükseklik, Stok Kodu, Notlar
3. Excel dosyasını yükle

### Optimizasyon Sırası

1. **Önce ham bloklar kullanılır** (`stock_type = 'original'`)
2. **Sonra kalan parçalar kullanılır** (`stock_type = 'remainder'`)

### Kalan Parça Oluşturma

- Kesim sonrası kalan parçalar otomatik olarak `STOCK` tablosuna eklenir
- Yeni ID alır: `REMAINDER-YYYYMMDD-XXXXX`
- Sonraki optimizasyonlarda kullanılır

## 📋 EXCEL FORMATI (Yeni)

| En (Zorunlu) | Boy (Zorunlu) | Yükseklik (Opsiyonel) | Miktar (Zorunlu) | Stok Kodu (Opsiyonel) | Notlar (Opsiyonel) |
|--------------|---------------|----------------------|------------------|----------------------|-------------------|
| 120          | 180           | 3                    | 5                | HAM-001              | Yeni gelen blok   |
| 100          | 200           | 2                    | 10               |                      |                   |
| 150          | 150           | 0                    | 3                |                      | Stok kodu otomatik oluşturulacak |

## 🔄 VERİTABANI YAPISI

```sql
CREATE TABLE stock (
    id BIGSERIAL PRIMARY KEY,
    stock_code VARCHAR(100) UNIQUE,  -- HAM-YYYYMMDD-XXXXX veya REMAINDER-YYYYMMDD-XXXXX
    product_id BIGINT NULL,  -- Ham süngerler için NULL olabilir!
    stock_type VARCHAR(50) NOT NULL,  -- 'original' (ham) veya 'remainder' (kalan)
    width DECIMAL(10, 2) NOT NULL,
    length DECIMAL(10, 2) NOT NULL,
    height DECIMAL(10, 2) DEFAULT 0,
    status VARCHAR(50) DEFAULT 'available',
    ...
);
```

## ✅ ÖNEMLİ NOKTALAR

1. **Ham süngerler products tablosuyla eşleşmez**
   - Sadece boyutları (en, boy, yükseklik) vardır
   - `product_id` NULL olabilir

2. **İki ekleme yöntemi:**
   - Ürün kodu ile (products tablosundan)
   - Manuel boyutlarla (ham sünger)

3. **Optimizasyon sırası:**
   - Önce ham bloklar (`original`)
   - Sonra kalan parçalar (`remainder`)

4. **Kalan parçalar:**
   - Otomatik olarak kesim sonrası eklenir
   - Yeni ID alır
   - Sonraki optimizasyonlarda kullanılır

## 🚀 KULLANIM

### Manuel Stok Ekleme:
1. Frontend'de "Stok" sayfasına git
2. "Stok Ekle" butonuna tıkla
3. "Manuel Boyutlarla Ekle" modunu seç
4. Boyutları gir ve ekle

### Excel ile Stok Yükleme:
1. Excel dosyasını hazırla (En, Boy, Miktar zorunlu)
2. "Stok Yükle" sayfasına git
3. Excel dosyasını yükle

## 📝 NOTLAR

- Ham süngerler için stok kodu otomatik oluşturulur: `HAM-YYYYMMDD-XXXXX`
- Kalan parçalar için stok kodu otomatik oluşturulur: `REMAINDER-YYYYMMDD-XXXXX`
- Products tablosundaki ürünlerle eşleşme yoktur
- Optimizasyon önce ham blokları kullanır

