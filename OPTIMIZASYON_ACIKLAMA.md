# 🔧 OPTİMİZASYON NASIL ÇALIŞACAK?

## 📋 Optimizasyon Süreci

### 1️⃣ **Sipariş Seçimi**
- Siparişler sayfasından optimizasyon için siparişler seçilir
- Birden fazla sipariş seçilebilir
- Seçilen siparişlerin kalemleri toplanır

### 2️⃣ **Tolerans Ayarı**
- Her sipariş için %5-%10 tolerans ayarlanır
- Bu tolerans eksik/fazla teslimat için kullanılır
- Minimum miktar: `miktar × (1 - tolerans%)`

### 3️⃣ **Optimizasyon Algoritması**
- **Rectangle Packing** algoritması kullanılır
- Kaynak bloklar (BlokEn × BlokBoy) üzerine ürünler yerleştirilir
- En az fire (atık) ile kesim planı oluşturulur
- Döndürme (rotation) desteği vardır

### 4️⃣ **Kesim Planları**
- Her blok için ayrı kesim planı oluşturulur
- Plan içinde her ürünün pozisyonu (x, y) belirlenir
- Fire yüzdesi hesaplanır

### 5️⃣ **Rapor**
- Optimizasyon raporu oluşturulur
- Toplam fire yüzdesi
- Kullanılan alan
- Kesim planları listesi

## 🎯 Şu Anki Durum

✅ **Hazır:**
- Backend optimizasyon algoritması
- Optimizasyon API endpoint'leri
- Kesim planı kaydetme

⚠️ **Eksik:**
- Frontend'de sipariş seçimi UI'sı
- Optimizasyon sayfasında sipariş listesi

## 🚀 Yapılacaklar

1. Optimizasyon sayfasına sipariş seçimi ekleyeceğiz
2. Siparişler listelenip seçilebilecek
3. Tolerans ayarı eklenecek
4. Optimizasyon başlatılacak

