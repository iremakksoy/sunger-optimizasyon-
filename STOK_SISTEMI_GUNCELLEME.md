# 📦 STOK SİSTEMİ GÜNCELLEME PLANI

## 🎯 Hedef

Ham süngerler products tablosundaki kodlarla **eşleşmez**. Sadece **boyutları** (en, boy, yükseklik) ile eklenebilmelidir.

## ✅ Yapılacak Değişiklikler

### 1. Backend - Models (`backend/models.py`)
- `StockCreate` modelini güncelle:
  - `product_id`: **Opsiyonel** (ham süngerler için NULL olabilir)
  - `width`, `length`, `height`: **Zorunlu** (ham süngerler için)
  - `stock_code`: **Opsiyonel** (otomatik oluşturulabilir)

### 2. Backend - StockService (`backend/services/stock_service.py`)
- Yeni fonksiyon: `create_raw_stock()` - product_id olmadan ham sünger ekleme
- Mevcut `create_stock_from_product()` fonksiyonu korunacak (ürün kodu ile ekleme için)

### 3. Backend - Router (`backend/routers/stock.py`)
- POST endpoint'i güncelle:
  - Hem `product_id` ile ekleme (mevcut)
  - Hem de sadece boyutlarla ekleme (yeni)

### 4. Backend - Excel Yükleme (`backend/routers/stock.py`)
- Excel formatı güncelle:
  - Stok Kodu: **Opsiyonel**
  - En (width): **Zorunlu**
  - Boy (length): **Zorunlu**
  - Yükseklik (height): **Opsiyonel** (varsayılan: 0)
  - Miktar: **Zorunlu**

### 5. Frontend - Stock Ekleme (`frontend/src/pages/Stock.jsx`)
- İki mod:
  1. **"Ürün Kodu ile Ekle"** (mevcut, opsiyonel)
  2. **"Manuel Boyutlarla Ekle"** (yeni, zorunlu)
- Form alanları:
  - En (width): Zorunlu
  - Boy (length): Zorunlu
  - Yükseklik (height): Opsiyonel (varsayılan: 0)
  - Miktar: Zorunlu
  - Notlar: Opsiyonel

### 6. Optimizasyon Algoritması (`backend/services/optimization_service.py`)
- Zaten `stock_type ASC` ile sıralanıyor (önce 'original', sonra 'remainder')
- Kontrol edilmeli: Önce ham bloklar kullanılmalı

## 📋 Excel Formatı (Yeni)

### Ham Sünger Yükleme Excel'i:

| Stok Kodu (Opsiyonel) | En (Width) | Boy (Length) | Yükseklik (Height) | Miktar | Notlar (Opsiyonel) |
|----------------------|------------|--------------|-------------------|--------|-------------------|
| HAM-001              | 120        | 180          | 3                 | 5      | Yeni gelen ham blok |
| HAM-002              | 100        | 200          | 2                 | 10     |                    |
|                       | 150        | 150          | 5                 | 3      | Stok kodu otomatik oluşturulacak |

## 🔄 İş Akışı

1. **Ham Sünger Gelir:**
   - Firma yöneticisi manuel veya Excel ile sisteme ekler
   - Sadece boyutlar gerekli (en, boy, yükseklik)
   - product_id NULL olur

2. **Optimizasyon Çalışır:**
   - Önce ham bloklar (`stock_type = 'original'`) kullanılır
   - Sonra kalan parçalar (`stock_type = 'remainder'`) kullanılır

3. **Kesim Yapılır:**
   - Kalan parçalar otomatik olarak `STOCK` tablosuna eklenir (zaten var)

4. **Kalan Parçalar:**
   - Otomatik olarak yeni ID alır
   - `REMAINDER-YYYYMMDD-XXXXX` kodu ile kaydedilir
   - Sonraki optimizasyonlarda kullanılır

