# 🧪 STOCK TABLOSU SİSTEMİ TEST KILAVUZU

## ✅ Hazırlık Kontrolü

- ✅ STOCK tablosu oluşturuldu
- ✅ Backend router'ları hazır
- ✅ Frontend sayfaları hazır
- ✅ Optimizasyon entegrasyonu tamamlandı

## 🚀 PROJEYİ BAŞLAT

### Yöntem 1: Otomatik (Önerilen)

```bash
BASLA.bat
```

Bu script otomatik olarak:
- Backend'i başlatır (http://localhost:8000)
- Frontend'i başlatır (http://localhost:3000)
- İki ayrı pencere açar

### Yöntem 2: Manuel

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

## 📋 TEST ADIMLARI

### Test 1: STOCK Tablosunu Görüntüleme

1. **Tarayıcıda aç:** http://localhost:3000
2. **Sol menüden "Stok" sekmesine tıkla**
3. **Beklenen:** Stok listesi sayfası açılmalı (başlangıçta boş)

### Test 2: Ham Blok Ekleme (Elle)

1. **"Stok" sayfasında "Stok Ekle" butonuna tıkla**
2. **Ürün arama:**
   - Arama kutusuna bir ürün kodu yaz (örnek: products tablosundan bir stok kodu)
   - Arama sonuçlarından bir ürün seç
3. **Miktar gir:** Örnek: 5
4. **"Ekle" butonuna tıkla**
5. **Beklenen:**
   - ✅ Başarı mesajı görünmeli
   - ✅ Stok listesinde 5 adet "Ham Blok" görünmeli
   - ✅ Tip: "Ham Blok" (mavi badge)
   - ✅ Durum: "Kullanılabilir" (yeşil badge)

### Test 3: Excel'den Stok Yükleme

1. **Excel dosyası hazırla:**
   ```
   Stok Kodu              | Stok Miktarı
   ----------------------|-------------
   [Bir ürün stok kodu]  | 10
   ```

2. **"Stok Yükle" sayfasına git**
3. **Excel dosyasını sürükle-bırak yap**
4. **Beklenen:**
   - ✅ Yükleme başarılı mesajı
   - ✅ STOCK tablosuna 10 adet ham blok eklenmeli

### Test 4: Optimizasyon ile Kalan Parça Oluşturma

1. **Sipariş Yükle:**
   - "Sipariş Yükle" sayfasına git
   - Test sipariş Excel'ini yükle

2. **Optimizasyon Çalıştır:**
   - "Optimizasyon" sayfasına git
   - Bir veya birkaç sipariş seç
   - Oturum adı gir
   - "Optimizasyonu Başlat" butonuna tıkla
   - Optimizasyonun tamamlanmasını bekle

3. **Kalan Parçaları Kontrol Et:**
   - "Stok" sayfasına git
   - **Filtreler:**
     - Tip: "Kalan Parça" seç
     - Durum: "Kullanılabilir" bırak
   - "Ara" butonuna tıkla

4. **Beklenen:**
   - ✅ Kesimden kalan parçalar görünmeli
   - ✅ Stok kodları "REMAINDER-YYYYMMDD-XXXXX" formatında olmalı
   - ✅ Tip: "Kalan Parça" (sarı badge)
   - ✅ Durum: "Kullanılabilir"
   - ✅ Kullanılan stoklar "Kullanıldı" durumunda olmalı

### Test 5: Sonraki Optimizasyonda Kalan Parçaların Kullanılması

1. **Yeni bir sipariş yükle**
2. **Optimizasyon çalıştır**
3. **STOCK tablosunu kontrol et:**
   - Önce "Kalan Parça" tiplerinden kesim yapılmalı
   - Yeni kalan parçalar eklenecek

## 🔍 KONTROL NOKTALARI

### Backend API Test

**http://localhost:8000/docs** adresinde:

1. **GET /api/stock** - Stok listesini getir
   - Parametreler: `stock_type`, `status`, `search`
   - Response: STOCK tablosundan kayıtlar

2. **POST /api/stock** - Yeni stok ekle
   ```json
   {
     "product_id": 123,
     "quantity": 5
   }
   ```

3. **GET /api/stock/count** - Stok sayısı

### Frontend Sayfaları

- ✅ `/stock` - Stok listesi
- ✅ `/stock/upload` - Excel yükleme
- ✅ Filtreleme çalışıyor mu?
- ✅ Arama çalışıyor mu?
- ✅ Badge'ler doğru görünüyor mu?

## 📊 BEKLENEN SONUÇLAR

### Stok Listesi Sayfası

| Stok Kodu | Ürün | Tip | Boyutlar | Durum |
|-----------|------|-----|----------|-------|
| URUN001-STOCK-1 | URUN001 | Ham Blok | 200x240x50 | Kullanılabilir |
| REMAINDER-20250125-00001 | - | Kalan Parça | 100x120x50 | Kullanılabilir |

### Optimizasyon Sonrası

- ✅ Kullanılan stoklar "Kullanıldı" durumuna geçmeli
- ✅ Kesimden kalan parçalar "Kullanılabilir" durumunda yeni kayıtlar olmalı
- ✅ Kalan parçaların stok kodları otomatik oluşturulmalı

## ❌ SORUN GİDERME

### STOCK tablosu boş görünüyor?

1. Ham blok eklediniz mi? ("Stok Ekle" butonu)
2. Excel yükleme yaptınız mı?
3. Filtreler doğru mu? (Durum: "Kullanılabilir" veya "all")

### Backend hata veriyor?

1. Backend terminal penceresini kontrol edin
2. Hata mesajlarını okuyun
3. STOCK tablosu mevcut mu? (`python check_stock_table.py`)

### Frontend hata veriyor?

1. Frontend terminal penceresini kontrol edin
2. Browser console'u açın (F12)
3. Hata mesajlarını okuyun
4. Backend çalışıyor mu? (http://localhost:8000/health)

### Optimizasyon çalışmıyor?

1. STOCK tablosunda "available" durumunda stok var mı?
2. Siparişler doğru yüklendi mi?
3. Backend loglarını kontrol edin

## 🎯 HIZLI TEST

**En hızlı test için:**

1. **Stok Ekle:**
   - Stok sayfasında "Stok Ekle" → Ürün seç → Miktar: 5 → Ekle

2. **Sipariş Yükle ve Optimizasyon:**
   - Sipariş yükle → Optimizasyon çalıştır

3. **Kalan Parçaları Kontrol Et:**
   - Stok sayfasında → Tip: "Kalan Parça" → Ara

**Hepsi bu kadar! 🎉**

