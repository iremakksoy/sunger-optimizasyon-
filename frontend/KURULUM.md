# Frontend Kurulum Talimatları

## 1. Bağımlılıkları Yükle

```bash
cd frontend
npm install
```

## 2. Ortam Değişkenlerini Ayarla

`.env` dosyası oluşturun:

```env
VITE_API_URL=http://localhost:8000/api
```

## 3. Geliştirme Modunda Çalıştır

```bash
npm run dev
```

Uygulama `http://localhost:3000` adresinde açılacaktır.

## 4. Production Build

```bash
npm run build
```

Build çıktısı `dist` klasöründe oluşacaktır.

## Özellikler

- ✅ Modern React 18 + Vite
- ✅ Tailwind CSS ile responsive tasarım
- ✅ React Router ile sayfa yönlendirme
- ✅ Axios ile API entegrasyonu
- ✅ Toast bildirimleri
- ✅ Dropzone ile dosya yükleme

## Sayfalar

- `/dashboard` - Ana sayfa ve istatistikler
- `/orders` - Sipariş listesi
- `/orders/upload` - Sipariş yükleme
- `/products` - Ürün kataloğu
- `/optimization` - Optimizasyon çalıştırma
- `/cutting-plans` - Kesim planları
- `/reports` - Raporlar

## Notlar

- Backend API hazır olmadan önce simüle edilmiş veriler kullanılıyor
- Backend hazır olduğunda `src/utils/api.js` dosyasındaki API çağrıları gerçek verilerle çalışacak

