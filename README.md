# Sünger Kesim Optimizasyonu - Veritabanı Tasarımı

## Proje Hakkında

Bu proje, sünger şirketi için **en az fire ile sünger kesim planı** oluşturmayı amaçlayan bir optimizasyon sisteminin veritabanı tasarımıdır.

## Proje Yapısı

```
.
├── database_schema.sql      # PostgreSQL veritabanı şema dosyası (Ana dosya)
├── example_queries.sql      # Örnek SQL sorguları ve fonksiyonlar
├── excel_loader.py          # Excel'den veri yükleme Python scripti
├── README.md                # Bu dosya (Türkçe genel açıklama)
├── README_VERITABANI.md     # Detaylı veritabanı dokümantasyonu
└── requirements.txt         # Python bağımlılıkları
```

## Hızlı Başlangıç

### 1. Veritabanını Oluşturma

PostgreSQL'de veritabanını oluşturun ve şemayı yükleyin:

```bash
# PostgreSQL'e bağlanın
psql -U postgres

# Veritabanını oluşturun
CREATE DATABASE sponge_optimization;

# Veritabanına bağlanın
\c sponge_optimization

# Şema dosyasını çalıştırın
\i database_schema.sql
```

Windows'ta:
```cmd
psql -U postgres -d sponge_optimization -f database_schema.sql
```

### 2. Python Bağımlılıklarını Yükleme

```bash
pip install -r requirements.txt
```

### 3. Excel Dosyalarını Yükleme

`excel_loader.py` scriptini çalıştırarak Excel dosyalarından verileri yükleyin:

```bash
python excel_loader.py
```

Script sizden şunları isteyecek:
- Product Excel dosyası yolu
- Test Sipariş Dökümü Excel dosyası yolu
- Tolerans yüzdesi (min-max, örn: 5-10)

**ÖNEMLİ:** Script'i çalıştırmadan önce `excel_loader.py` dosyasındaki `DB_CONFIG` bölümündeki veritabanı bağlantı bilgilerini güncelleyin!

## Veritabanı Yapısı

### Ana Tablolar

