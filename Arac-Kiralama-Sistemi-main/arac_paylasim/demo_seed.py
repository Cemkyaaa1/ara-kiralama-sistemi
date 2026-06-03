# ============================================================
#   demo_seed.py — Final Demo Veri Yükleyicisi
#
#   Backend'in __init__'inde çağrılır. Sentinel dosyası
#   .demo_seeded varsa hiçbir şey yapmaz.
#   Yoksa ilişkili (mantıklı) demo veri üretir:
#     - 80 araç (40 eco / 20 standart / 15 premium / 5 vip)
#     - 30 kullanıcı (mevcut 4 + 26 yeni)
#     - 130 kiralama (4 aktif + 126 geçmiş)
#     - 125 ödeme (geçmişlerin büyük çoğunluğu paid)
#     - 6 destek talebi (3 açık + 3 çözüldü)
#     - 8 hasar bildirimi (karışık durum)
#
#   Backend / class yapısına dokunulmaz. Sadece insert eder.
# ============================================================

import os
import random
import hashlib
from datetime import datetime, timedelta

SENTINEL = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    ".demo_seeded"
)


# ── Marka/model katalogu ─────────────────────────────────────
# Katalogdaki her satır, assets/araclar/{prefix}{n}.jpg ile birebir
# eşleşir. n. sıradaki marka/model, n. görseldeki araca aittir.
# Katalogda olmayan marka/model olmaz — gözle yapılan eşleştirme
# kullanıcının verdiği görsel havuzuna sadık kalmak için zorunlu.
#
# Mapping (prefix + 1-based index → görsel):
#   E1 Renault Clio    │ S1 Peugeot 308     │ P1 BMW 3 Serisi    │ V1 Mercedes Vito
#   E2 Renault Megane  │ S2 Seat Leon       │ P2 Audi A4         │ V2 BMW 5 Serisi
#   E3 Fiat Egea       │ S3 Volkswagen Golf │ P3 Mercedes C Ser. │ V3 Audi A6
#   E4 Hyundai i20     │ S4 Toyota Corolla  │ P4 Volvo S60       │ V4 Mercedes E Ser.
#   E5 Dacia Sandero   │ S5 Honda Civic     │ P5 Skoda Superb    │ V5 Maserati Ghibli
KATALOG = {
    "E": [
        ("Renault", "Clio"),
        ("Renault", "Megane"),
        ("Fiat",    "Egea"),
        ("Hyundai", "i20"),
        ("Dacia",   "Sandero"),
    ],
    "S": [
        ("Peugeot",     "308"),
        ("Seat",        "Leon"),
        ("Volkswagen",  "Golf"),
        ("Toyota",      "Corolla"),
        ("Honda",       "Civic"),
    ],
    "P": [
        ("BMW",      "3 Serisi"),
        ("Audi",     "A4"),
        ("Mercedes", "C Serisi"),
        ("Volvo",    "S60"),
        ("Skoda",    "Superb"),
    ],
    "V": [
        ("Mercedes", "Vito"),
        ("BMW",      "5 Serisi"),
        ("Audi",     "A6"),
        ("Mercedes", "E Serisi"),
        ("Maserati", "Ghibli"),
    ],
}

def _katalog_marka_model(prefix: str, no: int):
    """1-tabanlı no için (marka, model) döndürür. Havuz dönerek tekrar eder."""
    havuz = KATALOG.get(prefix.upper(), KATALOG["S"])
    return havuz[(no - 1) % len(havuz)]


def _katalog_gorsel_id(prefix: str, no: int) -> str:
    """1-tabanlı no için kanonik görsel ID'si (E/S/P/V + 1..5)."""
    return f"{prefix.upper()}{((no - 1) % 5) + 1}"


def _rng_for(arac_id: str) -> random.Random:
    """ID'ye göre deterministic random."""
    return random.Random(int(hashlib.md5(arac_id.encode()).hexdigest()[:8], 16))


