# 🚀 OPTİMİZASYON NASIL KULLANILIR?

## 📋 Adım Adım Kullanım

### 1️⃣ **Optimizasyon Sayfasına Gidin**
- Sol menüden **"Optimizasyon"** seçin
- VEYA direkt: http://localhost:3000/optimization

### 2️⃣ **Siparişleri Seçin**
- Sayfada tüm siparişler listelenir
- Optimizasyona dahil etmek istediğiniz siparişleri seçin
- Birden fazla sipariş seçebilirsiniz
- "Tümünü Seç" ile hepsini seçebilirsiniz

### 3️⃣ **Oturum Adı Girin (Opsiyonel)**
- Oturum adı otomatik oluşturulur (örn: "Optimizasyon - 04.12.2025")
- İsterseniz özel bir isim yazabilirsiniz

### 4️⃣ **Optimizasyonu Başlatın**
- **"Optimizasyonu Başlat"** butonuna tıklayın
- Optimizasyon arka planda çalışmaya başlar

### 5️⃣ **Sonuçları Görüntüleyin**
- Otomatik olarak **"Kesim Planları"** sayfasına yönlendirilirsiniz
- Optimizasyon tamamlandığında kesim planları görüntülenir

## 🔧 Optimizasyon Algoritması

### Nasıl Çalışır?

1. **Sipariş Kalemlerini Toplar**
   - Seçilen siparişlerin tüm kalemlerini alır
   - Her kalemin boyutunu (En × Boy) kontrol eder
   - Tolerans ile minimum miktarı hesaplar

2. **Kaynak Blokları Seçer**
   - Products tablosundan kullanılabilir blokları alır
   - BlokEn × BlokBoy boyutlarındaki bloklar

3. **Rectangle Packing Yapar**
   - Her blok üzerine ürünleri yerleştirir
   - En az fire (atık) ile yerleştirme yapar
   - Ürünleri döndürerek (90 derece) daha iyi yerleştirme dener

4. **Kesim Planları Oluşturur**
   - Her blok için ayrı plan oluşturur
   - Her ürünün pozisyonunu (x, y) belirler
   - Fire yüzdesini hesaplar

5. **Rapor Oluşturur**
   - Toplam fire yüzdesi
   - Kullanılan alan
   - Kesim planları listesi

## 📊 Tolerans Ayarı

- Her sipariş için **%5-%10 tolerans** ayarlanır
- Bu tolerans sipariş yüklenirken belirlenir
- Optimizasyon minimum miktarı hesaplar: `miktar × (1 - tolerans%)`

Örnek:
- Sipariş miktarı: 100 adet
- Tolerans: %10
- Minimum miktar: 90 adet (100 × 0.90)

## ✅ Özellikler

- ✅ Birden fazla sipariş seçebilme
- ✅ Otomatik oturum adı oluşturma
- ✅ Arka planda optimizasyon çalıştırma
- ✅ Rectangle Packing algoritması
- ✅ Döndürme (rotation) desteği
- ✅ Fire yüzdesi optimizasyonu
- ✅ Kesim planı görselleştirme

## 🎯 Sonuç

Optimizasyon tamamlandığında:
- Kesim planları görüntülenir
- Her plan için fire yüzdesi gösterilir
- Ürün pozisyonları belirlenir
- Rapor oluşturulur

---

**Hazır!** Artık optimizasyon sayfasında sipariş seçip optimizasyon yapabilirsiniz!

