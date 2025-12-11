# STOK YÖNETİMİ SİSTEMİ - DOKÜMANTASYON

## Genel Bakış

Artık projede **STOCK** tablosu kullanılarak ham bloklar ve kesimden kalan parçalar ayrı ayrı takip ediliyor. Her stok parçası benzersiz bir ID alıyor ve sonraki optimizasyonlarda kullanılabiliyor.

## Veritabanı Yapısı

### STOCK Tablosu

```sql
CREATE TABLE stock (
    id BIGSERIAL PRIMARY KEY,
    stock_code VARCHAR(100) UNIQUE,
    product_id BIGINT REFERENCES products(id),
    stock_type VARCHAR(50) NOT NULL, -- 'original' veya 'remainder'
    width DECIMAL(10, 2) NOT NULL,
    length DECIMAL(10, 2) NOT NULL,
    height DECIMAL(10, 2) NOT NULL DEFAULT 0,
    source_cutting_plan_id BIGINT REFERENCES cutting_plans(id),
    source_stock_id BIGINT REFERENCES stock(id), -- Self-reference
    status VARCHAR(50) DEFAULT 'available', -- 'available', 'reserved', 'used', 'discarded'
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Stok Tipleri

1. **`original`**: Ham bloklar (products tablosundan oluşturulan)
2. **`remainder`**: Kesimden kalan parçalar (otomatik oluşturulan, yeni ID alır)

### Stok Kodları

- **Ham bloklar**: `{PRODUCT_STOCK_CODE}-STOCK-{NUMARA}`
- **Kalan parçalar**: `REMAINDER-YYYYMMDD-XXXXX` (otomatik oluşturulur)

## Sistem Akışı

### 1. Stok Oluşturma

#### Ham Blok Oluşturma:
```python
StockService.create_stock_from_product(
    product_id=123,
    quantity=5,  # 5 adet stok oluştur
    width=200,
    length=240,
    height=50
)
```

#### Excel'den Stok Yükleme:
- Frontend'den "Stok Yükle" sayfasından Excel yüklenir
- Backend `POST /api/stock/upload` endpoint'i işler
- Products tablosundan stok oluşturulur

### 2. Optimizasyon Süreci

1. **Stok Seçimi**:
   - Önce **kesimden kalan parçalar** (`remainder`) kontrol edilir
   - Sonra **ham bloklar** (`original`) kontrol edilir
   - En uygun stok seçilir

2. **Kesim Planı Oluşturma**:
   - Seçilen stok `cutting_plans.source_stock_id` alanına kaydedilir
   - Stok durumu `reserved` → `used` olarak güncellenir

3. **Kalan Parçaları Ekleme**:
   - Kesim sonrası kalan alanlar hesaplanır
   - Her kalan parça için yeni STOCK kaydı oluşturulur:
     - `stock_type = 'remainder'`
     - `stock_code = REMAINDER-YYYYMMDD-XXXXX` (otomatik)
     - `source_cutting_plan_id` = Hangi kesim planından kaldı
     - `source_stock_id` = Hangi stoktan kesildi

### 3. Sonraki Optimizasyonlar

- Kalan parçalar (`remainder`) öncelikli kullanılır
- Sonra ham bloklar (`original`) kullanılır
- Böylece fire minimizasyonu sağlanır

## API Endpoints

### Stok Yönetimi

- `GET /api/stock` - Stok listesi (arama, filtreleme)
- `GET /api/stock/{id}` - Stok detayı
- `PUT /api/stock/{id}` - Stok güncelleme (elle)
- `POST /api/stock/upload` - Excel'den stok yükleme

### Backend Servisleri

- `StockService.get_available_stock()` - Kullanılabilir stokları getir
- `StockService.create_stock_from_product()` - Ham blok oluştur
- `StockService.create_remainder_stock()` - Kalan parça oluştur
- `StockService.use_stock()` - Stoku kullanıldı olarak işaretle

## Migration

Mevcut veritabanına STOCK tablosunu eklemek için:

```bash
psql -U postgres -d sponge_optimization -f database_migration_add_stock.sql
```

Bu script:
1. STOCK tablosunu oluşturur
2. `cutting_plans` tablosuna `source_stock_id` ekler
3. Mevcut `products.block_quantity > 0` verilerini STOCK tablosuna aktarır (opsiyonel)

## Frontend

### Stok Sayfası (`/stock`)
- Tüm stokları listeler (ham bloklar + kalan parçalar)
- Arama ve filtreleme
- Elle stok güncelleme

### Stok Yükleme Sayfası (`/stock/upload`)
- Excel dosyası yükleme
- Format: `Stok Kodu` | `Stok Miktarı`

## Önemli Notlar

1. **`products.block_quantity` artık kullanılmıyor**: 
   - Eski sistemle uyumluluk için korunuyor
   - Yeni sistemde STOCK tablosu kullanılıyor

2. **Kalan Parça Hesaplama**:
   - Şu anda basit bir algoritma kullanılıyor
   - İleride daha gelişmiş algoritmalar eklenebilir

3. **Stok Durumları**:
   - `available`: Kullanılabilir
   - `reserved`: Rezerve edilmiş (optimizasyon sırasında)
   - `used`: Kullanıldı (kesim yapıldı)
   - `discarded`: İptal edildi/silindi

## Örnek Senaryo

1. **Başlangıç**: 10 adet 200x240 ham blok stokta
2. **İlk Optimizasyon**: 
   - 8 blok kullanıldı
   - Her bloktan ortalama 20% kalan parça → 8 adet remainder oluşturuldu
3. **İkinci Optimizasyon**:
   - Önce 8 remainder parça kullanıldı
   - Sonra 2 ham blok kullanıldı
   - Yeni remainder'lar eklendi

## Geliştirmeler

İleride eklenebilecek özellikler:
- [ ] Daha gelişmiş kalan parça hesaplama algoritması
- [ ] Stok birleştirme (küçük parçaları birleştir)
- [ ] Stok raporlama ve analiz
- [ ] Stok geçmişi ve loglama