def _ist_konum(rng):
    """İstanbul içi rastgele KARADA lat/lon — semt çapaları + jitter."""
    # Karada — Boğaz/Marmara/Haliç sularına düşmemesi için iç kesimlerde
    # konumlanmış semt çapaları. Önceki geniş rastgele dağılım (±0.09 / ±0.15)
    # araçların önemli bir kısmını denize bırakıyordu.
    anchors = [
        (41.0369, 28.9856), (41.0339, 28.9778), (41.0540, 28.9876),
        (41.0654, 28.9942), (41.0810, 29.0150), (41.1093, 29.0188),
        (41.0814, 29.0339), (41.0428, 29.0063), (41.0235, 29.0133),
        (40.9905, 29.0234), (40.9870, 29.0560), (40.9534, 29.0925),
        (40.9810, 28.8730), (41.0095, 28.9050), (41.0420, 28.9300),
        (41.0605, 28.8895), (41.0335, 28.9510), (41.0250, 28.9610),
        (41.0410, 28.9450), (41.0700, 28.9600), (41.0095, 29.0400),
        (41.0000, 29.0820), (40.9920, 29.1320),
    ]
    a_lat, a_lon = rng.choice(anchors)
    base_lat = a_lat + (rng.random() - 0.5) * 0.0036  # ±200m
    base_lon = a_lon + (rng.random() - 0.5) * 0.0036
    return round(base_lat, 6), round(base_lon, 6)


# ── Kullanıcı isimleri ─────────────────────────────────────
ADLAR = [
    "Mehmet", "Ahmet", "Ayşe", "Fatma", "Mustafa", "Hatice", "Hüseyin",
    "Emine", "Ali", "Zeynep", "İbrahim", "Elif", "Hasan", "Meryem",
    "Yusuf", "Sema", "Murat", "Selin", "Onur", "Berna", "Ozan",
    "Esra", "Tolga", "Pınar", "Volkan", "Deniz", "Cenk", "İrem",
    "Burak", "Ezgi", "Levent", "Buse",
]
SOYADLAR = [
    "Yılmaz", "Kaya", "Demir", "Çelik", "Şahin", "Yıldız", "Yıldırım",
    "Öztürk", "Aydın", "Özdemir", "Arslan", "Doğan", "Kılıç", "Aslan",
    "Çetin", "Kara", "Koç", "Kurt", "Özkan", "Şimşek", "Polat",
    "Aksoy", "Erdem", "Avcı", "Bulut", "Eren", "Güneş",
]


# ── Destek konuları ─────────────────────────────────────────
DESTEK_KONULARI = [
    ("Ödeme yapamıyorum",
     "Kayıtlı kartım reddediliyor, dakikalardır deniyorum."),
    ("Araç kilitli kaldı",
     "Aracın kapılarını uygulamadan açamıyorum, müsait diyor ama açmıyor."),
    ("Yakıt göstergesi yanlış",
     "Aracı aldığımda %78 görünüyordu ama gerçekte yarım depo bile yok."),
    ("Faturamı bulamıyorum",
     "Geçen haftaki kiralamamın faturası nereden indirilebilir?"),
    ("Kampanyadan yararlanamadım",
     "Hafta içi %50 indirim kampanyası hesabımda görünmedi."),
    ("Hesap bilgilerimi güncellemek istiyorum",
     "Telefon numaramı değiştirdim, profilden güncelleyemedim."),
]


# ── Hasar açıklamaları ──────────────────────────────────────
HASAR_ACIKLAMALARI = [
    "Sol arka kapıda küçük çizik mevcut, kiralama öncesi tespit ettim.",
    "Ön tampon altında hafif bir vuruk var, fotoğrafladım.",
    "Sağ aynada kırık tespit ettim, sürüş öncesi mevcuttu.",
    "Sağ ön çamurlukta boya çatlağı var.",
    "İç döşemede bir leke fark ettim.",
    "Park yardımı sensörü uyarı veriyor, çalışmıyor olabilir.",
    "Cam sileceği lastiği eskimiş, yağmurda yetersiz.",
    "Lastik basıncı düşük uyarısı geldi.",
]


