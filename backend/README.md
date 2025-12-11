# Sünger Kesim Optimizasyonu - Backend API

FastAPI ile geliştirilmiş REST API backend.

## Özellikler

- ✅ FastAPI framework
- ✅ PostgreSQL veritabanı entegrasyonu
- ✅ Excel dosyası yükleme
- ✅ Optimizasyon algoritması (En az fire kesim planı)
- ✅ RESTful API endpoint'leri
- ✅ Async/await desteği
- ✅ CORS desteği

## Kurulum

```bash
cd backend
pip install -r requirements.txt
```

## Yapılandırma

`.env` dosyası oluşturun:

```env
DB_HOST=localhost
DB_NAME=sponge_optimization
DB_USER=postgres
DB_PASSWORD=irem123
DB_PORT=5432
DEBUG=True
```

## Çalıştırma

```bash
python main.py
```

veya

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API `http://localhost:8000` adresinde çalışacaktır.

API dokümantasyonu: `http://localhost:8000/docs`

## API Endpoints

### Dashboard
- `GET /api/dashboard/stats` - İstatistikler

### Siparişler
- `GET /api/orders` - Tüm siparişler
- `GET /api/orders/{id}` - Sipariş detayı
- `POST /api/orders/upload` - Excel yükleme
- `DELETE /api/orders/{id}` - Sipariş sil

### Ürünler
- `GET /api/products` - Tüm ürünler
- `GET /api/products/{id}` - Ürün detayı
- `GET /api/products/search?q=...` - Ürün ara

### Optimizasyon
- `POST /api/optimization/create` - Optimizasyon başlat
- `GET /api/optimization/session/{id}` - Session bilgisi
- `GET /api/optimization/status/{id}` - Optimizasyon durumu

### Kesim Planları
- `GET /api/cutting-plans?session_id=...` - Planlar
- `GET /api/cutting-plans/{id}` - Plan detayı

### Raporlar
- `GET /api/reports/session/{id}` - Session raporu
- `GET /api/reports/summary` - Genel özet

## Optimizasyon Algoritması

En az fire ile kesim planı oluşturma algoritması:

1. Sipariş kalemlerini boyutlarına göre sıralama
2. Kaynak blokları kullanılabilirliğe göre seçme
3. Rectangle packing algoritması ile yerleştirme
4. Fire hesaplama ve optimizasyon

## Geliştirme

- Python 3.8+
- FastAPI 0.104+
- PostgreSQL 12+

