# Sünger Kesim Optimizasyonu - Frontend

React ile geliştirilmiş modern web arayüzü.

## Özellikler

- ✅ Dashboard - Genel istatistikler
- ✅ Sipariş Yükleme - Excel dosyası yükleme
- ✅ Sipariş Listesi - Tüm siparişlerin görüntülenmesi
- ✅ Ürün Kataloğu - Ürün arama ve listeleme
- ✅ Optimizasyon - Kesim planı optimizasyonu
- ✅ Kesim Planları - Optimizasyon sonuçları
- ✅ Raporlar - Detaylı raporlar

## Kurulum

```bash
cd frontend
npm install
```

## Çalıştırma

```bash
npm run dev
```

Uygulama `http://localhost:3000` adresinde çalışacaktır.

## Build

```bash
npm run build
```

## Teknolojiler

- React 18
- React Router v6
- Tailwind CSS
- Vite
- Axios
- React Hot Toast
- Heroicons

## Backend Entegrasyonu

Backend API'yi `src/utils/api.js` dosyasında yapılandırın:

```javascript
const API_BASE_URL = 'http://localhost:8000/api'
```