1. **products** - Ürün kataloğu (Product Excel'den)
   - BlokEn ve BlokBoy hariç tüm sütunlar
   - `stock_code`: Siparişlerdeki "Ana Urun Kodu" ile eşleşir

2. **customers** - Müşteriler
   - Cari Kodu ve Cari Adı

3. **orders** - Siparişler
   - Sipariş bilgileri ve tolerans ayarları (%5-10)

4. **order_items** - Sipariş kalemleri
   - Her siparişteki ürünler ve miktarları

5. **optimization_sessions** - Optimizasyon seansları
   - Her optimizasyon çalıştırması

6. **cutting_plans** - Kesim planları
   - Optimizasyon sonuçları, fire bilgileri

7. **cutting_plan_items** - Kesim planı detayları
   - Her kesim planındaki kalemler

8. **cutting_plan_logs** - Kesim planı logları
   - Tüm değişikliklerin otomatik kayıtları

9. **optimization_reports** - Optimizasyon raporları
   - Detaylı optimizasyon sonuçları

10. **system_settings** - Sistem ayarları

## Özellikler

✅ **Excel Entegrasyonu**
- Product Excel'den ürün kataloğu yükleme
- Test Sipariş Dökümü'nden sipariş yükleme
- Otomatik ürün eşleştirme (Ana Urun Kodu ↔ stock_code)

✅ **Tolerans Yönetimi**
- Her sipariş için %5-10 arası esnek tolerans
- Eksik/fazla teslimat desteği

✅ **Otomatik Loglama**
- Tüm kesim planı değişiklikleri otomatik loglanır
- Trigger'lar ile otomatik timestamp güncellemeleri

✅ **Raporlama**
- Optimizasyon raporları
- Fire istatistikleri
- Detaylı görünümler (views)

✅ **Veri Bütünlüğü**
- Foreign key ilişkileri
- UNIQUE constraint'ler
- Check constraint'ler

## Excel Formatları

### Product Excel
Şu sütunlar beklenir (BlokEn ve BlokBoy hariç):
- LOGICALREF
- DRM
- Stok Kodu ⭐ (Siparişlerle eşleştirme için)
- Stok Adı
- GrupKodu
- En, Boy, Yüks.
- Birim
- DNS
- Kesim
- Renk
- Mukav.
- BlokÇıkanAdet
- Birim M

### Test Sipariş Dökümü Excel
Şu sütunlar beklenir:
- Sipariş RefKo
- Sipariş Tarihi
- Teslim Tarihi
- Sipariş No
- Cari Kodu
- Cari Adı
- Ana Urun Kodu ⭐ (Product.stock_code ile eşleşir)
- Ana Urun Adı
- Mik (Miktar)

## Örnek Kullanım

### Sipariş Detaylarını Görüntüleme

```sql
SELECT * FROM v_order_details WHERE order_id = 1;
```

### Optimizasyon Özeti

```sql
SELECT * FROM v_optimization_summary WHERE session_id = 1;
```

### Kesim Planı Detayları

```sql
SELECT 
    cp.plan_no,
    cp.waste_percentage,
    cpi.cut_width,
    cpi.cut_length,
    cpi.cut_quantity
FROM cutting_plans cp
JOIN cutting_plan_items cpi ON cp.id = cpi.cutting_plan_id
WHERE cp.optimization_session_id = 1;
```

Daha fazla örnek için `example_queries.sql` dosyasına bakın.

## Önemli Notlar

1. **BlokEn ve BlokBoy**: Product Excel'deki bu sütunlar veritabanında ayrı tutulmaz. Ancak optimizasyon sonrasında `cutting_plans` tablosunda kaynak ürün boyutları olarak kaydedilir.

2. **Eşleştirme**: Siparişlerdeki "Ana Urun Kodu", `products.stock_code` ile eşleştirilir. Eşleşmeyen ürünler uyarı verir ve atlanır.

3. **Tolerans**: Her sipariş yüklemesinde tolerans belirlenir. Varsayılan: %5 minimum, %10 maksimum.

4. **Loglama**: Tüm kesim planı değişiklikleri otomatik olarak `cutting_plan_logs` tablosuna kaydedilir.

## Sonraki Adımlar

1. ✅ Veritabanı şeması hazır
2. ✅ Excel yükleme scripti hazır
3. ⏳ Optimizasyon algoritması geliştirilmeli
4. ⏳ API/Backend katmanı oluşturulmalı
5. ⏳ Kesim planı görselleştirme yapılmalı
6. ⏳ Raporlama arayüzü geliştirilmeli

## Sorun Giderme

### Veritabanı Bağlantı Hatası
- `excel_loader.py` dosyasındaki `DB_CONFIG` ayarlarını kontrol edin
- PostgreSQL servisinin çalıştığından emin olun
- Kullanıcı yetkilerini kontrol edin

### Excel Dosyası Okunamıyor
- Dosya yolunun doğru olduğundan emin olun
- Excel dosyasının açık olmadığından emin olun
- Gerekli Python kütüphanelerinin yüklü olduğunu kontrol edin

### Ürün Eşleştirme Hatası
- Product Excel'in önce yüklendiğinden emin olun
- "Ana Urun Kodu" ile "Stok Kodu"nun aynı formatta olduğunu kontrol edin
- Excel'deki boşlukları temizleyin

## Katkıda Bulunma

Bu proje sünger kesim optimizasyonu için geliştirilmektedir. Sorularınız veya önerileriniz için lütfen iletişime geçin.

## Lisans

Bu proje özel bir projedir.

---

**Not:** Bu veritabanı tasarımı, optimizasyon algoritması geliştirilmeden önce veri modelini oluşturmak için hazırlanmıştır. Optimizasyon algoritması geliştirildikten sonra gerekirse şema güncellenebilir.

