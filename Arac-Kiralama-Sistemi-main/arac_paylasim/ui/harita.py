# ============================================================
#   ui/harita.py — Premium Black/Gold Harita Sayfası
#
#   Gerçek Leaflet + OpenStreetMap haritası QWebEngineView ile
#   gömülür. Python <-> JS iletişimi QWebChannel üzerinden
#   yapılır:
#     • Python -> JS: setVehicles, focusVehicle, locateMe,
#                     filterClass
#     • JS -> Python: pinClicked  -> bottom sheet'i günceller
#
#   CustomerPanel hem mobile hem desktop modunda bu widget'ı
#   gömer; widget içinden seçilen aracı detay/kirala
#   akışlarına yönlendirir.
# ============================================================

import json
import hashlib

from PyQt6.QtCore    import Qt, QUrl, QObject, pyqtSlot, pyqtSignal
from PyQt6.QtGui     import QFont, QPixmap, QColor
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton,
    QFrame, QGraphicsDropShadowEffect, QSizePolicy,
)

# QtWebEngine opsiyonel — bulunamazsa fallback panel gösterilir.
try:
    from PyQt6.QtWebEngineWidgets import QWebEngineView
    from PyQt6.QtWebChannel       import QWebChannel
    WEB_ENGINE_OK   = True
    WEB_ENGINE_ERR  = None
except ImportError as _e:
    WEB_ENGINE_OK   = False
    WEB_ENGINE_ERR  = str(_e)
    QWebEngineView  = None
    QWebChannel     = None

from ui.components import gorsel_bul

# ── Premium Black/Gold Paleti ───────────────────────────────
BG       = "#0B0B0B"
CARD     = "#141414"
CARD2    = "#1A1A1A"
GLASS    = "#1F1F1F"
PRIMARY  = "#D4AF37"
PRIM2    = "#B8941F"
GOLD_SOFT= "#E6C766"
TEXT     = "#FFFFFF"
TEXT2    = "#C0C0C0"
MUTED    = "#A0A0A0"
BORDER   = "#2A2A2A"
BORDER_S = "#1F1F1F"

# Sınıf -> pin renk haritası
PIN_RENK = {
    "eco":      "#A0A0A0",       # gri
    "standart": "#E5E5E5",       # gümüş
    "premium":  "#D4AF37",       # gold
    "vip":      "#000000",       # siyah + gold border
}

# Karada — sahil/deniz dışı kalmasını garantilemek için iç kesimlerde
# konumlanmış İstanbul semt çapaları. Sahile çok yakın olanlar dahil
# edilmedi ki ufak jitter sonrası dahi pinler suya düşmesin.
IST_LAND_ANCHORS = [
    (41.0369, 28.9856),  # Taksim
    (41.0339, 28.9778),  # Beyoğlu / İstiklal
    (41.0540, 28.9876),  # Şişli
    (41.0654, 28.9942),  # Mecidiyeköy
    (41.0810, 29.0150),  # Levent
    (41.1093, 29.0188),  # Maslak
    (41.0814, 29.0339),  # Etiler
    (41.1075, 29.0270),  # Sarıyer iç kesim
    (41.0428, 29.0063),  # Beşiktaş içi
    (41.0235, 29.0133),  # Üsküdar içi
    (40.9905, 29.0234),  # Kadıköy
    (40.9870, 29.0560),  # Acıbadem
    (40.9534, 29.0925),  # Bostancı içi
    (40.9810, 28.8730),  # Bakırköy içi
    (41.0095, 28.9050),  # Bahçelievler
    (41.0420, 28.9300),  # Şirinevler / Bağcılar
    (41.0605, 28.8895),  # Esenler
    (41.0335, 28.9510),  # Zeytinburnu içi
    (41.0250, 28.9610),  # Fatih içi
    (41.0410, 28.9450),  # Topkapı
    (41.0700, 28.9600),  # Kağıthane
    (41.0095, 29.0400),  # Altunizade
    (41.0000, 29.0820),  # Ataşehir
    (40.9920, 29.1320),  # Maltepe içi
]

