# 🔄 STOCK TABLOSU MİGRASYONU - NASIL ÇALIŞTIRILIR?

## Hızlı Başlangıç

### Yöntem 1: Python Script ile (Önerilen) ⭐

1. **Terminal/CMD açın** ve proje klasörüne gidin:
   ```bash
   cd C:\Users\USER\PROJEVTYS
   ```

2. **Migration script'ini çalıştırın**:
   ```bash
   python run_migration_stock.py
   ```

3. **Bağlantı bilgilerini girin** (varsayılanları kullanmak için Enter'a basın):
   - Host: `localhost` (varsayılan)
   - Port: `5432` (varsayılan)
   - Kullanıcı: `postgres` (varsayılan)
   - Şifre: `irem123` (varsayılan)
   - Veritabanı: `sponge_optimization` (varsayılan)

4. **Script otomatik olarak**:
   - ✅ PostgreSQL bağlantısını test eder
   - ✅ Migration dosyasını okur
   - ✅ STOCK tablosunu oluşturur
   - ✅ cutting_plans tablosuna source_stock_id ekler
   - ✅ Gerekli indeksleri ve fonksiyonları ekler

### Yöntem 2: psql Komutu ile (Gelişmiş Kullanıcılar)

1. **PostgreSQL'e bağlanın**:
   ```bash
   psql -U postgres -d sponge_optimization
   ```

2. **Migration dosyasını çalıştırın**:
   ```sql
   \i database_migration_add_stock.sql
   ```

   Veya dosya içeriğini kopyalayıp yapıştırabilirsiniz.

### Yöntem 3: pgAdmin ile (Görsel Arayüz)

1. **pgAdmin'i açın**
2. **sponge_optimization** veritabanına bağlanın
3. **Tools > Query Tool** menüsünü açın
4. **`database_migration_add_stock.sql`** dosyasının içeriğini kopyalayın
5. **Query Tool'a yapıştırın** ve çalıştırın (F5)

## Migration Ne Yapar?

1. ✅ **STOCK tablosunu oluşturur**
   - Ham bloklar ve kesimden kalan parçaları tutar
   - Her stok parçası benzersiz ID alır

2. ✅ **cutting_plans tablosuna source_stock_id ekler**
   - Hangi stoktan kesim yapıldığını takip eder

3. ✅ **Gerekli indeksleri ve fonksiyonları ekler**
   - Performans için indeksler
   - Kalan parça stok kodu otomatik oluşturma fonksiyonu

4. ✅ **Mevcut block_quantity verilerini aktarır** (opsiyonel)
   - products tablosundaki block_quantity > 0 olan kayıtları STOCK tablosuna aktarır

## Kontrol

Migration başarılı oldu mu kontrol etmek için:

```sql
-- STOCK tablosunu kontrol et
SELECT COUNT(*) FROM stock;

-- cutting_plans tablosunda source_stock_id var mı?
SELECT column_name 
FROM information_schema.columns 
WHERE table_name = 'cutting_plans' 
AND column_name = 'source_stock_id';
```

## Sorun Giderme

### Hata: "psycopg2 bulunamadı"
```bash
pip install psycopg2-binary
```

### Hata: "Bağlantı hatası"
- PostgreSQL servisinin çalıştığından emin olun
- Şifrenin doğru olduğunu kontrol edin
- Host ve port bilgilerini kontrol edin

### Hata: "STOCK tablosu zaten var"
- Bu normal, migration güvenli şekilde çalışır (IF NOT EXISTS kullanır)
- Mevcut veriler korunur

## Önemli Notlar

⚠️ **Migration güvenlidir:**
- Mevcut verileri silmez
- `IF NOT EXISTS` kullanır
- Hata durumunda geri alınır (transaction)

✅ **Migration sonrası:**
- Backend'i yeniden başlatmanıza gerek yok
- Sistem otomatik olarak STOCK tablosunu kullanmaya başlar
- Mevcut optimizasyonlar etkilenmez

## Yardım

Sorun yaşıyorsanız:
1. Migration çıktısını kontrol edin
2. PostgreSQL loglarını inceleyin
3. `run_migration_stock.py` script'ini tekrar çalıştırın (güvenlidir)

