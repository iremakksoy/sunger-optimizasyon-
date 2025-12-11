# 📋 Stok Yükleme Excel Formatı - Örnek

## ✅ Örnek Excel Tablosu

| En | Boy | Yükseklik | Miktar | Stok Kodu | Notlar |
|----|-----|-----------|--------|-----------|--------|
| 120 | 180 | 3 | 5 | HAM-001 | Yeni gelen ham blok |
| 100 | 200 | 2 | 10 | | |
| 150 | 150 | 5 | 3 | HAM-002 | Özel sipariş için |

## 📊 Minimum Gerekli Sütunlar (Örnek)

| En | Boy | Miktar |
|----|-----|--------|
| 120 | 180 | 5 |
| 100 | 200 | 10 |

**Not:** Sadece `En`, `Boy`, `Miktar` sütunları yeterlidir. Diğerleri opsiyonel.

---

## ⚠️ Önemli Notlar

1. **Ham sünger stokları** için `product_id` GEREKMEZ (products tablosundaki kodlarla eşleşmez)
2. **Sadece boyutlar** (en, boy, yükseklik) ile eklenir
3. **Miktar** sütunundaki sayı kadar stok kaydı oluşturulur
   - Örnek: Miktar = 5 → 5 adet aynı boyutta stok kaydı oluşur
4. **Stok Kodu** boş bırakılırsa otomatik oluşturulur: `HAM-YYYYMMDD-XXXXX`
5. **Yükseklik** boş bırakılırsa varsayılan olarak 0 kabul edilir

---

## 🔍 Desteklenen Sütun Adları (Büyük/Küçük Harf Duyarsız)

### En (Width)
- `En`
- `Width`
- `Genişlik`
- `En (cm)`
- `Width (cm)`

### Boy (Length)
- `Boy`
- `Length`
- `Uzunluk`
- `Boy (cm)`
- `Length (cm)`

### Yükseklik (Height) - Opsiyonel
- `Yükseklik`
- `Height`
- `Yük`
- `Yükseklik (cm)`
- `Height (cm)`

### Miktar (Quantity)
- `Miktar`
- `Quantity`
- `Adet`
- `Mik`

### Stok Kodu - Opsiyonel
- `Stok Kodu`
- `Stock Code`
- `Stock_Code`
- `Kod`

### Notlar - Opsiyonel
- `Notlar`
- `Notes`
- `Açıklama`
- `Note`

---

## 📝 Örnek Veri Tipleri

- **En, Boy, Yükseklik**: Sayısal değer (cm cinsinden)
- **Miktar**: Tam sayı (1, 2, 3, ...)
- **Stok Kodu**: Metin (string)
- **Notlar**: Metin (string)

---

## ❌ Hatalı Örnekler

❌ **Hata:** En veya Boy sütunu eksik
```
| Boy | Miktar |
|-----|--------|
| 180 | 5      |
```

❌ **Hata:** Miktar sütunu eksik
```
| En | Boy |
|----|-----|
| 120 | 180 |
```

❌ **Hata:** En veya Boy değeri 0 veya negatif
```
| En | Boy | Miktar |
|----|-----|--------|
| 0  | 180 | 5      |
| -10 | 200 | 3     |
```

---

## ✅ Doğru Örnekler

✅ **Minimum:**
```
| En | Boy | Miktar |
|----|-----|--------|
| 120 | 180 | 5 |
```

✅ **Tam:**
```
| En | Boy | Yükseklik | Miktar | Stok Kodu | Notlar |
|----|-----|-----------|--------|-----------|--------|
| 120 | 180 | 3 | 5 | HAM-001 | Test |
```

✅ **Farklı sütun adları:**
```
| Width | Length | Height | Quantity | Stock Code | Notes |
|-------|--------|--------|----------|------------|-------|
| 120 | 180 | 3 | 5 | HAM-001 | Test |
```