def _datetime_str(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S")


# ============================================================
#   KATALOG HİZALAMA — DB'deki mevcut araçları yeni katalogla
#   senkronize eder. Sentinel'den bağımsız, her başlatmada çalışır.
#   Yalnızca E#/S#/P#/V# desenli ID'lere müdahale eder; admin'in
#   eklediği özel ID'ler (örn. "EX1") dokunulmadan bırakılır.
# ============================================================
def katalog_hizala(db) -> int:
    """
    Mevcut araçların marka/model/gorsel/sinif/tur alanlarını,
    arac_id'ye göre kanonik katalogla eşleştirir.
    Returns: güncellenen kayıt sayısı.
    """
    import re
    import sqlite3

    desen = re.compile(r"^([ESPV])(\d+)$")
    sinif_map = {"E": "eco", "S": "standart", "P": "premium", "V": "vip"}
    guncellenen = 0

    araclar = db.tum_araclar()
    # database.py içindeki bağlantı yönetimine dokunmadan, tek seferlik
    # kendi bağlantımızı kuruyoruz (UPDATE doğrudan).
    db_path = getattr(db, "_VeriTabani__db_adi", None) or \
              getattr(db, "_VeriTabani__db_path", None) or \
              getattr(db, "db_path", None)
    if db_path is None:
        return 0

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    for a in araclar:
        m = desen.match(a.arac_id)
        if not m:
            continue
        prefix, no_str = m.group(1), m.group(2)
        no = int(no_str)
        marka, model = _katalog_marka_model(prefix, no)
        gorsel = f"{_katalog_gorsel_id(prefix, no)}.jpg"
        sinif  = sinif_map[prefix]
        # Vito (V*1) Minivan, kalan VIP'ler ve standart sınıflar Otomobil
        if prefix == "V" and no % 5 == 1:
            tur = "Minivan"
        else:
            tur = "Otomobil"

        cur.execute(
            "UPDATE araclar SET marka = ?, model = ?, gorsel = ?, "
            "sinif = ?, tur = ? WHERE arac_id = ?",
            (marka, model, gorsel, sinif, tur, a.arac_id),
        )
        if cur.rowcount > 0:
            guncellenen += 1
    conn.commit()
    conn.close()
    return guncellenen


# ============================================================
#   ANA SEED FONKSİYONU
# ============================================================
def seed_demo_data(db, force: bool = False) -> dict:
    """
    Demo veriyi DB'ye yükler. Sentinel varsa atlar.
    Returns: oluşturulan kayıt sayıları sözlüğü.
    """
    if not force and os.path.exists(SENTINEL):
        return {"skipped": True}

    sayilar = {
        "araclar": 0, "kullanicilar": 0,
        "kiralamalar": 0, "hasarlar": 0, "destek": 0,
    }

    # ── 1) ARAÇLAR ─────────────────────────────────────────
    mevcut = {a.arac_id for a in db.tum_araclar()}
    # Mevcut ID öneklerini koru: E#, S#, P#, V#
    # Katalogda 5 kanonik model var, ama her sınıfta bol araç olsun:
    # 40 eco (E1-E40), 20 standart (S1-S20), 15 premium (P1-P15), 5 vip (V1-V5)
    sinif_plan = [
        ("eco",      40, "E"),
        ("standart", 20, "S"),
        ("premium",  15, "P"),
        ("vip",       5, "V"),
    ]

    for sinif, hedef, prefix in sinif_plan:
        for i in range(1, hedef + 1):
            aid = f"{prefix}{i}"
            if aid in mevcut:
                continue
            rng = _rng_for(aid)
            marka, model = _katalog_marka_model(prefix, i)
            gorsel_id = _katalog_gorsel_id(prefix, i)  # E1-E5 / S1-S5 / ...
            km = rng.randint(5_000, 120_000)
            yakit = rng.choice(["Benzin", "Dizel", "Hibrit", "Elektrik"])
            vites = rng.choice(["Manuel", "Otomatik"]) if sinif == "eco" else "Otomatik"
            koltuk = 8 if sinif == "vip" and rng.random() < 0.4 else \
                     7 if sinif == "vip" else \
                     5
            # Vito (V1) ve diğer VIP'ler farklı tip; Vito = Minivan
            if prefix == "V" and i % 5 == 1:
                tur = "Minivan"
            else:
                tur = "Otomobil"
            puan = round(rng.uniform(4.0, 5.0), 1)
            lat, lon = _ist_konum(rng)
            gunluk_baz = {
                "eco": 2_500, "standart": 4_000,
                "premium": 8_000, "vip": 16_000,
            }[sinif]
            try:
                db.arac_ekle(
                    aid, tur, marka, model, km, sinif,
                    vites=vites, yakit=yakit, koltuk=koltuk,
                    puan=puan, aciklama=f"{marka} {model} — {sinif.upper()} sınıfı.",
                    gunluk_fiyat=float(gunluk_baz),
                    enlem=lat, boylam=lon,
                    gorsel=f"{gorsel_id}.jpg",
                )
                sayilar["araclar"] += 1
            except Exception:
                pass  # zaten varsa devam

    # ── 2) KULLANICILAR ────────────────────────────────────
    mevcut_kul = {k.kullanici_id for k in db.tum_kullanicilar()}
    hedef_kul = 30
    eklenecek = max(0, hedef_kul - len(mevcut_kul))
    rng_kul = random.Random(42)
    next_id = max(
        [int(k.kullanici_id[1:])
         for k in db.tum_kullanicilar()
         if k.kullanici_id.startswith("K") and k.kullanici_id[1:].isdigit()],
        default=0,
    )
    for _ in range(eklenecek):
        next_id += 1
        kid = f"K{next_id}"
        ad = f"{rng_kul.choice(ADLAR)} {rng_kul.choice(SOYADLAR)}"
        ehliyet = f"B{rng_kul.randint(10000, 99999)}"
        tel = f"05{rng_kul.randint(30, 59)} {rng_kul.randint(100, 999)} {rng_kul.randint(10, 99)} {rng_kul.randint(10, 99)}"
        kuladi = f"u{next_id}"
        try:
            db.kullanici_ekle(
                kid, ad, ehliyet,
                kullanici_adi=kuladi, sifre="1234",
                telefon=tel, rol="kullanici",
            )
            sayilar["kullanicilar"] += 1
        except Exception:
            pass

    # ── 3) KİRALAMALAR + ÖDEMELER ──────────────────────────
    kiralamalar_var = len(db.tum_kiralamalar())
    if kiralamalar_var < 100:
        # 130 kayıt: 4 aktif + 126 geçmiş
        araclar = db.tum_araclar()
        kullanicilar = [k for k in db.tum_kullanicilar()
                        if k.kullanici_id.startswith("K")]
        rng_k = random.Random(7)

        # Geçmiş kiralamalar: 126 adet (son 90 gün dağılımı)
        sinif_dk_fiyat = {"eco": 9.45, "standart": 12.95,
                         "premium": 15.95, "vip": 18.95}
        sinif_km_fiyat = {"eco": 26.99, "standart": 29.99,
                         "premium": 32.99, "vip": 36.99}
        sinif_gunluk = {"eco": 2_500, "standart": 4_000,
                       "premium": 8_000, "vip": 16_000}

        gecmis_kullanilan = set()  # (arac_id, gun) — aynı gün aynı arac iki kez kira
        eklenen_gec = 0
        deneme = 0
        while eklenen_gec < 126 and deneme < 800:
            deneme += 1
            arac = rng_k.choice(araclar)
            kul = rng_k.choice(kullanicilar)
            # Geçmiş 1-90 gün arasında
            gun_oncesi = rng_k.randint(1, 90)
            sure_dk_min = 30  # min 30 dk
            tip = rng_k.choices(
                ["minute", "daily"], weights=[7, 3]
            )[0]
            sinif = (arac.sinif or "standart").lower()

            bas = (datetime.now()
                   - timedelta(days=gun_oncesi,
                               hours=rng_k.randint(0, 8),
                               minutes=rng_k.randint(0, 59)))
            tarih_key = (arac.arac_id, bas.strftime("%Y-%m-%d %H"))
            if tarih_key in gecmis_kullanilan:
                continue
            gecmis_kullanilan.add(tarih_key)

            if tip == "daily":
                gun = rng_k.randint(1, 5)
                bit = bas + timedelta(days=gun)
                toplam = sinif_gunluk.get(sinif, 2500) * gun
                gun_say = gun
            else:
                dk = rng_k.choice([sure_dk_min, 45, 60, 90, 120, 180, 240, 360])
                bit = bas + timedelta(minutes=dk)
                tahmin_km = max(1, int(dk * 0.5))
                toplam = round(
                    sinif_dk_fiyat.get(sinif, 9.45) * dk
                    + sinif_km_fiyat.get(sinif, 26.99) * tahmin_km,
                    2,
                )
                gun_say = 0

            # Ödeme: %96 paid, %4 pending (≈ 5 ödenmemiş)
            payment_status = "paid" if rng_k.random() < 0.96 else "pending"
            payment_method = "card" if payment_status == "paid" else ""

            try:
                db.kiralama_demo_ekle(
                    arac.arac_id, kul.kullanici_id,
                    _datetime_str(bas), _datetime_str(bit),
                    aktif_mi=False,
                    toplam_fiyat=float(toplam),
                    rental_type=tip, gun_sayisi=gun_say,
                    payment_status=payment_status,
                    payment_method=payment_method,
                )
                eklenen_gec += 1
                sayilar["kiralamalar"] += 1
            except Exception:
                pass

        # Aktif kiralamalar: 4 adet
        # Aktif kullanıcılar zaten aktif kiralamaya sahip olamaz, kontrol et
        eklenen_aktif = 0
        kullanilan_aktif_arac = set()
        kullanilan_aktif_kul = set()
        for kul in kullanicilar:
            if kul.kullanici_id == "K1":
                continue  # demo kullanıcı için boş bırak
            if eklenen_aktif >= 4:
                break
            if db.kullanici_aktif_kiralama_var_mi(kul.kullanici_id):
                continue
            # Müsait + henüz aktif olmayan araç
            uygun = [a for a in araclar
                     if a.arac_id not in kullanilan_aktif_arac
                     and a.musait_mi]
            if not uygun:
                break
            arac = rng_k.choice(uygun)
            kullanilan_aktif_arac.add(arac.arac_id)
            kullanilan_aktif_kul.add(kul.kullanici_id)

            # 10 dk - 2 saat önce başlamış
            bas = datetime.now() - timedelta(minutes=rng_k.randint(10, 120))
            tip = rng_k.choices(["minute", "daily"], weights=[8, 2])[0]
            gun_say = rng_k.randint(1, 3) if tip == "daily" else 0

            try:
                db.kiralama_demo_ekle(
                    arac.arac_id, kul.kullanici_id,
                    _datetime_str(bas), None,
                    aktif_mi=True,
                    toplam_fiyat=None,
                    rental_type=tip, gun_sayisi=gun_say,
                    payment_status="pending",
                    payment_method="",
                )
                # Aracı kirada işaretle
                db.arac_durumu_guncelle(arac.arac_id, False)
                eklenen_aktif += 1
                sayilar["kiralamalar"] += 1
            except Exception:
                pass

    # ── 4) HASAR BİLDİRİMLERİ ──────────────────────────────
    araclar_son = db.tum_araclar()
    kullanicilar_son = [k for k in db.tum_kullanicilar()
                       if k.kullanici_id.startswith("K")]
    rng_h = random.Random(13)
    durumlar = ["acik", "acik", "inceleniyor", "cozuldu",
               "acik", "inceleniyor", "cozuldu", "cozuldu"]
    for i, aciklama in enumerate(HASAR_ACIKLAMALARI):
        if not araclar_son or not kullanicilar_son:
            break
        arac = rng_h.choice(araclar_son)
        kul = rng_h.choice(kullanicilar_son)
        gun_oncesi = rng_h.randint(1, 60)
        tarih = (datetime.now() - timedelta(days=gun_oncesi))
        try:
            hid = db.hasar_olustur(
                arac.arac_id, kul.kullanici_id, kul.ad,
                f"{arac.marka} {arac.model}",
                aciklama, "", _datetime_str(tarih),
            )
            db.hasar_durum_guncelle(hid, durumlar[i % len(durumlar)])
            sayilar["hasarlar"] += 1
        except Exception:
            pass

    # ── 5) DESTEK TALEPLERİ ────────────────────────────────
    destek_var = len(db.destek_talepleri_getir())
    if destek_var < 6 and kullanicilar_son:
        rng_d = random.Random(99)
        durumlar_d = ["acik", "acik", "acik", "cozuldu", "cozuldu", "cozuldu"]
        for i, (konu, mesaj) in enumerate(DESTEK_KONULARI):
            kul = rng_d.choice(kullanicilar_son)
            gun_oncesi = rng_d.randint(0, 25)
            tarih = (datetime.now() - timedelta(days=gun_oncesi))
            try:
                tid = db.destek_talep_olustur(
                    kul.kullanici_id, kul.ad,
                    konu, mesaj, _datetime_str(tarih),
                )
                if durumlar_d[i] == "cozuldu":
                    bitis = tarih + timedelta(hours=rng_d.randint(2, 36))
                    db.destek_talep_yanitla(
                        tid,
                        "Konu ekibimize iletildi ve çözüme kavuşturuldu. "
                        "Yaşadığınız sorun için özür dileriz.",
                        _datetime_str(bitis),
                    )
                sayilar["destek"] += 1
            except Exception:
                pass

    # ── Sentinel oluştur ───────────────────────────────────
    try:
        with open(SENTINEL, "w", encoding="utf-8") as f:
            f.write(_datetime_str(datetime.now()))
    except Exception:
        pass

    return sayilar
