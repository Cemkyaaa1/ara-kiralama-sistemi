# Saatlik tarife (dakikalık kiralamada saat × dakika hesabı için)
SINIF_FIYAT = {
    "eco":      150,
    "standart": 250,
    "premium":  400,
    "vip":      750,
}

# Kilometre tarifesi (dakikalık kiralamada tahmini km × bu fiyat)
KM_TARIFE = {
    "eco":      26.99,
    "standart": 29.99,
    "premium":  32.99,
    "vip":      36.99,
}

# Günlük tarife (günlük kiralamada gün × bu fiyat)
GUNLUK_TARIFE = {
    "eco":       2_500,
    "standart":  4_000,
    "premium":   8_000,
    "vip":      16_000,
}

# Kiralama tipleri
RENTAL_MINUTE = "minute"
RENTAL_DAILY  = "daily"

SINIF_LISTESI = list(SINIF_FIYAT.keys())


def dk_fiyat(sinif: str) -> float:
    """Sınıfa göre dakika ücreti."""
    return round(SINIF_FIYAT.get(sinif, 0) / 60.0, 2)


def km_fiyat(sinif: str) -> float:
    """Sınıfa göre km ücreti."""
    return KM_TARIFE.get(sinif, 26.99)


def gunluk_fiyat(sinif: str) -> int:
    """Sınıfa göre günlük ücret (TL)."""
    return GUNLUK_TARIFE.get(sinif, 2_500)


def fiyat_hesapla_dakikalik(sinif: str, dakika: int, tahmini_km: float = 0) -> dict:
    """Dakikalık kiralama: dakika × dk_ücret + km × km_ücret."""
    dk = dk_fiyat(sinif)
    km = km_fiyat(sinif)
    sure_kal = dk * dakika
    km_kal = km * tahmini_km
    return {
        "rental_type":   RENTAL_MINUTE,
        "sinif":         sinif,
        "dakika":        dakika,
        "tahmini_km":    round(tahmini_km, 2),
        "dk_fiyat":      dk,
        "km_fiyat":      km,
        "sure_ucreti":   round(sure_kal, 2),
        "km_ucreti":     round(km_kal, 2),
        "toplam_fiyat":  round(sure_kal + km_kal, 2),
    }


def fiyat_hesapla_gunluk(sinif: str, gun_sayisi: int) -> dict:
    """Günlük kiralama: gün × günlük ücret. Dakikayla çarpılmaz."""
    g = max(1, int(gun_sayisi))
    gunluk = gunluk_fiyat(sinif)
    return {
        "rental_type":   RENTAL_DAILY,
        "sinif":         sinif,
        "gun_sayisi":    g,
        "gunluk_fiyat":  gunluk,
        "toplam_fiyat":  float(gunluk * g),
    }

_GECE_BASLANGIC = 18   # 18:00 dahil
_GECE_BITIS     = 23   # 23:00 dahil (saat 23:xx)
_GECE_ZAM       = 0.20
_HAFTA_SONU_ZAM = 0.15
_GUNLUK_INDIRIM = 0.10  # 24+ saat için %10 indirim
_VIP_MIN_SAAT   = 3
_MIN_UCRET      = 120   # her kiralama için asgari ücret (TL)

_FMT = "%Y-%m-%d %H:%M:%S"


