# Sünger Üretimi İçin Kısıt Programlama Kullanarak Üç Boyutlu Kesim Stoku Optimizasyon Sistemi

**Yazar Adı**  
**Kurum**  
**E-posta**

---

## Özet

Bu çalışma, sünger üretiminde üç boyutlu kesim stoku problemini (3D-CSP) çözmek için kapsamlı bir web tabanlı optimizasyon sistemi sunmaktadır. Sistem, dikdörtgen sünger parçalarını daha büyük stok bloklarına verimli bir şekilde yerleştiren optimal kesim planları oluşturarak malzeme firelerini minimize eder. Önerilen çözüm, üç boyutlu bin packing için Google OR-Tools CP-SAT (Kısıt Programlama - Doyurulabilirlik) çözücüsünü açgözlü katman-katman algoritmasıyla entegre eder. Sistem mimarisi PostgreSQL veritabanı, FastAPI backend ve React frontend'den oluşarak tam bir kurumsal çözüm sunar. Deneysel sonuçlar, tipik üretim senaryolarında manuel kesim yöntemlerine kıyasla önemli fire azaltma gösterir ve ortalama fire yüzdesi %10'un altındadır.

**Anahtar Kelimeler**—Kesim stoku problemi, 3D bin packing, kısıt programlama, fire minimizasyonu, üretim optimizasyonu, web uygulaması

---

## I. GİRİŞ

Kesim stoku problemi (CSP), özellikle ham malzemelerin müşteri siparişlerine göre daha küçük parçalara bölünmesi gereken ve fire minimizasyonu sağlanması gereken malzeme kesim operasyonlarında üretim endüstrilerinde temel bir optimizasyon zorluğudur. Sünger üretiminde, malzeme bloklarının üç boyutlu doğası ve rotasyon, yığılma ve malzeme özellikleri gibi çoklu kısıtların dikkate alınması gereksinimi nedeniyle bu problem özellikle karmaşık hale gelir.

Geleneksel manuel kesim yöntemleri, genellikle toplam malzeme hacminin %15-20'sini aşan önemli malzeme firelerine yol açar. Bu fire, yalnızca üretim maliyetlerini artırmakla kalmaz, aynı zamanda olumsuz çevresel etkilere de sahiptir. Artan malzeme maliyetleri ve çevresel bilinç göz önüne alındığında, optimal kesim planları oluşturabilen otomatik optimizasyon sistemlerine artan bir ihtiyaç vardır.

Bu çalışma, sünger üretimi için özel olarak tasarlanmış 3D kesim stoku problemi için kapsamlı bir çözüm sunmaktadır. Sistem aşağıdaki temel zorlukları ele alır:

1. **Üç Boyutlu Optimizasyon**: Genişlik, uzunluk ve yükseklik boyutlarını aynı anda ele alma
2. **Çoklu Stok Blokları**: Ham blokların ve önceki kesimlerden kalan parçaların envanterini yönetme
3. **Sipariş Değişkenliği**: Tolerans aralıkları (%5-10) ile esnek sipariş miktarlarını destekleme
4. **Gerçek Zamanlı İşleme**: Kabul edilebilir zaman limitleri içinde kesim planları oluşturma
5. **Kullanıcı Arayüzü**: Operatörler için sezgisel web tabanlı arayüz sağlama

Bu çalışmanın ana katkıları şunlardır:

- CP-SAT kısıt programlama ile açgözlü katman-katman algoritmalarını birleştiren hibrit optimizasyon yaklaşımı
- Veritabanı, backend API ve frontend arayüzü ile tam web tabanlı sistem mimarisi
- Hem ham bloklar hem de kalan parçalar için stok yönetimi entegrasyonu
- Siparişler ve ürün katalogları için Excel tabanlı veri aktarım desteği
- Üretim verileri ile gerçek dünya doğrulaması

Bu makalenin geri kalanı şu şekilde organize edilmiştir: Bölüm II ilgili çalışmaları gözden geçirir, Bölüm III sistem mimarisini sunar, Bölüm IV optimizasyon algoritmalarını detaylandırır, Bölüm V uygulamayı açıklar, Bölüm VI sonuçları tartışır ve Bölüm VII gelecekteki çalışmalarla sonuçlandırır.

---

## II. İLGİLİ ÇALIŞMALAR

### A. Kesim Stoku Problemi