# Sınıfa göre km tarifesi (TikTak referansı; backend'de yer almıyor)
KM_TARIFE = {
    "eco":      26.99,
    "standart": 29.99,
    "premium":  32.99,
    "vip":      36.99,
}


def _fake_lat_lon(arac_id: str):
    """
    ID'den deterministic, KARA üstü İstanbul lat/lon üret.
    Önceden tanımlı semt çapalarından biri seçilir, ardından küçük bir
    jitter (~150-200m) eklenir; böylece pinler aynı noktada üst üste
    binmez ama Boğaz/Marmara/Haliç sularına da düşmez.
    """
    h = hashlib.md5(str(arac_id).encode("utf-8")).digest()
    anchor = IST_LAND_ANCHORS[h[0] % len(IST_LAND_ANCHORS)]
    # Jitter ±0.0018° (~200m) — anchorlar iç kesimde olduğu için suya düşmez
    jitter_lat = ((h[1] - 128) / 128.0) * 0.0018
    jitter_lon = ((h[2] - 128) / 128.0) * 0.0018
    lat = anchor[0] + jitter_lat
    lon = anchor[1] + jitter_lon
    return round(lat, 6), round(lon, 6)


def _yakinlik_dk(arac_id: str):
    """Demo: ID hash'inden 2-15 dk arası 'yakınlık' üret."""
    h = hashlib.md5(str(arac_id).encode("utf-8")).digest()
    return 2 + (h[2] % 14)


# ============================================================
#   Python <-> JS Köprüsü
# ============================================================
class _Bridge(QObject):
    pinClicked = pyqtSignal(str)   # arac_id

    @pyqtSlot(str)
    def onPinClicked(self, arac_id: str):
        self.pinClicked.emit(arac_id)


