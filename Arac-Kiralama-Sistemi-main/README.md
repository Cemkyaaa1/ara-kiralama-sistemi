# .tik premium — Araç Paylaşım Platformu

Katmanlı mimari, OOP prensipleri ve PyQt6 kullanılarak geliştirilmiş masaüstü +
mobil görünümlü araç paylaşım uygulaması. Premium siyah/altın temalı, Leaflet +
OpenStreetMap entegrasyonlu, müşteri ve admin için ayrı paneller içerir.

## Klasör Yapısı

```
arac_paylasim/
├── main.py            # Genel giriş — masaüstü Login → Admin/Müşteri yönlendirme
├── mobil.py           # Mobil giriş — telefon ölçülü pencere, sadece müşteri
├── models.py          # Veri sınıfları (Hesap, Kullanıcı, Araç, Kiralama, Hasar, …)
├── backend.py         # İş mantığı katmanı (auth, kuralları, fiyat ön-izleme, …)
├── database.py        # Kalıcı veri katmanı (SQLite)
├── demo_seed.py       # Demo veri yükleyici + katalog hizalama
├── pricing.py         # Tarife hesapları (dakikalık / günlük / km)
├── ui/                # Sunum katmanı (PyQt6 ekranları + tema)
│   ├── login.py            # Müşteri/admin girişi
│   ├── customer_panel.py   # Müşteri paneli (masaüstü + mobil mod)
│   ├── admin_panel.py      # Admin operasyon merkezi
│   ├── harita.py           # Leaflet + OSM harita widget'ı
│   ├── dialogs.py          # Araç detay diyaloğu vb.
│   ├── components.py       # Toast, EmptyState, RoundedImage, ortak yardımcılar
│   ├── destek.py           # Destek chatbot + talep oluşturma
│   ├── hasar.py            # Hasar bildirme akışı
│   ├── odeme.py            # Ödeme yöntemleri + bakiye yükleme
│   ├── onboarding.py       # İlk açılış tanıtımı
│   └── sartlar.py          # Sözleşme / şartlar metni
├── assets/araclar/    # Araç görselleri (E1-E5, S1-S5, P1-P5, V1-V5)
└── arac_paylasim.db   # SQLite veritabanı (otomatik oluşur)
```

## Çalıştırma

Gerekli kütüphaneleri kurun:

```
pip install -r requirements.txt
```

Uygulamayı başlatın:

```
python main.py        # Masaüstü — login üzerinden admin veya müşteri
python mobil.py       # Mobil — sadece müşteri girişi (telefon ölçüsü)
```

İlk açılışta `demo_seed.py` 80 araç + 30 kullanıcı + 130 kiralama + ödeme/destek/hasar
kayıtlarını otomatik olarak yükler.

### Masaüstü Giriş (`main.py`)

Açılan login ekranında kullanıcı adı + şifre girilir; rol otomatik tespit edilir:

- **Admin** girişi → `AdminPanel` (operasyon merkezi)
- **Müşteri** girişi → `CustomerPanel` (masaüstü mod)

```
admin                            şifre: admin
ata / cem / beyto / denca        şifre: 1234
```

### Mobil Giriş (`mobil.py`)

`python mobil.py` çalıştırıldığında 420×820 telefon ölçüsünde bir pencere açılır.
Bu giriş **sadece müşteri** içindir; admin denerse uyarı verir, panele
yönlendirmez. Başarılı girişten sonra `CustomerPanel` `mobile_mode=True` ile
açılır (alt nav bar, yatay kart strip'i, "Tümünü Gör" diyaloğu, profil sayfasında
"Oturum Kapat" butonu).

```
ata / cem / beyto / denca        şifre: 1234
```

Daha hızlı test için login ekranındaki **"⚡ Demo Müşteri ile Giriş"** butonu
`ata / 1234` kimliği ile tek tıkta giriş yapar. "Kayıt Ol" linki masaüstü kayıt
ekranını açar; oluşturulan hesap mobil giriş için de geçerlidir.

Profil sayfasının en altındaki **⎋ Oturum Kapat** butonu mobil moddayken
`MobilLogin`'e döner (masaüstü modda klasik `LoginScreen`'e).

## VS Code Notu

Import uyarıları alıyorsanız projeyi tek dosya olarak değil, **klasör olarak**
açın:

```
code .
```

Projedeki `pyrightconfig.json` Pylance'in `backend`, `database`, `models`,
`pricing` ve `ui` modüllerini doğru çözümlemesi için hazırlanmıştır.

## Özellikler

- **Çift mod**: Tek panel, hem masaüstü hem mobil (telefon ölçüsü) görünüm
- **Müşteri**: Araç arama, sınıf/vites/yakıt filtreleri, harita üzerinden pin seçimi,
  dakikalık veya günlük kiralama, aktif sürüş takibi, faturalama
- **Admin**: Dashboard (gelir/araç/kullanıcı stat'ları), araç CRUD, kullanıcı
  yönetimi, kiralama listesi, hasar kayıtları, destek talepleri
- **Harita**: Leaflet + OpenStreetMap (CartoDB Dark Voyager) — sınıfa göre renkli
  pinler, "yakın araçlar", "konumuma git", filtre çipleri
- **Premium tema**: Siyah/altın paleti, hover gold-glow efektleri, drop-shadow,
  ToastNotification ve EmptyState bileşenleri
- **Tarifelendirme**: Sınıfa göre saatlik/dakikalık/günlük + km × km-tarifesi,
  gece zammı, hafta sonu zammı, 24+ saat indirimi, VIP minimum süre
- **Kalıcı veri**: SQLite (auto-migrate) — araçlar, kullanıcılar, kiralamalar,
  ödemeler, destek talepleri, hasarlar, favoriler
- **Onboarding**: İlk açılışta tanıtım slaytları
- **Görsel katalog**: 20 kanonik araç modeli (Renault Clio/Megane, Fiat Egea,
  Hyundai i20, Dacia Sandero; Peugeot 308, Seat Leon, VW Golf, Toyota Corolla,
  Honda Civic; BMW 3, Audi A4, Mercedes C, Volvo S60, Skoda Superb; Mercedes
  Vito, BMW 5, Audi A6, Mercedes E, Maserati Ghibli) — `arac_id` görselle
  birebir eşleşir, demo seed'de katalog otomatik hizalanır