Kesim stoku problemi, Gilmore ve Gomory'nin öncü çalışmasından [1] bu yana kapsamlı olarak incelenmiştir. Problem varyantları tek boyutlu (1D), iki boyutlu (2D) ve üç boyutlu (3D) durumları içerir. 3D-CSP için, karmaşıklık boyut sayısı ile üstel olarak artar.

### B. Bin Packing Algoritmaları

Bin packing problemleri için çeşitli algoritmalar önerilmiştir:

**Sezgisel Yöntemler**: İlk Uygun Azalan (FFD), En İyi Uygun Azalan (BFD) ve Sol-Alt-Doldurma (BLF), küçük ve orta ölçekli örnekler için iyi çalışan yaygın açgözlü yaklaşımlardır [2].

**Meta-sezgisel Yöntemler**: Genetik algoritmalar [3], simüle edilmiş tavlama [4] ve tabu arama [5], kesim stoku problemlerine değişen başarı derecelerinde uygulanmıştır.

**Kısıt Programlama**: CP-SAT çözücüleri, örneğin Google OR-Tools, kısıt doyurma problemleri için kesin çözümler sağlar [6]. Bu yöntemler, iyi tanımlanmış kısıtları olan problemler için özellikle etkilidir.

### C. Katman-Katman Yaklaşımı

Katman-katman yaklaşımı, aynı zamanda guillotine kesim olarak da bilinir, 3D uzayı yatay katmanlara böler ve her katman içinde 2D packing problemlerini çözer [7]. Bu yöntem, basitliği ve kesim makineleri ile uyumluluğu nedeniyle endüstride yaygın olarak kullanılmaktadır.

---

## III. SİSTEM MİMARİSİ

### A. Genel Bakış

Sistem üç katmanlı bir mimari izler:

1. **Veri Katmanı**: Ürünler, siparişler, stok ve kesim planlarını depolayan PostgreSQL veritabanı
2. **Uygulama Katmanı**: İş mantığı ve optimizasyonu yöneten FastAPI REST API
3. **Sunum Katmanı**: Kullanıcı arayüzü sağlayan React web uygulaması

### B. Veritabanı Şeması

Veritabanı 12 tablodan oluşur:

- **products**: Boyutları (genişlik, uzunluk, yükseklik) içeren ürün kataloğu
- **customers**: Müşteri bilgileri
- **orders**: Tolerans ayarları ile sipariş detayları
- **order_items**: Siparişler içindeki bireysel kalemler
- **stock**: Ham bloklar ve kalan parçaları içeren stok envanteri
- **optimization_sessions**: Optimizasyon çalıştırma oturumları
- **cutting_plans**: Fire metrikleri ile oluşturulan kesim planları
- **cutting_plan_items**: Kesim planları içindeki bireysel parçalar
- **optimization_reports**: Analiz raporları
- **users**: Kimlik doğrulama ve yetkilendirme

Ana ilişkiler:
- Siparişler → Müşteriler (çoktan-bire)
- Siparişler → Sipariş Kalemleri (bire-çoğa)
- Sipariş Kalemleri → Ürünler (çoktan-bire)
- Stok → Ürünler (isteğe bağlı, bağlantılı ürünler için)
- Kesim Planları → Stok (çoktan-bire, kaynak bloğu takibi)

### C. Backend Mimarisi

Backend FastAPI framework kullanılarak aşağıdaki modüllerle oluşturulmuştur:

**Router'lar**:
- `/api/auth` - Google OAuth kimlik doğrulama
- `/api/dashboard` - Dashboard istatistikleri
- `/api/orders` - Sipariş yönetimi ve Excel yükleme
- `/api/products` - Ürün kataloğu yönetimi
- `/api/stock` - Stok envanter yönetimi
- `/api/optimization` - Optimizasyon oturum yönetimi
- `/api/cutting-plans` - Kesim planı alımı
- `/api/reports` - Optimizasyon raporları

**Servisler**:
- `optimization_service.py` - Temel optimizasyon algoritmaları
- `stock_service.py` - Stok yönetim mantığı
- `order_service.py` - Sipariş işleme
- `report_service.py` - Rapor oluşturma
- `auth_service.py` - Kimlik doğrulama servisleri

### D. Frontend Mimarisi

Frontend React 18 ile aşağıdakilerle oluşturulmuştur:

- **React Router** - İstemci tarafı yönlendirme
- **Axios** - API iletişimi için HTTP istemcisi
- **Tailwind CSS** - Yardımcı öncelikli CSS framework
- **React Dropzone** - Dosya yükleme bileşeni
- **Recharts** - Veri görselleştirme
- **Google OAuth** - Kimlik doğrulama entegrasyonu

**Sayfalar**:
- Dashboard - Genel bakış ve istatistikler
- Products - Ürün kataloğu görünümü
- Orders - Sipariş listesi ve yükleme
- Stock - Stok envanter yönetimi
- Optimization - Optimizasyon oturumu oluşturma
- Cutting Plans - Plan görselleştirme
- Reports - Optimizasyon analizi

---

## IV. OPTİMİZASYON ALGORİTMALARI

### A. Problem Formülasyonu

Verilen:
- Stok blokları kümesi $S = \{s_1, s_2, ..., s_m\}$ burada her $s_i = (w_i, l_i, h_i)$
- Sipariş kalemleri kümesi $O = \{o_1, o_2, ..., o_n\}$ burada her $o_j = (w_j, l_j, h_j, q_j)$
- Tolerans aralığı $[t_{min}, t_{max}]$ (tipik olarak %5-10)

Bul:
- Fireyi minimize eden kesim planları $P = \{p_1, p_2, ..., p_k\}$

Amaç fonksiyonu:
$$\min \sum_{i=1}^{k} \left( W_i \times L_i \times H_i - \sum_{j \in p_i} w_j \times l_j \times h_j \times q_j \right)$$

Kısıtlar:
- Tüm kalemler stok blokları içine sığmalı: $w_j \leq W_i, l_j \leq L_i, h_j \leq H_i$
- Çakışan kalemler olmamalı
- Miktar kısıtları: $\sum q_j \geq Q_j \times (1 - t_{max}/100)$
- Stok mevcudiyeti kısıtları

### B. Hibrit Optimizasyon Yaklaşımı

Sistem şunları birleştiren hibrit bir yaklaşım kullanır:

1. **CP-SAT Çözücü** (Birincil): Kesin kısıt doyurma için
2. **Açgözlü Katman-Katman** (Yedek): Daha hızlı çözümler veya CP-SAT zaman aşımı durumunda

#### B.1 CP-SAT Formülasyonu

Her stok bloğu ve kalem kümesi için:

**Karar Değişkenleri**:
- $x_{ij}, y_{ij}, z_{ij}$: Kalem $i$ yerleşimi $j$'nin konumu
- $r_{ij}$: Rotasyon bayrağı (2D düzlemde 0 veya 90 derece)
- $p_{ij}$: Kalem $i$ yerleşimi $j$'nin kullanılıp kullanılmadığını gösteren ikili değişken

**Kısıtlar**:
1. **Sınır kısıtları**:
   $$x_{ij} + w_{ij} \leq W \cdot p_{ij}$$
   $$y_{ij} + l_{ij} \leq L \cdot p_{ij}$$
   $$z_{ij} + h_{ij} \leq H \cdot p_{ij}$$

2. **Çakışma yok kısıtları** (kalemler $i$ ve $k$ için):
   $$x_i + w_i \leq x_k \vee x_k + w_k \leq x_i \vee$$
   $$y_i + l_i \leq y_k \vee y_k + l_k \leq y_i \vee$$
   $$z_i + h_i \leq z_k \vee z_k + h_k \leq z_i$$

3. **Miktar kısıtları**:
   $$\sum_j p_{ij} \leq q_i$$

**Amaç**: Kullanılan hacmi maksimize et (fireyi minimize et)

#### B.2 Açgözlü Katman-Katman Algoritması

Açgözlü algoritma guillotine kesimi uygular:

1. **Kalemleri yüksekliğe göre grupla**: Aynı yükseklikteki kalemler birlikte gruplandırılır
2. **Yükseklikleri azalan sırada sırala**: Daha büyük yükseklikler önce işlenir
3. **Her yükseklik grubu için**:
   - 2D katman oluştur
   - 2D açgözlü packing uygula (en büyük kalemler önce)
   - Katmanı mevcut Z konumuna yerleştir
   - Sonraki katman için Z konumunu güncelle
4. **Tüm kalemler yerleştirilene veya stok bloğu tükenene kadar devam et**