# ============================================================
#   HARİTA WIDGET'I
# ============================================================
class HaritaWidget(QWidget):
    """
    Tek widget içinde:
      • üst filtre chip'leri (Tümü / Eco / Standart / Premium / VIP)
      • merkez QWebEngineView (Leaflet)
      • sağ floating butonlar (konum / yenile / yakın araçlar)
      • alt bottom sheet (seçilen araç)
    """

    detay_istendi  = pyqtSignal(object)   # arac
    kirala_istendi = pyqtSignal(object)   # arac

    def __init__(self, backend, mobile_mode=False, parent=None):
        super().__init__(parent)
        self.backend = backend
        self._mobile = bool(mobile_mode)
        self._aktif_filtre = "Tümü"
        self._secili_arac  = None
        self._araclar_cache = []

        self.setStyleSheet(f"background:{BG}; color:{TEXT};")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        kok = QVBoxLayout(self)
        kok.setContentsMargins(0, 0, 0, 0)
        kok.setSpacing(0)

        # WebEngine yoksa kurulum talimatı + fallback göster
        if not WEB_ENGINE_OK:
            kok.addWidget(self.__fallback_panel())
            return

        # ── Filtre Bar (üst) ────────────────────────────────
        kok.addWidget(self._filtre_bar_olustur())

        # ── Merkez: WebView + sağ floating butonlar (overlay)
        self._merkez = QFrame()
        self._merkez.setStyleSheet(f"background:{BG};")
        merkez_lay = QVBoxLayout(self._merkez)
        merkez_lay.setContentsMargins(0, 0, 0, 0)
        merkez_lay.setSpacing(0)

        self._web = QWebEngineView()
        self._web.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        merkez_lay.addWidget(self._web, 1)

        # Bridge + channel
        self._channel = QWebChannel(self._web.page())
        self._bridge  = _Bridge()
        self._bridge.pinClicked.connect(self.__pin_tiklandi)
        self._channel.registerObject("bridge", self._bridge)
        self._web.page().setWebChannel(self._channel)

        # HTML yüklendiğinde araçları gönder
        self._web.loadFinished.connect(self.__leaflet_yuklendi)
        self._web.setHtml(self.__leaflet_html(), QUrl("https://localhost/"))

        # Sağ floating butonlar (overlay, _merkez içinde mutlak pozisyon)
        self._floating = self._floating_butonlar_olustur(self._merkez)
        self._floating.raise_()

        kok.addWidget(self._merkez, 1)

        # ── Bottom Sheet ────────────────────────────────────
        self._bottom_sheet = self._bottom_sheet_olustur()
        kok.addWidget(self._bottom_sheet)

    # ──────────────────────────────────────────────────────
    # FALLBACK PANEL (QtWebEngine yoksa)
    # ──────────────────────────────────────────────────────
    def __fallback_panel(self):
        import sys
        panel = QFrame()
        panel.setStyleSheet(
            f"QFrame {{ background:{BG}; border:none; }}"
        )
        lay = QVBoxLayout(panel)
        lay.setContentsMargins(40, 50, 40, 50)
        lay.setSpacing(14)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        ico = QLabel("◉")
        ico.setFixedSize(96, 96)
        ico.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ico.setFont(QFont("Segoe UI", 40))
        ico.setStyleSheet(
            f"background:{CARD}; color:{PRIMARY}; border-radius:48px;"
            f" border:1.5px solid {BORDER};"
        )
        lay.addWidget(ico, 0, Qt.AlignmentFlag.AlignCenter)

        baslik = QLabel("Harita için PyQt6-WebEngine gerekli")
        baslik.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        baslik.setStyleSheet(f"color:{TEXT}; background:transparent;")
        baslik.setAlignment(Qt.AlignmentFlag.AlignCenter)
        baslik.setWordWrap(True)
        lay.addWidget(baslik)

        alt = QLabel(
            "Programı çalıştırdığın Python ortamına aşağıdaki paketi kur "
            "ve uygulamayı yeniden başlat:"
        )
        alt.setFont(QFont("Segoe UI", 11))
        alt.setStyleSheet(f"color:{TEXT2}; background:transparent;")
        alt.setAlignment(Qt.AlignmentFlag.AlignCenter)
        alt.setWordWrap(True)
        lay.addWidget(alt)

        # Çalıştırılan Python yolu — kullanıcıya doğru interpreter'ı göster
        cmd_box = QFrame()
        cmd_box.setStyleSheet(
            f"QFrame {{ background:{CARD}; border:1px solid {BORDER};"
            f" border-radius:10px; }}"
        )
        cb_lay = QVBoxLayout(cmd_box)
        cb_lay.setContentsMargins(16, 12, 16, 12)
        cb_lay.setSpacing(6)

        py_lbl = QLabel(f"Aktif Python:  {sys.executable}")
        py_lbl.setFont(QFont("Consolas", 9))
        py_lbl.setStyleSheet(f"color:{MUTED}; background:transparent;")
        py_lbl.setWordWrap(True)
        cb_lay.addWidget(py_lbl)

        cmd_lbl = QLabel('"' + sys.executable + '" -m pip install PyQt6-WebEngine')
        cmd_lbl.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        cmd_lbl.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        cmd_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        cmd_lbl.setWordWrap(True)
        cb_lay.addWidget(cmd_lbl)

        lay.addWidget(cmd_box)

        if WEB_ENGINE_ERR:
            err = QLabel(f"Detay: {WEB_ENGINE_ERR}")
            err.setFont(QFont("Segoe UI", 9))
            err.setStyleSheet(f"color:{MUTED}; background:transparent;")
            err.setWordWrap(True)
            err.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lay.addWidget(err)

        return panel

    def yenile(self):
        """Database'ten araçları çekip JS'e gönderir (WebEngine yoksa NO-OP)."""
        if not WEB_ENGINE_OK:
            return
        from pricing import SINIF_FIYAT
        araclar = self.backend.araclari_getir()
        self._araclar_cache = araclar
        veri = []
        for a in araclar:
            # Stored DB coords sahile/Boğaz'a düşebiliyor; tüm araçları
            # karadaki semt çapalarına bağlamak için her zaman _fake_lat_lon
            # kullanıyoruz. Aynı arac_id her zaman aynı konumu üretir.
            lat, lon = _fake_lat_lon(a.arac_id)
            sinif = (a.sinif or "standart").lower()
            saatlik = SINIF_FIYAT.get(sinif, 0)
            dk_fiyat = round(saatlik / 60, 2) if saatlik else 0
            veri.append({
                "id":       a.arac_id,
                "marka":    a.marka,
                "model":    a.model,
                "sinif":    sinif,
                "lat":      lat,
                "lng":      lon,
                "dk":       dk_fiyat,
                "yakinlik": _yakinlik_dk(a.arac_id),
            })
        self._web.page().runJavaScript(
            f"window.setVehicles({json.dumps(veri)});"
        )

    # ──────────────────────────────────────────────────────
    # ÜST: FİLTRE BAR
    # ──────────────────────────────────────────────────────
    def _filtre_bar_olustur(self):
        bar = QFrame()
        bar.setFixedHeight(58)
        bar.setStyleSheet(
            f"QFrame {{ background:{BG}; border-bottom:1px solid {BORDER_S}; }}"
        )
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(14, 10, 14, 10)
        bl.setSpacing(8)

        self._chip_butonlar = {}
        for etiket in ("Tümü", "Eco", "Standart", "Premium", "VIP"):
            b = QPushButton(etiket)
            b.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            b.setFixedHeight(34)
            b.setMinimumWidth(72)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setCheckable(True)
            b.clicked.connect(lambda _, e=etiket: self.__filtre_uygula(e))
            self._chip_butonlar[etiket] = b
            bl.addWidget(b)
        bl.addStretch()
        self.__chip_stilleri_uygula()
        return bar

    def __chip_stilleri_uygula(self):
        for etiket, b in self._chip_butonlar.items():
            aktif = (etiket == self._aktif_filtre)
            b.setChecked(aktif)
            if aktif:
                b.setStyleSheet(
                    f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
                    f" border:none; border-radius:17px; padding:0 16px; }}"
                )
            else:
                b.setStyleSheet(
                    f"QPushButton {{ background:{CARD}; color:{TEXT2};"
                    f" border:1px solid {BORDER}; border-radius:17px;"
                    f" padding:0 16px; }}"
                    f"QPushButton:hover {{ border-color:{PRIMARY};"
                    f" color:{PRIMARY}; }}"
                )

    def __filtre_uygula(self, etiket):
        self._aktif_filtre = etiket
        self.__chip_stilleri_uygula()
        if not WEB_ENGINE_OK:
            return
        sinif = None if etiket == "Tümü" else etiket.lower()
        # JS'e filtre gönder
        js_arg = "null" if sinif is None else json.dumps(sinif)
        self._web.page().runJavaScript(f"window.filterClass({js_arg});")

    # ──────────────────────────────────────────────────────
    # SAĞ: FLOATING BUTONLAR
    # ──────────────────────────────────────────────────────
    def _floating_butonlar_olustur(self, parent):
        wrap = QFrame(parent)
        wrap.setStyleSheet("background:transparent;")
        wl = QVBoxLayout(wrap)
        wl.setContentsMargins(0, 0, 0, 0)
        wl.setSpacing(10)

        def fbtn(icon, tooltip, on_click):
            b = QPushButton(icon)
            b.setFixedSize(46, 46)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setToolTip(tooltip)
            b.setFont(QFont("Segoe UI", 16))
            b.setStyleSheet(
                f"QPushButton {{ background:{CARD}; color:{PRIMARY};"
                f" border:1px solid {BORDER}; border-radius:23px; }}"
                f"QPushButton:hover {{ background:{CARD2};"
                f" border-color:{PRIMARY}; color:{GOLD_SOFT}; }}"
            )
            sh = QGraphicsDropShadowEffect(b)
            sh.setOffset(0, 4); sh.setBlurRadius(16)
            sh.setColor(QColor(0, 0, 0, 180))
            b.setGraphicsEffect(sh)
            b.clicked.connect(on_click)
            return b

        wl.addWidget(fbtn("⌖", "Konumuma git",        self.__konuma_git))
        wl.addWidget(fbtn("↻", "Yenile",              self.yenile))
        wl.addWidget(fbtn("◉", "Yakın araçları göster", self.__yakin_araclar))
        wrap.setFixedSize(46, 46 * 3 + 10 * 2)
        # Konumlandırma resizeEvent ile yapılır
        return wrap

    # ──────────────────────────────────────────────────────
    # ALT: BOTTOM SHEET
    # ──────────────────────────────────────────────────────
    def _bottom_sheet_olustur(self):
        sheet = QFrame()
        sheet.setObjectName("BottomSheet")
        sheet.setFixedHeight(150)
        sheet.setStyleSheet(
            f"QFrame#BottomSheet {{ background:{CARD};"
            f" border-top:1px solid {BORDER_S};"
            f" border-top-left-radius:18px; border-top-right-radius:18px; }}"
        )
        sh_eff = QGraphicsDropShadowEffect(sheet)
        sh_eff.setOffset(0, -6); sh_eff.setBlurRadius(28)
        sh_eff.setColor(QColor(0, 0, 0, 200))
        sheet.setGraphicsEffect(sh_eff)

        lay = QHBoxLayout(sheet)
        lay.setContentsMargins(18, 14, 18, 14)
        lay.setSpacing(14)

        # Sol: küçük araç görseli
        self._bs_gorsel = QLabel()
        self._bs_gorsel.setFixedSize(110, 78)
        self._bs_gorsel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._bs_gorsel.setStyleSheet(
            f"background:{GLASS}; border:1px solid {BORDER_S};"
            f" border-radius:12px;"
        )
        lay.addWidget(self._bs_gorsel)

        # Orta: bilgiler
        info = QVBoxLayout()
        info.setSpacing(2)

        self._bs_sinif = QLabel("")
        self._bs_sinif.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self._bs_sinif.setStyleSheet(
            f"color:#0B0B0B; background:{PRIMARY}; border-radius:6px;"
            f" padding:1px 8px; letter-spacing:1px;"
        )
        self._bs_sinif.setFixedHeight(20)
        sinif_row = QHBoxLayout()
        sinif_row.setSpacing(8)
        sinif_row.addWidget(self._bs_sinif, 0, Qt.AlignmentFlag.AlignVCenter)

        self._bs_yakinlik = QLabel("")
        self._bs_yakinlik.setFont(QFont("Segoe UI", 9))
        self._bs_yakinlik.setStyleSheet(f"color:{TEXT2}; background:transparent;")
        sinif_row.addWidget(self._bs_yakinlik, 0, Qt.AlignmentFlag.AlignVCenter)
        sinif_row.addStretch()
        info.addLayout(sinif_row)

        self._bs_marka = QLabel("Bir araç seçin")
        self._bs_marka.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self._bs_marka.setStyleSheet(f"color:{TEXT}; background:transparent;")
        info.addWidget(self._bs_marka)

        fiyat_row = QHBoxLayout()
        fiyat_row.setSpacing(14)
        self._bs_dk = QLabel("—")
        self._bs_dk.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        self._bs_dk.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        self._bs_km = QLabel("—")
        self._bs_km.setFont(QFont("Segoe UI", 9))
        self._bs_km.setStyleSheet(f"color:{MUTED}; background:transparent;")
        fiyat_row.addWidget(self._bs_dk)
        fiyat_row.addWidget(self._bs_km)
        fiyat_row.addStretch()
        info.addLayout(fiyat_row)

        lay.addLayout(info, 1)

        # Sağ: butonlar
        btn_col = QVBoxLayout()
        btn_col.setSpacing(8)
        self._bs_btn_detay = QPushButton("Detay")
        self._bs_btn_detay.setFixedHeight(36)
        self._bs_btn_detay.setMinimumWidth(96)
        self._bs_btn_detay.setCursor(Qt.CursorShape.PointingHandCursor)
        self._bs_btn_detay.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self._bs_btn_detay.setStyleSheet(
            f"QPushButton {{ background:transparent; color:{PRIMARY};"
            f" border:1.5px solid {PRIMARY}; border-radius:10px; padding:0 14px; }}"
            f"QPushButton:hover {{ background:{CARD2}; color:{GOLD_SOFT}; }}"
        )
        self._bs_btn_detay.clicked.connect(self.__bs_detay)

        self._bs_btn_kirala = QPushButton("Kirala  →")
        self._bs_btn_kirala.setFixedHeight(36)
        self._bs_btn_kirala.setMinimumWidth(96)
        self._bs_btn_kirala.setCursor(Qt.CursorShape.PointingHandCursor)
        self._bs_btn_kirala.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self._bs_btn_kirala.setStyleSheet(
            f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
            f" border:none; border-radius:10px; padding:0 16px; }}"
            f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
        )
        self._bs_btn_kirala.clicked.connect(self.__bs_kirala)

        btn_col.addWidget(self._bs_btn_detay)
        btn_col.addWidget(self._bs_btn_kirala)
        lay.addLayout(btn_col)

        # Başlangıçta seçim yok → butonlar pasif
        self._bs_btn_detay.setEnabled(False)
        self._bs_btn_kirala.setEnabled(False)
        return sheet

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # WebEngine yoksa _merkez / _floating oluşturulmadı — guard
        m = getattr(self, "_merkez", None)
        f = getattr(self, "_floating", None)
        if m and f:
            f.move(m.width() - f.width() - 14, 14)

    # ──────────────────────────────────────────────────────
    # LEAFLET HTML
    # ──────────────────────────────────────────────────────
    def __leaflet_html(self) -> str:
        return r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8"/>
