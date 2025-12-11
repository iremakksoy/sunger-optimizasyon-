# 📦 SİPARİŞ YÜKLEME TEST KILAVUZU

## ✅ Yapılan Güncellemeler

### Backend (`backend/excel_loader_backend.py`)
- ✅ **Otomatik header bulma**: Header satırı otomatik tespit ediliyor
- ✅ **Sütun adı eşleştirme**: Farklı sütun adı varyasyonları destekleniyor
- ✅ **Detaylı hata mesajları**: Hangi sütunların eksik olduğu bildiriliyor
- ✅ **Ürün eşleştirme**: Ana Ürün Kodu ile products.stock_code eşleştirmesi
- ✅ **Detaylı sonuç raporu**: Kaç sipariş, kaç kalem yüklendi, kaç tanesi atlandı

### Frontend (`frontend/src/pages/OrderUpload.jsx`)
- ✅ **Geliştirilmiş talimatlar**: Excel formatı detaylı açıklandı
- ✅ **Yükleme sonuç raporu**: Başarılı yükleme sonrası detaylı bilgi
- ✅ **Atlanan kalemler uyarısı**: Ürün bulunamayan kalemler için uyarı

## 📋 Excel Dosyası Formatı

Excel dosyanızda şu sütunlar bulunmalıdır (sütun adları farklı varyasyonlarda olabilir):

| Gerekli Sütun | Alternatif Adlar |
|---------------|------------------|
| **Sipariş Tarihi** | Fiş Tarihi, Tarih, Sipariş Tarih |
| **Sipariş No** | Fiş No, Order No, No |
| **Cari Kodu** | Müşteri Kodu, Customer Code, Cari |
| **Cari Adı** | Müşteri Adı, Customer Name, Cari Ad |
| **Ana Ürün Kodu** | Ana Urun Kodu, Product Code, Ürün Kodu, Urun Kodu |
| **Ana Ürün Adı** | Ana Urun Adı, Product Name, Ürün Adı, Urun Adı |
| **Miktar** | Mik, Miktar, Quantity, Mik., Qty |
| **Teslim Tarihi** | (Opsiyonel) Teslim Tarih, Delivery Date |
| **Sipariş RefKo** | (Opsiyonel) RefKo, Sipariş Ref, Ref |

## 🧪 TEST ADIMLARI

### 1. Projeyi Başlat

```bash
BASLA.bat
```

Veya manuel:
- Backend: `cd backend && python main.py`
- Frontend: `cd frontend && npm run dev`

### 2. Sipariş Yükleme Sayfasına Git

1. **Tarayıcıda aç:** http://localhost:3000
2. **Sol menüden "Sipariş Yükle" sekmesine tıkla**

### 3. Excel Dosyasını Yükle

1. **Excel dosyanızı hazırlayın:**
   - Dosyanızda yukarıdaki sütunlar bulunmalı
   - Header satırı 1. satırda olabilir (otomatik bulunur)

2. **Dosyayı yükleyin:**
   - Excel dosyasını sürükle-bırak yapın
   - VEYA "Dosya seçin veya sürükleyin" alanına tıklayın

3. **Tolerans ayarlayın:**
   - Minimum Tolerans: 5 (%)
   - Maksimum Tolerans: 10 (%)
   - (Varsayılan değerler zaten ayarlı)

4. **"Siparişleri Yükle" butonuna tıklayın**

### 4. Sonuçları Kontrol Et

**Başarılı yükleme sonrası:**
- ✅ Kaç sipariş yüklendi
- ✅ Kaç sipariş kalemi yüklendi
- ✅ Kaç kalem atlandı (ürün bulunamadı)
- ⚠️ Eğer atlanan kalemler varsa uyarı mesajı

**3 saniye sonra otomatik olarak "Siparişler" sayfasına yönlendirilirsiniz**

### 5. Siparişleri Kontrol Et

1. **"Siparişler" sayfasına git**
2. **Yüklenen siparişleri görüntüle**
3. **Sipariş detaylarına tıklayarak kalemleri kontrol et**

## 🔍 BEKLENEN SONUÇLAR

### Başarılı Yükleme Örneği:

```
✅ Yükleme Başarılı

15 sipariş, 45 sipariş kalemi yüklendi (3 kalem ürün bulunamadığı için atlandı)

[15] Sipariş    [45] Sipariş Kalemi    [3] Atlanan Kalem

⚠️ 3 sipariş kalemi ürün bulunamadığı için atlandı
Bu kalemler için ürün kataloğunda (products tablosunda) ilgili stok kodları bulunmalıdır.
```

### Hata Durumları:

**Eksik Sütun:**
```
❌ Gerekli sütunlar bulunamadı: Sipariş Tarihi, Ana Ürün Kodu
Mevcut sütunlar: ...
```

**Ürün Bulunamadı:**
```
⚠️ Ürün bulunamadı: 20141BYKN_00000000000083 (Sipariş: 01100019)
```
(Bu kalem atlanır, diğerleri yüklenir)

## ⚠️ ÖNEMLİ NOTLAR

1. **Ürün Eşleştirmesi:**
   - Excel'deki "Ana Ürün Kodu" = products tablosundaki "stock_code"
   - Eşleşmeyen ürünler atlanır
   - Önce ürün kataloğunu yüklediğinizden emin olun

2. **Sipariş Numarası:**
   - Aynı sipariş numarası tekrar yüklenirse güncellenir
   - Her sipariş numarası benzersiz olmalıdır

3. **Tolerans:**
   - %5-10 tolerans: Sipariş miktarının %5'i kadar eksik veya %10'u kadar fazla teslimat yapılabilir
   - Optimizasyon sırasında bu tolerans kullanılır

4. **Teslim Tarihi:**
   - Excel'de yoksa otomatik olarak sipariş tarihinden 15 gün sonra hesaplanır

## 🐛 SORUN GİDERME

### "Gerekli sütunlar bulunamadı" hatası

1. Excel dosyanızda sütun adlarını kontrol edin
2. Sütun adları Türkçe karakterler içerebilir (Ü, ü, Ş, ş, vb.)
3. Sütun adlarında boşluk veya özel karakterler olabilir

### "Ürün bulunamadı" uyarıları

1. Ürün kataloğunu yüklediniz mi? ("Ürün Yükle" sayfası)
2. Excel'deki "Ana Ürün Kodu" ile products tablosundaki "stock_code" eşleşiyor mu?
3. Stok kodlarında büyük/küçük harf farkı var mı?

### Yükleme çok yavaş

1. Excel dosyası çok büyük olabilir
2. Backend terminal penceresini kontrol edin
3. Veritabanı bağlantısını kontrol edin

## ✅ TEST KONTROL LİSTESİ

- [ ] Excel dosyası yüklendi
- [ ] Tolerans değerleri ayarlandı
- [ ] "Siparişleri Yükle" butonuna tıklandı
- [ ] Başarı mesajı görüldü
- [ ] Sipariş sayısı doğru
- [ ] Sipariş kalemi sayısı doğru
- [ ] Atlanan kalemler varsa uyarı görüldü
- [ ] Siparişler sayfasında yüklenen siparişler görünüyor
- [ ] Sipariş detaylarında kalemler doğru

## 🎯 HIZLI TEST

1. **Excel dosyanızı hazırlayın** (test_siparis_dokumu.xlsx)
2. **Frontend'de "Sipariş Yükle" sayfasına gidin**
3. **Dosyayı sürükle-bırak yapın**
4. **"Siparişleri Yükle" butonuna tıklayın**
5. **Sonuçları kontrol edin**

**Hepsi bu kadar! 🎉**