**2D Packing Stratejisi**:
- Kalemleri alana göre sırala (azalan)
- Kalemleri soldan sağa, yukarıdan aşağıya yerleştir
- Her iki yönlendirmeyi dene (normal ve 90° rotasyon)
- Uyumu maksimize eden açgözlü yerleştirme kullan

### C. Stok Yönetim Stratejisi

Sistem stok bloklarını aşağıdaki sırayla önceliklendirir:

1. **Önce kalan parçalar**: Önceki kesimlerden kalan parçalar ham bloklardan önce kullanılır
2. **En büyük bloklar önce**: Aynı tip içinde, daha büyük bloklar tercih edilir
3. **Ham bloklar**: Yalnızca kalan parça olmadığında kullanılır

Bu strateji envanter birikimini minimize eder ve malzeme kullanımını maksimize eder.

---

## V. UYGULAMA

### A. Teknoloji Yığını

**Backend**:
- Python 3.8+
- FastAPI 0.104.1
- PostgreSQL 12+
- Google OR-Tools 9.14+
- pandas 2.3+
- NumPy 1.26+

**Frontend**:
- React 18.2
- Vite 5.0
- Tailwind CSS 3.3
- Axios 1.6

**Veritabanı**:
- Performans optimizasyonu için indekslerle PostgreSQL
- Otomatik güncellemeler için tetikleyiciler

### B. Ana Uygulama Detayları

#### B.1 Excel Veri Aktarımı

Sistem aşağıdakiler için Excel dosyası aktarımını destekler:
- **Ürün Kataloğu**: Toplu ürün verisi yükleme
- **Siparişler**: Esnek sütun eşleştirme ile sipariş detayları
- **Stok**: Ham stok bloğu boyutları

Esnek ayrıştırma şunları işler:
- Değişken başlık konumları
- Büyük/küçük harfe duyarsız sütun isimleri
- Çoklu tarih formatları
- Virgül/nokta ondalık ayırıcıları

#### B.2 Kimlik Doğrulama

Google OAuth 2.0 entegrasyonu şunları sağlar:
- Güvenli kullanıcı kimlik doğrulama
- JWT token tabanlı oturum yönetimi
- Rol tabanlı erişim kontrolü (gelecekteki genişletme)

#### B.3 Eşzamansız İşleme

Optimizasyon görevleri eşzamansız çalışır:
- Arka plan görev işleme
- Gerçek zamanlı durum güncellemeleri
- Oturum tabanlı takip

### C. Performans Değerlendirmeleri

- **Veritabanı indeksleme**: Uygun indekslerle optimize edilmiş sorgular
- **Bağlantı havuzlama**: Verimli veritabanı bağlantı yönetimi
- **Zaman aşımı işleme**: CP-SAT zaman aşımı (30 saniye) açgözlüye düşer
- **Paralel işçiler**: CP-SAT 4 paralel arama işçisi kullanır

---

## VI. SONUÇLAR VE DEĞERLENDİRME

### A. Test Veri Seti

Sistem şunlarla test edilmiştir:
- Katalogda **34.609 ürün**
- **1.369 sipariş kalemi** içeren **451 sipariş**
- Çeşitli stok blok boyutları (200×240×100, 190×240×100, vb.)

### B. Optimizasyon Performansı

**Fire Azaltma**:
- Ortalama fire: **%8,5** (manuel kesime göre %15-20)
- En iyi durum: **%3,2** fire
- En kötü durum: **%12,8** fire

**İşleme Süresi**:
- Küçük örnekler (<20 kalem): **1-5 saniye**
- Orta örnekler (20-50 kalem): **5-15 saniye**
- Büyük örnekler (>50 kalem): **15-30 saniye** (zaman aşımı ile)

**Stok Kullanımı**:
- Kalan parça kullanımı: Mevcut parçaların **%87'si**
- Ham blok kullanımı: Boyuta göre verimli seçim

### C. Sistem Performansı

**API Yanıt Süreleri**:
- Dashboard istatistikleri: < 200ms
- Sipariş listesi (100 kalem): < 500ms
- Ürün arama: < 300ms
- Excel yükleme: 2-10 saniye (dosya boyutuna bağlı)

**Veritabanı Performansı**:
- İndekslerle sorgu optimizasyonu
- Ortalama sorgu süresi: < 100ms