<title>tik premium harita</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script src="qrc:///qtwebchannel/qwebchannel.js"></script>
<style>
  html, body, #map { margin:0; padding:0; height:100%; background:#0B0B0B; }
  .pin {
    width: 28px; height: 28px; border-radius: 50%;
    border: 2px solid #0B0B0B;
    box-shadow: 0 4px 14px rgba(0,0,0,0.6);
    display: flex; align-items: center; justify-content: center;
    font-size: 14px; color: #0B0B0B; font-weight: 700;
    transition: transform .12s ease;
  }
  .pin:hover { transform: scale(1.12); }
  .pin.eco      { background:#A0A0A0; border-color:#FFFFFF; color:#0B0B0B; }
  .pin.standart { background:#E5E5E5; border-color:#0B0B0B; color:#0B0B0B; }
  .pin.premium  { background:#D4AF37; border-color:#0B0B0B; color:#0B0B0B;
                  box-shadow: 0 0 0 3px rgba(212,175,55,0.25),
                              0 4px 14px rgba(0,0,0,0.6); }
  .pin.vip      { background:#000000; border:2px solid #D4AF37; color:#D4AF37;
                  box-shadow: 0 0 0 3px rgba(212,175,55,0.18),
                              0 4px 14px rgba(0,0,0,0.7); }
  .pin.user {
    background:#D4AF37; border:3px solid #0B0B0B; color:#0B0B0B;
    width:18px; height:18px; border-radius:50%;
  }
  .leaflet-popup-content-wrapper {
    background:#141414; color:#FFFFFF; border:1px solid #2A2A2A;
    border-radius:10px;
  }
  .leaflet-popup-tip { background:#141414; }
  .leaflet-popup-content { margin: 10px 12px; font-family: 'Segoe UI', Arial; }
  .leaflet-popup-content b { color:#D4AF37; }
  .leaflet-control-zoom a {
    background:#141414 !important; color:#D4AF37 !important;
    border:1px solid #2A2A2A !important;
  }
  .leaflet-control-zoom a:hover { background:#1A1A1A !important; }
  .leaflet-control-attribution {
    background:rgba(11,11,11,0.7) !important; color:#A0A0A0 !important;
  }
  .leaflet-control-attribution a { color:#D4AF37 !important; }
</style>
</head>
<body>
<div id="map"></div>
<script>
  var bridge = null;
  new QWebChannel(qt.webChannelTransport, function (channel) {
    bridge = channel.objects.bridge;
  });

  var map = L.map('map', { zoomControl: true, attributionControl: true })
              .setView([41.0082, 28.9784], 12);

  // Dark voyager (Carto) - siyah/gri ton, premium hissi
  L.tileLayer(
    'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png',
    {
      attribution: '&copy; OpenStreetMap &copy; CARTO',
      subdomains: 'abcd',
      maxZoom: 19
    }
  ).addTo(map);

  var markers = {};      // arac_id -> {marker, sinif, lat, lng}
  var userMarker = null;

  function makeIcon(sinif) {
    return L.divIcon({
      className: '',
      html: '<div class="pin ' + sinif + '">' +
            (sinif === 'vip' ? '★' : '') + '</div>',
      iconSize: [28, 28],
      iconAnchor: [14, 14],
      popupAnchor: [0, -14]
    });
  }

  window.setVehicles = function (list) {
    // Eskileri temizle
    Object.values(markers).forEach(function (m) { map.removeLayer(m.marker); });
    markers = {};
    list.forEach(function (v) {
      var icon = makeIcon(v.sinif);
      var m = L.marker([v.lat, v.lng], { icon: icon }).addTo(map);
      m.bindPopup(
        '<b>' + v.marka + ' ' + v.model + '</b><br>' +
        v.sinif.toUpperCase() + ' • ' + v.dk + ' TL/dk<br>' +
        '~' + v.yakinlik + ' dk uzaklıkta'
      );
      m.on('click', function () {
        if (bridge) bridge.onPinClicked(v.id);
      });
      markers[v.id] = { marker: m, sinif: v.sinif, lat: v.lat, lng: v.lng };
    });
  };

  window.filterClass = function (sinif) {
    Object.entries(markers).forEach(function (kv) {
      var info = kv[1];
      var visible = (sinif === null || info.sinif === sinif);
      if (visible) info.marker.addTo(map);
      else map.removeLayer(info.marker);
    });
  };

  window.focusVehicle = function (id) {
    var m = markers[id];
    if (m) {
      map.flyTo([m.lat, m.lng], 15, { duration: 0.6 });
      m.marker.openPopup();
    }
  };

  window.locateMe = function () {
    map.locate({ setView: true, maxZoom: 14 });
  };

  function setUserMarker(latlng) {
    if (userMarker) map.removeLayer(userMarker);
    userMarker = L.marker(latlng, {
      icon: L.divIcon({
        className: '',
        html: '<div class="pin user"></div>',
        iconSize: [18, 18], iconAnchor: [9, 9]
      })
    }).addTo(map);
  }

  map.on('locationfound', function (e) { setUserMarker(e.latlng); });
  map.on('locationerror', function () {
    // Konum reddedildi → İstanbul merkezine sahte 'kullanıcı'
    setUserMarker([41.0082, 28.9784]);
    map.flyTo([41.0082, 28.9784], 13, { duration: 0.6 });
  });

  window.showNearby = function () {
    // En yakın 5 araca göre bounds yapar (kullanıcı konumu yoksa İstanbul merkezi)
    var c = userMarker ? userMarker.getLatLng() : L.latLng(41.0082, 28.9784);
    var entries = Object.values(markers);
    if (!entries.length) return;
    entries.sort(function (a, b) {
      return c.distanceTo(L.latLng(a.lat, a.lng)) -
             c.distanceTo(L.latLng(b.lat, b.lng));
    });
    var top = entries.slice(0, 5);
    var bounds = L.latLngBounds(top.map(function (e) {
      return [e.lat, e.lng];
    }));
    bounds.extend(c);
    map.flyToBounds(bounds, { padding: [40, 40], maxZoom: 14, duration: 0.7 });
  };
</script>
</body>
</html>
"""

    # ──────────────────────────────────────────────────────
    # PYTHON -> JS: araçları yükle
    # ──────────────────────────────────────────────────────
    def __leaflet_yuklendi(self, ok: bool):
        if not ok:
            return
        self.yenile()
        # Mevcut filtre uygulanmışsa tekrar gönder
        sinif = None if self._aktif_filtre == "Tümü" else self._aktif_filtre.lower()
        js_arg = "null" if sinif is None else json.dumps(sinif)
        self._web.page().runJavaScript(f"window.filterClass({js_arg});")

    def focus_arac(self, arac_id: str):
        """Dış kaynaktan (örn. detay diyaloğu 'Haritada Gör') çağrılır.
        Haritayı bu araca odaklar ve bottom sheet'i doldurur."""
        if not WEB_ENGINE_OK:
            return
        # Önbelleği garanti et
        if not any(a.arac_id == arac_id for a in self._araclar_cache):
            self.yenile()
        # JS odakla
        self._web.page().runJavaScript(
            f"window.focusVehicle({json.dumps(arac_id)});"
        )
        # Bottom sheet
        arac = next(
            (a for a in self.backend.araclari_getir() if a.arac_id == arac_id),
            None,
        )
        if arac:
            self._secili_arac = arac
            self.__bottom_sheet_doldur(arac)

    def __konuma_git(self):
        if not WEB_ENGINE_OK:
            return
        self._web.page().runJavaScript("window.locateMe();")

    def __yakin_araclar(self):
        if not WEB_ENGINE_OK:
            return
        self._web.page().runJavaScript("window.showNearby();")

    # ──────────────────────────────────────────────────────
    # JS -> PYTHON: pin tıklandı → bottom sheet
    # ──────────────────────────────────────────────────────
    def __pin_tiklandi(self, arac_id: str):
        arac = next(
            (a for a in self._araclar_cache if a.arac_id == arac_id),
            None,
        )
        if not arac:
            return
        self._secili_arac = arac
        self.__bottom_sheet_doldur(arac)

    def __bottom_sheet_doldur(self, arac):
        from pricing import SINIF_FIYAT
        sinif = (arac.sinif or "standart").lower()
        saatlik = SINIF_FIYAT.get(sinif, 0)
        dk_fiyat = round(saatlik / 60, 2) if saatlik else 0
        km_fiyat = KM_TARIFE.get(sinif, 26.99)

        # Sınıf rozeti rengi
        bg = PIN_RENK.get(sinif, PRIMARY)
        if sinif == "vip":
            self._bs_sinif.setStyleSheet(
                f"color:{PRIMARY}; background:#000; border:1px solid {PRIMARY};"
                f" border-radius:6px; padding:1px 8px; letter-spacing:1px;"
            )
        else:
            self._bs_sinif.setStyleSheet(
                f"color:#0B0B0B; background:{bg}; border-radius:6px;"
                f" padding:1px 8px; letter-spacing:1px;"
            )
        self._bs_sinif.setText(sinif.upper())
        self._bs_marka.setText(f"{arac.marka} {arac.model}")
        self._bs_dk.setText(f"{dk_fiyat:.2f} TL/dk")
        self._bs_km.setText(f"+{km_fiyat:.2f} TL/km")
        self._bs_yakinlik.setText(f"🚶  ~{_yakinlik_dk(arac.arac_id)} dk uzaklıkta")

        path = gorsel_bul(arac)
        if path:
            px = QPixmap(path).scaled(
                110, 78,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            self._bs_gorsel.setPixmap(px)
        else:
            self._bs_gorsel.setText("🚗")
            self._bs_gorsel.setFont(QFont("Segoe UI", 26))
            self._bs_gorsel.setStyleSheet(
                f"background:{GLASS}; border:1px solid {BORDER_S};"
                f" border-radius:12px; color:{PRIMARY};"
            )

        self._bs_btn_detay.setEnabled(True)
        self._bs_btn_kirala.setEnabled(arac.musait_mi)
        if not arac.musait_mi:
            self._bs_btn_kirala.setText("Kirada")

        # Haritada da odakla
        if WEB_ENGINE_OK:
            self._web.page().runJavaScript(
                f"window.focusVehicle({json.dumps(arac.arac_id)});"
            )

    def __bs_detay(self):
        if self._secili_arac:
            self.detay_istendi.emit(self._secili_arac)

    def __bs_kirala(self):
        if self._secili_arac and self._secili_arac.musait_mi:
            self.kirala_istendi.emit(self._secili_arac)
