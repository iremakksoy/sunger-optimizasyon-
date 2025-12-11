# 🎯 3D Cutting Stock Problemi - Yapılacaklar

## 📋 Mevcut Durum

- ❌ Şu anda sadece **2D** (width x length) çalışıyor
- ✅ Veritabanında **height** var (products ve STOCK tablolarında)
- ❌ Algoritma **height** kullanmıyor

## 🔧 Yapılacak Değişiklikler

### 1. Models (backend/models.py)
- [ ] `CuttingPlan` modeline `source_height` ekle
- [ ] `CuttingPlanItem` modeline `position_z` ekle
- [ ] `CuttingPlanItem` modeline `cut_height` ekle

### 2. Database Schema
- [ ] `cutting_plans` tablosuna `source_height` kolonu ekle
- [ ] `cutting_plan_items` tablosuna `position_z` kolonu ekle
- [ ] `cutting_plan_items` tablosuna `cut_height` kolonu ekle

### 3. Optimization Service (backend/services/optimization_service.py)
- [ ] `optimize_cutting` fonksiyonunu height ile güncelle
- [ ] `_pack_items` fonksiyonuna `block_height` parametresi ekle
- [ ] `_pack_items_cp_sat` fonksiyonunu 3D için güncelle (z ekseni)
- [ ] `_pack_items_greedy` fonksiyonunu 3D için güncelle
- [ ] Waste hesaplamasını **volume** (hacim) olarak yap (area yerine)

### 4. CP-SAT 3D Bin Packing
- [ ] Z ekseni değişkenleri ekle
- [ ] 3D non-overlapping constraints
- [ ] 3D rotation (6 yön: x, y, z eksenlerinde döndürme)
- [ ] Volume-based waste minimization

### 5. Database Migration
- [ ] Migration scripti oluştur (cutting_plans ve cutting_plan_items için)

---

## 📐 3D Cutting Stock Problemi

### Boyutlar
- **Blok:** width x length x height
- **Ürün:** width x length x height

### Kesim Türü
- **Guillotine Cutting:** X, Y, Z eksenlerinde dik kesim
- Her eksende dik kesim yapılır (free-form değil)

### Optimizasyon Hedefi
- **Minimize waste volume:** Kullanılmayan hacmi minimize et
- **Maximize usage:** Yerleştirilen ürün hacmini maksimize et

---

## 🔄 Algoritma Akışı

1. **Stok blokları al** (width x length x height)
2. **Sipariş kalemleri al** (width x length x height)
3. **Her blok için 3D packing yap:**
   - CP-SAT ile 3D bin packing
   - Rotation desteği (6 yön)
   - Non-overlapping (3D)
4. **Waste hesapla** (volume = width x length x height)
5. **Kalan parçaları STOCK'a ekle** (3D)

---

**Şimdi başlayalım!** 🚀