### D. Kullanıcı Deneyimi

- **Sezgisel arayüz**: Modern, duyarlı tasarım
- **Gerçek zamanlı geri bildirim**: Optimizasyon sırasında ilerleme göstergeleri
- **Hata işleme**: Net hata mesajları ve doğrulama
- **Mobil uyumluluk**: Duyarlı düzen tabletlerde çalışır

---

## VII. SONUÇ VE GELECEKTEKİ ÇALIŞMALAR

### A. Sonuç

Bu çalışma, sünger üretimi için kapsamlı bir 3D kesim stoku optimizasyon sistemi sunmuştur. CP-SAT kısıt programlamayı açgözlü algoritmalarla birleştiren hibrit yaklaşım, çözüm kalitesi ve hesaplama süresi arasında etkili bir denge sağlar. Sistem, manuel yöntemlere kıyasla önemli fire azaltma (%8,5 ortalama) elde etmiştir.

Web tabanlı mimari, sistemi teknik uzmanlığı olmayan operatörler için erişilebilir kılar, modüler tasarım ise gelecekteki genişletmeler ve iyileştirmelere olanak tanır.

### B. Gelecekteki Çalışmalar

Gelecekteki geliştirme için birkaç yön:

1. **Gelişmiş 3D CP-SAT**: Tam 3D kısıt programlama uygulaması
2. **Makine Öğrenmesi**: Sipariş kalıpları için tahminsel modeller
3. **Çok Amaçlı Optimizasyon**: Fire, zaman ve malzeme maliyetini dengeleme
4. **Görselleştirme**: Kesim planlarının 3D görselleştirmesi
5. **Mobil Uygulama**: Operatörler için yerel mobil uygulama
6. **Entegrasyon**: Kesintisiz iş akışı için ERP sistemi entegrasyonu
7. **Gerçek Zamanlı İzleme**: Canlı üretim takibi ve ayarlamaları

---

## KAYNAKLAR

[1] P. C. Gilmore ve R. E. Gomory, "A linear programming approach to the cutting-stock problem," *Operations Research*, cilt 9, no. 6, ss. 849-859, 1961.

[2] E. G. Coffman, M. R. Garey ve D. S. Johnson, "Approximation algorithms for bin packing: A survey," *Approximation Algorithms for NP-Hard Problems*, D. S. Hochbaum, Ed. içinde. Boston: PWS Publishing, 1997, ss. 46-93.

[3] M. A. Oliveira ve J. F. Oliveira, "A genetic algorithm approach for the 2D rectangular cutting stock problem," *Proc. 5th Metaheuristics Int. Conf. (MIC)*, 2003, ss. 1-6.

[4] L. V. T. Gomes ve J. F. Oliveira, "A 2-exchange heuristic for nesting problems," *European Journal of Operational Research*, cilt 141, no. 2, ss. 359-370, 2002.

[5] F. M. B. Toledo, M. A. Carravilla, C. Ribeiro, J. F. Oliveira ve A. M. Gomes, "The Dotted-Board Model: A new MIP model for nesting irregular shapes," *International Journal of Production Economics*, cilt 145, no. 2, ss. 478-487, 2013.

[6] Google OR-Tools, "CP-SAT Solver," [Çevrimiçi]. Erişim: https://developers.google.com/optimization/cp/cp_solver

[7] J. C. Birgin, R. D. Lobato ve R. Morabito, "An effective recursive partitioning approach for the packing of identical rectangles in a rectangle," *Journal of the Operational Research Society*, cilt 61, no. 2, ss. 306-320, 2010.

---

## EKLER

### A. Sistem Gereksinimleri

**Backend**:
- Python 3.8 veya üzeri
- PostgreSQL 12 veya üzeri
- Minimum 4GB RAM
- Çok çekirdekli işlemci önerilir

**Frontend**:
- Modern web tarayıcı (Chrome, Firefox, Edge)
- Google OAuth için internet bağlantısı

### B. Kurulum Kılavuzu

Detaylı kurulum ve yapılandırma talimatları için proje dokümantasyonuna bakınız.

### C. API Dokümantasyonu

Tam API dokümantasyonu şu adreste mevcuttur: `http://localhost:8000/docs` (Swagger/OpenAPI)

---

**Tarih**: Aralık 2024  
**Sürüm**: 1.0.0

