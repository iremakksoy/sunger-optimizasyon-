# 🧪 STOCK TABLOSU SİSTEMİ TEST PLANI

## ✅ Test Adımları

### 1. Projeyi Başlat

```bash
BASLA.bat
```

Veya manuel:
- Backend: `cd backend && python main.py`
- Frontend: `cd frontend && npm run dev`

### 2. STOCK Tablosu Kontrolü

**Backend API Test:**
- http://localhost:8000/docs adresine gidin
- `/api/stock` endpoint'ini test edin
- STOCK tablosundan kayıtları getirmeli

**Frontend Test:**
- http://localhost:3000 adresine gidin
- Sol menüden "Stok" sekmesine tıklayın
- Stok listesi sayfası açılmalı (başlangıçta boş olabilir)

### 3. Ham Blok Ekleme Testi

**Yöntem 1: Frontend'den Elle Ekleme**
1. "Stok" sayfasında "Stok Ekle" butonuna tıklayın
2. Ürün arama alanına bir ürün kodu yazın (örnek: products tablosundan bir stok kodu)
3. Ürün seçin
4. Miktar girin (örnek: 5)
5. "Ekle" butonuna tıklayın
6. Başarı mesajı görünmeli
7. Stok listesinde 5 adet ham blok görünmeli

**Yöntem 2: Excel Yükleme**
1. "Stok Yükle" sayfasına gidin
2. Excel dosyası hazırlayın:
   ```
   Stok Kodu          | Stok Miktarı
   ------------------|-------------
   [Bir ürün kodu]   | 10
   ```
3. Excel dosyasını sürükle-bırak yapın
4. Yükleme başarılı olmalı
5. STOCK tablosuna 10 adet ham blok eklenmeli

### 4. Optimizasyon Testi (Kesimden Kalan Parçalar)

1. **Sipariş Yükle:**
   - "Sipariş Yükle" sayfasına gidin
   - Test sipariş Excel'ini yükleyin

2. **Optimizasyon Çalıştır:**
   - "Optimizasyon" sayfasına gidin
   - Bir veya birkaç sipariş seçin
   - Oturum adı girin
   - "Optimizasyonu Başlat" butonuna tıklayın

3. **STOCK Tablosunu Kontrol Et:**
   - Optimizasyon tamamlandıktan sonra "Stok" sayfasına gidin
   - Filtrelerden "Kalan Parça" seçin
   - Kesimden kalan parçalar görünmeli
   - Stok kodları "REMAINDER-YYYYMMDD-XXXXX" formatında olmalı

### 5. Sonraki Optimizasyon Testi

1. **Yeni bir sipariş yükleyin**
2. **Optimizasyon çalıştırın**
3. **STOCK tablosunu kontrol edin:**
   - Önce kalan parçalar kullanılmalı
   - Sonra ham bloklar kullanılmalı
   - Yeni kalan parçalar eklenecek

## 📊 Kontrol Noktaları

### Backend API Endpoint'leri

- ✅ `GET /api/stock` - Stok listesi
- ✅ `GET /api/stock/count` - Stok sayısı
- ✅ `POST /api/stock` - Yeni stok ekle
- ✅ `PUT /api/stock/{id}` - Stok güncelle
- ✅ `DELETE /api/stock/{id}` - Stok sil
- ✅ `POST /api/stock/upload` - Excel yükle

### Frontend Sayfaları

- ✅ `/stock` - Stok listesi sayfası
- ✅ `/stock/upload` - Excel yükleme sayfası
- ✅ Filtreleme (Tip, Durum)
- ✅ Arama özelliği

### Veritabanı

- ✅ STOCK tablosu mevcut
- ✅ cutting_plans.source_stock_id kolonu mevcut
- ✅ Kesimden kalan parçalar otomatik ekleniyor

## 🔍 Beklenen Sonuçlar

### Stok Listesi
- Her stok parçası ayrı bir satır
- Stok tipi gösterimi (Ham Blok / Kalan Parça)
- Durum gösterimi (Kullanılabilir / Rezerve / Kullanıldı)
- Boyut bilgileri (En x Boy x Yükseklik)

### Optimizasyon Sonrası
- Kullanılan stoklar "used" durumuna geçmeli
- Kesimden kalan parçalar "available" durumunda yeni kayıtlar olarak eklenmeli
- Kalan parçaların stok kodları otomatik oluşturulmalı

## ❌ Sorun Giderme

### STOCK tablosu boş görünüyor?
- Ham blok eklemiş misiniz?
- Excel yükleme yaptınız mı?
- Filtreler doğru mu? (Durum: "Kullanılabilir")

### Optimizasyon çalışmıyor?
- STOCK tablosunda "available" durumunda stok var mı?
- Siparişler doğru yüklendi mi?
- Backend loglarını kontrol edin

### Kalan parçalar eklenmiyor?
- Optimizasyon başarılı oldu mu?
- Backend loglarını kontrol edin
- STOCK tablosunda "remainder" tipinde kayıtlar var mı?

