# ============================================================
#   ui/odeme.py — Premium Ödeme Sistemi (siyah + gold)
#
#   Kiralama bitiminde otomatik açılır:
#     - Üst özet kartı (araç + tip + süre + km + büyük gold toplam)
#     - Kayıtlı kart seçimi (2 fake kart)
#     - "Yeni Kart Ekle" expander → 16-haneli kart no + son kul. + CVV + ad
#     - "Ödemeyi Tamamla" gold buton → loading → Success ekranı
#     - Success: ✓ + araç + toplam + "Kiralamalarıma Git"
#
#   Backend: backend.kiralama_odeme_yap(kiralama_id, method) çağrılır.
# ============================================================

import random
import re
from datetime import datetime

from PyQt6.QtCore    import (
    Qt, QTimer, QPropertyAnimation, QEasingCurve, QSize, QRect,
)
from PyQt6.QtGui     import QFont, QColor, QPainter, QBrush
from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QLineEdit, QStackedWidget, QScrollArea,
    QGraphicsDropShadowEffect, QGraphicsOpacityEffect,
)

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
SUCCESS  = "#A8843A"
DANGER   = "#C97B3A"


# ── Yardımcı: kart maskelendirme & validation ──────────────
def _luhn_temiz(s: str) -> str:
    return re.sub(r"\D", "", s or "")


def _kart_son_dort(numara: str) -> str:
    s = _luhn_temiz(numara)
    return s[-4:] if len(s) >= 4 else s


# ── Demo kayıtlı kartlar (varsayılan pool) ──────────────────
DEMO_KARTLAR = [
    {
        "id": "card_1",
        "label": "Kişisel Kart",
        "marka": "Visa",
        "son4": "1234",
        "exp":  "12/27",
    },
    {
        "id": "card_2",
        "label": "İş Kartı",
        "marka": "Master",
        "son4": "5678",
        "exp":  "08/26",
    },
]

# Per-user kart depolama (in-memory, demo amaçlı session boyunca)
_KULLANICI_KARTLARI = {}


def kart_listesi_getir(kullanici_id):
    """Kullanıcının kartlarını döndürür; ilk çağrıda demo kartlarla doldurur."""
    if kullanici_id is None:
        return DEMO_KARTLAR
    if kullanici_id not in _KULLANICI_KARTLARI:
        _KULLANICI_KARTLARI[kullanici_id] = [dict(k) for k in DEMO_KARTLAR]
    return _KULLANICI_KARTLARI[kullanici_id]


def kart_ekle(kullanici_id, kart_no, exp, ad="", marka_ipucu="Visa"):
    """Yeni kart ekler ve listeye dahil eder."""
    lst = kart_listesi_getir(kullanici_id)
    son4 = _kart_son_dort(kart_no)
    yeni_id = f"card_{len(lst) + 1}_{son4}"
    # Marka tahmini
    digits = _luhn_temiz(kart_no)
    if digits.startswith("4"):
        marka = "Visa"
    elif digits.startswith(("51", "52", "53", "54", "55", "22", "23", "24", "25", "26", "27")):
        marka = "Master"
    elif digits.startswith(("34", "37")):
        marka = "Amex"
    else:
        marka = marka_ipucu
    lst.append({
        "id":    yeni_id,
        "label": (ad or "Kart").strip()[:24] or "Kart",
        "marka": marka,
        "son4":  son4 or "----",
        "exp":   (exp or "").strip(),
    })
    return yeni_id


def kart_sil(kullanici_id, kart_id):
    if kullanici_id is None:
        return
    lst = kart_listesi_getir(kullanici_id)
    _KULLANICI_KARTLARI[kullanici_id] = [k for k in lst if k["id"] != kart_id]


# ── Premium Gold Confetti ───────────────────────────────────
class _ConfettiWidget(QWidget):
    """Hafif gold parçacık yağmuru — başarı ekranı için minimal efekt."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self._particles = []
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)

    def start(self):
        # 26 gold parça farklı x, hız, boyut, dönüşle
        w = max(1, self.width())
        self._particles = []
        for _ in range(26):
            self._particles.append({
                "x":     random.uniform(0, w),
                "y":     random.uniform(-220, -10),
                "vy":    random.uniform(1.4, 3.0),
                "vx":    random.uniform(-0.4, 0.4),
                "size":  random.uniform(4, 7),
                "color": random.choice([PRIMARY, GOLD_SOFT, "#F0CF78"]),
                "rot":   random.uniform(0, 360),
                "vr":    random.uniform(-3, 3),
            })
        self._timer.start(28)

    def stop(self):
        self._timer.stop()
        self._particles = []
        self.update()

    def _tick(self):
        h = self.height()
        for p in self._particles:
            p["y"] += p["vy"]
            p["x"] += p["vx"]
            p["rot"] += p["vr"]
        # Ekran dışına çıkanları yeniden başlat — hafif sürekli akış
        for p in self._particles:
            if p["y"] > h + 12:
                p["y"] = random.uniform(-80, -10)
                p["x"] = random.uniform(0, max(1, self.width()))
        self.update()

    def paintEvent(self, _):
        if not self._particles:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        for prt in self._particles:
            p.save()
            p.translate(prt["x"], prt["y"])
            p.rotate(prt["rot"])
            p.setBrush(QBrush(QColor(prt["color"])))
            s = prt["size"]
            p.drawRoundedRect(QRect(int(-s / 2), int(-s / 4), int(s), int(s / 2)), 1, 1)
            p.restore()


def _lbl(text, bold=False, size=12, color=TEXT):
    l = QLabel(text)
    f = QFont("Segoe UI", size)
    if bold:
        f.setWeight(QFont.Weight.Bold)
    l.setFont(f)
    l.setStyleSheet(f"color:{color}; background:transparent; border:none;")
    return l


# ============================================================
#   ÖDEME DIALOG
# ============================================================
class OdemeDialog(QDialog):
    """
    bilgi: backend.kiralama_bitir'in döndürdüğü sözlük + ek alanlar.
    Beklenen anahtarlar:
      - 'kiralama_id'   (int)
      - 'arac'          (str)
      - 'rental_type'   ('minute' | 'daily')
      - 'gun_sayisi'    (int)
      - 'dakika'        (int)
      - 'ek_km'         (float|int)
      - 'toplam_fiyat'  (float)
      - 'baslangic'     (str, opsiyonel)
      - 'bitis'         (str, opsiyonel)
      - 'sinif'         (str, opsiyonel)
    """

    def __init__(self, bilgi: dict, backend, parent=None, kullanici_id=None):
        super().__init__(parent)
        self.bilgi   = bilgi or {}
        self.backend = backend
        self._kullanici_id = kullanici_id
        self._kart_listesi = kart_listesi_getir(kullanici_id)
        self._secili_kart_id = self._kart_listesi[0]["id"] if self._kart_listesi else None
        self._yeni_kart_acik  = False
        self._odeme_basarili  = False

        self.setWindowTitle("Ödeme")
        self.setFixedSize(420, 800)
        self.setStyleSheet(
            f"QDialog {{ background:{BG}; color:{TEXT}; }}"
            f"QDialog QLabel {{ background:transparent; border:none; }}"
        )

        ana = QVBoxLayout(self)
        ana.setContentsMargins(0, 0, 0, 0)
        ana.setSpacing(0)

        self._stack = QStackedWidget()
        self._stack.addWidget(self.__odeme_sayfasi())   # idx 0: ödeme
        self._stack.addWidget(self.__success_sayfasi()) # idx 1: success
        ana.addWidget(self._stack)

    # ════════════════════════════════════════════════════════
    #   1. ÖDEME SAYFASI
    # ════════════════════════════════════════════════════════
    def __odeme_sayfasi(self):
        page = QWidget()
        page.setStyleSheet(f"background:{BG};")
        outer = QVBoxLayout(page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Üst bar: geri + "Ödeme" başlığı
        top = QFrame()
        top.setFixedHeight(56)
        top.setStyleSheet(
            f"QFrame {{ background:{BG}; border-bottom:1px solid {BORDER_S}; }}"
            f"QFrame QLabel {{ background:transparent; border:none; }}"
        )
        tl = QHBoxLayout(top)
        tl.setContentsMargins(14, 8, 14, 8)
        tl.setSpacing(10)

        geri = QPushButton("←")
        geri.setFixedSize(38, 38)
        geri.setCursor(Qt.CursorShape.PointingHandCursor)
        geri.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        geri.setStyleSheet(
            f"QPushButton {{ background:{CARD}; color:{TEXT};"
            f" border:1px solid {BORDER}; border-radius:19px; }}"
            f"QPushButton:hover {{ border-color:{PRIMARY}; color:{PRIMARY}; }}"
        )
        geri.clicked.connect(self.reject)
        tl.addWidget(geri)

        baslik = QLabel("Ödeme")
        baslik.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        baslik.setStyleSheet(f"color:{TEXT};")
        baslik.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tl.addWidget(baslik, 1)
        tl.addSpacing(38)
        outer.addWidget(top)

        # Scroll
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(
            f"QScrollArea {{ background:{BG}; border:none; }}"
            f"QScrollBar:vertical {{ background:{BG}; width:6px; border-radius:3px; }}"
            f"QScrollBar::handle:vertical {{ background:{BORDER}; border-radius:3px; }}"
            f"QScrollBar::handle:vertical:hover {{ background:{PRIMARY}; }}"
            f"QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0; }}"
        )

        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")
        lay = QVBoxLayout(wrap)
        lay.setContentsMargins(18, 16, 18, 16)
        lay.setSpacing(14)

        # ── Üst özet kartı ──────────────────────────────────
        lay.addWidget(self.__ozet_karti())

        # ── Kayıtlı kartlar başlığı ─────────────────────────
        h = QHBoxLayout()
        h.addWidget(_lbl("Ödeme Yöntemi", bold=True, size=12, color=TEXT))
        h.addStretch()
        lay.addLayout(h)

        # Kart radio'ları
        self._kart_kart_lay = QVBoxLayout()
        self._kart_kart_lay.setSpacing(8)
        for k in self._kart_listesi:
            self._kart_kart_lay.addWidget(self.__kart_radio(k))
        lay.addLayout(self._kart_kart_lay)

        # ── Yeni Kart Ekle expander ─────────────────────────
        self._yeni_kart_btn = QPushButton("＋  Yeni Kart Ekle")
        self._yeni_kart_btn.setFixedHeight(44)
        self._yeni_kart_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._yeni_kart_btn.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        self._yeni_kart_btn.setStyleSheet(
            f"QPushButton {{ background:{CARD}; color:{PRIMARY};"
            f" border:1.5px dashed {BORDER}; border-radius:12px; padding:0 14px; }}"
            f"QPushButton:hover {{ border-color:{PRIMARY}; }}"
        )
        self._yeni_kart_btn.clicked.connect(self.__yeni_kart_toggle)
        lay.addWidget(self._yeni_kart_btn)

        # Yeni kart formu (gizli başlangıçta)
        self._yeni_kart_form = self.__yeni_kart_form()
        self._yeni_kart_form.hide()
        lay.addWidget(self._yeni_kart_form)

        lay.addStretch()
        scroll.setWidget(wrap)
        outer.addWidget(scroll, 1)

        # ── Alt: Ödemeyi Tamamla ────────────────────────────
        alt = QFrame()
        alt.setStyleSheet(f"background:{BG}; border-top:1px solid {BORDER_S};")
        al = QVBoxLayout(alt)
        al.setContentsMargins(18, 12, 18, 16)
        al.setSpacing(6)

        self._tamamla_btn = QPushButton(
            f"Ödemeyi Tamamla   {self.__toplam_str()}"
        )
        self._tamamla_btn.setFixedHeight(58)
        self._tamamla_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._tamamla_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        self._tamamla_btn.setStyleSheet(
            f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
            f" border:none; border-radius:14px; padding:0 22px; }}"
            f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
            f"QPushButton:disabled {{ background:{CARD2}; color:{MUTED}; }}"
        )
        self._tamamla_btn.clicked.connect(self.__odemeyi_tamamla)
        al.addWidget(self._tamamla_btn)

        guv = QLabel("🔒  Ödemeniz güvenle alınır. KDV dahildir.")
        guv.setFont(QFont("Segoe UI", 9))
        guv.setStyleSheet(f"color:{MUTED}; background:transparent;")
        guv.setAlignment(Qt.AlignmentFlag.AlignCenter)
        al.addWidget(guv)

        outer.addWidget(alt)
        return page

    # ── Üst özet kartı ──────────────────────────────────────
    def __ozet_karti(self):
        b = self.bilgi
        rental_type = (b.get("rental_type") or "minute")
        gun_sayisi  = int(b.get("gun_sayisi") or 0)
        dakika      = int(b.get("dakika") or 0)
        ek_km       = float(b.get("ek_km") or 0)
        toplam      = float(b.get("toplam_fiyat") or 0)
        arac_text   = b.get("arac") or "—"
        bas         = b.get("baslangic") or ""
        bit         = b.get("bitis") or datetime.now().strftime("%Y-%m-%d %H:%M")

        kart = QFrame()
        kart.setObjectName("OzKart")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        kart.setStyleSheet(
            f"QFrame#OzKart {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:18px; }}"
            f"QFrame#OzKart QLabel {{ background:transparent; border:none; }}"
        )
        sh = QGraphicsDropShadowEffect(kart)
        sh.setOffset(0, 4); sh.setBlurRadius(18); sh.setColor(QColor(0, 0, 0, 130))
        kart.setGraphicsEffect(sh)

        v = QVBoxLayout(kart)
        v.setContentsMargins(18, 14, 18, 14)
        v.setSpacing(10)

        # Başlık satırı: araç adı + tip rozeti
        h_row = QHBoxLayout()
        ad = _lbl(arac_text, bold=True, size=14)
        ad.setWordWrap(True)
        h_row.addWidget(ad, 1)
        tip_lbl = QLabel("GÜNLÜK" if rental_type == "daily" else "DAKİKALIK")
        tip_lbl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        tip_lbl.setStyleSheet(
            f"background:transparent; color:{PRIMARY};"
            f" border:1px solid {PRIMARY}; border-radius:8px;"
            f" padding:2px 8px; letter-spacing:1px;"
        )
        tip_lbl.setMinimumHeight(20)
        h_row.addWidget(tip_lbl, 0, Qt.AlignmentFlag.AlignTop)
        v.addLayout(h_row)

        sep1 = QFrame()
        sep1.setFixedHeight(1)
        sep1.setStyleSheet(f"background:{BORDER_S}; border:none;")
        v.addWidget(sep1)

        # Süre / km / saat satırları
        def kv_satir(label, value, value_color=TEXT):
            r = QHBoxLayout()
            l = QLabel(label)
            l.setFont(QFont("Segoe UI", 10))
            l.setStyleSheet(f"color:{MUTED};")
            vw = QLabel(value)
            vw.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            vw.setStyleSheet(f"color:{value_color};")
            r.addWidget(l); r.addStretch(); r.addWidget(vw)
            return r

        # Süre — günlük/dakikalık ayrımı
        if rental_type == "daily":
            sure_text = f"{gun_sayisi} gün"
        else:
            saat = dakika // 60; kalan = dakika % 60
            sure_text = (f"{saat} saat {kalan} dk" if saat else f"{kalan} dk")

        v.addLayout(kv_satir("Süre",       sure_text))
        if rental_type == "minute":
            v.addLayout(kv_satir("Mesafe", f"{ek_km:.1f} km"))
        if bas:
            v.addLayout(kv_satir("Başlangıç", bas[-8:] if len(bas) >= 8 else bas))
        if bit:
            v.addLayout(kv_satir("Bitiş",     bit[-8:] if len(bit) >= 8 else bit))

        sep2 = QFrame()
        sep2.setFixedHeight(1)
        sep2.setStyleSheet(f"background:{BORDER_S}; border:none;")
        v.addWidget(sep2)

        # Toplam — büyük gold
        tr = QHBoxLayout()
        t_lbl = QLabel("Toplam Ücret")
        t_lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        t_lbl.setStyleSheet(f"color:{TEXT};")
        tr.addWidget(t_lbl)
        tr.addStretch()
        t_v = QLabel(f"{toplam:,.2f} TL")
        t_v.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        t_v.setStyleSheet(f"color:{PRIMARY};")
        tr.addWidget(t_v)
        v.addLayout(tr)
        return kart

    def __toplam_str(self) -> str:
        toplam = float(self.bilgi.get("toplam_fiyat") or 0)
        return f"{toplam:,.2f} TL"

    # ── Kayıtlı kart radio satırı ───────────────────────────
    def __kart_radio(self, k):
        secili = (self._secili_kart_id == k["id"])
        kart = QFrame()
        kart.setObjectName(f"K_{k['id']}")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        # Seçili: 70px yüksek, normal 64
        kart.setMinimumHeight(70 if secili else 64)
        kart.setCursor(Qt.CursorShape.PointingHandCursor)
        bcol = PRIMARY if secili else BORDER_S
        bw   = 2 if secili else 1
        bg   = CARD2 if secili else CARD
        kart.setStyleSheet(
            f"QFrame#K_{k['id']} {{ background:{bg};"
            f" border:{bw}px solid {bcol}; border-radius:14px; }}"
            f"QFrame#K_{k['id']} QLabel {{ background:transparent; border:none; }}"
            f"QFrame#K_{k['id']}:hover {{ border-color:{PRIMARY}; background:{CARD2}; }}"
        )

        # Drop shadow — seçili olanda gold glow, normal'de hafif siyah
        sh = QGraphicsDropShadowEffect(kart)
        if secili:
            sh.setOffset(0, 4); sh.setBlurRadius(22)
            sh.setColor(QColor(212, 175, 55, 130))
        else:
            sh.setOffset(0, 3); sh.setBlurRadius(10)
            sh.setColor(QColor(0, 0, 0, 100))
        kart.setGraphicsEffect(sh)

        h = QHBoxLayout(kart)
        h.setContentsMargins(14, 10, 14, 10)
        h.setSpacing(12)

        # İkon
        ic = QLabel("💳")
        ic.setFixedSize(38, 38)
        ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ic.setFont(QFont("Segoe UI", 16))
        ic.setStyleSheet(
            f"background:{GLASS}; color:{PRIMARY};"
            f" border-radius:11px;"
        )
        h.addWidget(ic)

        # Bilgi
        col = QVBoxLayout()
        col.setSpacing(2)
        ad = _lbl(f"{k['marka']} •••• {k['son4']}", bold=True, size=12)
        col.addWidget(ad)
        alt = _lbl(f"{k['label']}  •  {k['exp']}", size=9, color=MUTED)
        col.addWidget(alt)
        h.addLayout(col, 1)

        # Radio dot
        dot = QLabel()
        dot.setFixedSize(20, 20)
        if secili:
            dot.setStyleSheet(
                f"background:{PRIMARY}; border:4px solid {CARD2};"
                f" border-radius:10px;"
            )
        else:
            dot.setStyleSheet(
                f"background:transparent; border:2px solid {BORDER};"
                f" border-radius:10px;"
            )
        h.addWidget(dot)

        # Hover animasyonu — drop shadow blur tween
        def _enter(_e, kart=kart, sh=sh, secili=secili):
            anim = QPropertyAnimation(sh, b"blurRadius", kart)
            anim.setDuration(180)
            anim.setStartValue(sh.blurRadius())
            anim.setEndValue(28 if not secili else 32)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
            kart._hover_anim = anim  # GC önlemi

        def _leave(_e, kart=kart, sh=sh, secili=secili):
            anim = QPropertyAnimation(sh, b"blurRadius", kart)
            anim.setDuration(220)
            anim.setStartValue(sh.blurRadius())
            anim.setEndValue(22 if secili else 10)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
            kart._hover_anim = anim

        kart.enterEvent = _enter   # type: ignore[assignment]
        kart.leaveEvent = _leave   # type: ignore[assignment]

        # Click — yumuşak seçim + animasyon
        def _click(_e, kid=k["id"]):
            self._secili_kart_id = kid
            self.__kart_listesini_yenile()
        kart.mousePressEvent = _click  # type: ignore[assignment]
        return kart

    def __kart_listesini_yenile(self):
        # Kart listesini temizle ve yeniden oluştur
        while self._kart_kart_lay.count():
            it = self._kart_kart_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        for k in self._kart_listesi:
            self._kart_kart_lay.addWidget(self.__kart_radio(k))
        # Yeni kart butonu metin
        if self._yeni_kart_acik:
            self._yeni_kart_btn.setText("−  Yeni Kart Formunu Kapat")
        else:
            self._yeni_kart_btn.setText("＋  Yeni Kart Ekle")

    def __yeni_kart_toggle(self):
        self._yeni_kart_acik = not self._yeni_kart_acik
        self.__kart_listesini_yenile()
        self.__yeni_kart_animasyon()

    def __yeni_kart_animasyon(self):
        """Form maximumHeight slide-down + input fade-in."""
        form = self._yeni_kart_form
        if self._yeni_kart_acik:
            # Aç: visible, height 0 → istenen
            form.setVisible(True)
            target_h = form.sizeHint().height()
            form.setMaximumHeight(0)
            anim = QPropertyAnimation(form, b"maximumHeight", self)
            anim.setDuration(280)
            anim.setStartValue(0)
            anim.setEndValue(target_h + 20)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
            self._form_anim = anim
            # Inputları sırayla fade-in
            self.__inputlari_fade_in()
        else:
            # Kapat: height → 0
            cur_h = form.height()
            anim = QPropertyAnimation(form, b"maximumHeight", self)
            anim.setDuration(220)
            anim.setStartValue(cur_h)
            anim.setEndValue(0)
            anim.setEasingCurve(QEasingCurve.Type.InCubic)
            anim.finished.connect(lambda: form.setVisible(False))
            anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
            self._form_anim = anim

    def __inputlari_fade_in(self):
        """Yeni kart inputlarını sırayla fade-in et."""
        widgets = [self._yk_no, self._yk_exp, self._yk_cvv, self._yk_ad]
        self._fade_anims = []
        for i, w in enumerate(widgets):
            eff = QGraphicsOpacityEffect(w)
            eff.setOpacity(0.0)
            w.setGraphicsEffect(eff)
            anim = QPropertyAnimation(eff, b"opacity", self)
            anim.setDuration(260)
            anim.setStartValue(0.0)
            anim.setEndValue(1.0)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            # Sırayla başlasın
            QTimer.singleShot(120 + i * 80, anim.start)
            self._fade_anims.append(anim)

    # ── Yeni Kart Formu ─────────────────────────────────────
    def __yeni_kart_form(self):
        kart = QFrame()
        kart.setObjectName("YkForm")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        kart.setStyleSheet(
            f"QFrame#YkForm {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:14px; }}"
            f"QFrame#YkForm QLabel {{ background:transparent; border:none; }}"
        )
        v = QVBoxLayout(kart)
        v.setContentsMargins(16, 14, 16, 14)
        v.setSpacing(10)

        v.addWidget(_lbl("Yeni Kart Bilgileri", bold=True, size=11, color=TEXT))

        def _inp(ph):
            e = QLineEdit()
            e.setPlaceholderText(ph)
            e.setMinimumHeight(40)
            e.setFont(QFont("Segoe UI", 11))
            e.setStyleSheet(
                f"QLineEdit {{ background:{GLASS}; color:{TEXT};"
                f" border:1px solid {BORDER_S}; border-radius:10px;"
                f" padding:0 14px; }}"
                f"QLineEdit:focus {{ border-color:{PRIMARY}; background:{CARD2}; }}"
            )
            return e

        # Kart numarası
        v.addWidget(_lbl("Kart Numarası", size=10, color=MUTED))
        self._yk_no = _inp("1234 5678 9012 3456")
        self._yk_no.setMaxLength(19)
        self._yk_no.textChanged.connect(self.__kart_no_format)
        v.addWidget(self._yk_no)

        # Son kullanma + CVV (yan yana)
        h = QHBoxLayout()
        h.setSpacing(10)
        c1 = QVBoxLayout(); c1.setSpacing(6)
        c1.addWidget(_lbl("Son Kullanma", size=10, color=MUTED))
        self._yk_exp = _inp("AA/YY")
        self._yk_exp.setMaxLength(5)
        self._yk_exp.textChanged.connect(self.__exp_format)
        c1.addWidget(self._yk_exp)
        h.addLayout(c1, 1)

        c2 = QVBoxLayout(); c2.setSpacing(6)
        c2.addWidget(_lbl("CVV", size=10, color=MUTED))
        self._yk_cvv = _inp("123")
        self._yk_cvv.setMaxLength(4)
        self._yk_cvv.setEchoMode(QLineEdit.EchoMode.Password)
        c2.addWidget(self._yk_cvv)
        h.addLayout(c2, 1)
        v.addLayout(h)

        # Kart adı (opsiyonel)
        v.addWidget(_lbl("Kart Adı (opsiyonel)", size=10, color=MUTED))
        self._yk_ad = _inp("ör. Ana Kart")
        v.addWidget(self._yk_ad)

        # Hata mesajı
        self._yk_err = QLabel("")
        self._yk_err.setFont(QFont("Segoe UI", 9))
        self._yk_err.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        self._yk_err.setMinimumHeight(16)
        self._yk_err.setWordWrap(True)
        v.addWidget(self._yk_err)
        return kart

    def __kart_no_format(self, val: str):
        # 4'lü gruplama
        s = _luhn_temiz(val)[:16]
        formatted = " ".join(s[i:i + 4] for i in range(0, len(s), 4))
        if formatted != val:
            cursor = self._yk_no.cursorPosition()
            self._yk_no.blockSignals(True)
            self._yk_no.setText(formatted)
            self._yk_no.setCursorPosition(min(len(formatted), cursor + 1))
            self._yk_no.blockSignals(False)

    def __exp_format(self, val: str):
        s = re.sub(r"\D", "", val or "")[:4]
        formatted = s if len(s) <= 2 else s[:2] + "/" + s[2:]
        if formatted != val:
            self._yk_exp.blockSignals(True)
            self._yk_exp.setText(formatted)
            self._yk_exp.blockSignals(False)

    def __yeni_kart_validate(self):
        no = _luhn_temiz(self._yk_no.text())
        if len(no) != 16:
            return False, "Kart numarası 16 hane olmalıdır."
        exp = self._yk_exp.text().strip()
        if not re.match(r"^\d{2}/\d{2}$", exp):
            return False, "Son kullanma tarihi AA/YY formatında olmalıdır."
        ay = int(exp[:2])
        if ay < 1 or ay > 12:
            return False, "Ay 01-12 aralığında olmalıdır."
        cvv = self._yk_cvv.text().strip()
        if not re.match(r"^\d{3,4}$", cvv):
            return False, "CVV 3 hane olmalıdır."
        return True, ""

    # ════════════════════════════════════════════════════════
    #   2. ÖDEME TAMAMLA — SPINNER + LOADING
    # ════════════════════════════════════════════════════════
    def __odemeyi_tamamla(self):
        # Yeni kart açıksa validate et
        if self._yeni_kart_acik:
            ok, msg = self.__yeni_kart_validate()
            if not ok:
                # Hata satırını kısa fade-in ile öne çıkar
                self._yk_err.setText(f"⚠  {msg}")
                self._yk_err.setStyleSheet(
                    f"color:{PRIMARY}; background:transparent; border:none;"
                )
                eff = QGraphicsOpacityEffect(self._yk_err)
                eff.setOpacity(0.0)
                self._yk_err.setGraphicsEffect(eff)
                anim = QPropertyAnimation(eff, b"opacity", self)
                anim.setDuration(220)
                anim.setStartValue(0.0)
                anim.setEndValue(1.0)
                anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
                self._err_fade = anim
                return
            self._yk_err.setText("")

        # Loading state
        self._tamamla_btn.setEnabled(False)
        self._spinner_frames = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
        self._spinner_idx = 0
        self._spinner_timer = QTimer(self)
        self._spinner_timer.timeout.connect(self.__spinner_tick)
        self._spinner_timer.start(90)
        self.__spinner_tick()
        # ~1.4 sn sonra success
        QTimer.singleShot(1400, self.__odeme_islemini_kaydet)

    def __spinner_tick(self):
        ch = self._spinner_frames[self._spinner_idx % len(self._spinner_frames)]
        self._spinner_idx += 1
        self._tamamla_btn.setText(f"  {ch}   Ödeme İşleniyor...")

    def __odeme_islemini_kaydet(self):
        # Spinner durdur
        if hasattr(self, "_spinner_timer") and self._spinner_timer:
            self._spinner_timer.stop()
        # Yeni kart açıksa kullanıcının kart listesine kaydet
        if self._yeni_kart_acik and self._kullanici_id:
            try:
                kart_ekle(
                    self._kullanici_id,
                    self._yk_no.text(),
                    self._yk_exp.text(),
                    self._yk_ad.text(),
                )
            except Exception:
                pass
        kid = self.bilgi.get("kiralama_id")
        if kid is not None:
            try:
                self.backend.kiralama_odeme_yap(kid, method="card")
            except Exception:
                pass
        self._odeme_basarili = True
        # Success ekranını doldur ve animasyonlarla göster
        self.__success_doldur()
        self._stack.setCurrentIndex(1)
        # Page render edildikten sonra animasyonları başlat
        QTimer.singleShot(20, self.__success_animasyon_baslat)

    # ════════════════════════════════════════════════════════
    #   3. SUCCESS SAYFASI — bounce + fade-in + slide-up + confetti
    # ════════════════════════════════════════════════════════
    def __success_sayfasi(self):
        page = QWidget()
        page.setStyleSheet(f"background:{BG};")

        # Confetti — sayfanın arka katmanı (mouse transparent)
        self._confetti = _ConfettiWidget(page)
        self._confetti.setGeometry(0, 0, 420, 800)
        self._confetti.lower()

        v = QVBoxLayout(page)
        v.setContentsMargins(28, 40, 28, 28)
        v.setSpacing(0)

        v.addStretch()

        # Big check ikon — animasyonlu (minimumSize tween ile büyütme)
        ico_wrap = QWidget()
        ico_wrap.setFixedHeight(140)
        ico_wrap_lay = QHBoxLayout(ico_wrap)
        ico_wrap_lay.setContentsMargins(0, 0, 0, 0)
        ico_wrap_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._suc_ico = QLabel("✓")
        self._suc_ico.setFixedSize(0, 0)  # Başlangıçta görünmez
        self._suc_ico.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._suc_ico.setFont(QFont("Segoe UI", 56, QFont.Weight.Bold))
        self._suc_ico.setStyleSheet(
            f"background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
            f" border-radius:60px;"
        )
        sh = QGraphicsDropShadowEffect(self._suc_ico)
        sh.setOffset(0, 6); sh.setBlurRadius(28)
        sh.setColor(QColor(212, 175, 55, 160))
        self._suc_ico.setGraphicsEffect(sh)
        ico_wrap_lay.addWidget(self._suc_ico)
        v.addWidget(ico_wrap)
        v.addSpacing(16)

        # Başlık (fade-in)
        self._suc_baslik = QLabel("Ödeme Başarılı")
        self._suc_baslik.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        self._suc_baslik.setStyleSheet(f"color:{TEXT}; background:transparent;")
        self._suc_baslik.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._suc_baslik_eff = QGraphicsOpacityEffect(self._suc_baslik)
        self._suc_baslik_eff.setOpacity(0.0)
        self._suc_baslik.setGraphicsEffect(self._suc_baslik_eff)
        v.addWidget(self._suc_baslik)
        v.addSpacing(6)

        self._suc_alt = QLabel("Yolculuğunuz için teşekkür ederiz.")
        self._suc_alt.setFont(QFont("Segoe UI", 11))
        self._suc_alt.setStyleSheet(f"color:{TEXT2}; background:transparent;")
        self._suc_alt.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._suc_alt_eff = QGraphicsOpacityEffect(self._suc_alt)
        self._suc_alt_eff.setOpacity(0.0)
        self._suc_alt.setGraphicsEffect(self._suc_alt_eff)
        v.addWidget(self._suc_alt)
        v.addSpacing(28)

        # Özet kartı (slide-up + fade-in için outer wrapper)
        self._suc_oz_wrap = QWidget()
        self._suc_oz_wrap_lay = QVBoxLayout(self._suc_oz_wrap)
        self._suc_oz_wrap_lay.setContentsMargins(0, 0, 0, 0)
        self._suc_oz_wrap_lay.setSpacing(0)

        oz = QFrame()
        oz.setObjectName("Sucz")
        oz.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        oz.setStyleSheet(
            f"QFrame#Sucz {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:14px; }}"
            f"QFrame#Sucz QLabel {{ background:transparent; border:none; }}"
        )
        ozl = QVBoxLayout(oz)
        ozl.setContentsMargins(20, 16, 20, 16)
        ozl.setSpacing(8)

        # Araç
        ar = QHBoxLayout()
        ar.addWidget(_lbl("Araç", size=10, color=MUTED))
        ar.addStretch()
        self._suc_arac = _lbl("—", bold=True, size=11)
        ar.addWidget(self._suc_arac)
        ozl.addLayout(ar)

        # Tip
        tip_row = QHBoxLayout()
        tip_row.addWidget(_lbl("Kiralama Tipi", size=10, color=MUTED))
        tip_row.addStretch()
        self._suc_tip = _lbl("—", bold=True, size=11)
        tip_row.addWidget(self._suc_tip)
        ozl.addLayout(tip_row)

        # Süre
        sure_row = QHBoxLayout()
        sure_row.addWidget(_lbl("Süre", size=10, color=MUTED))
        sure_row.addStretch()
        self._suc_sure = _lbl("—", bold=True, size=11)
        sure_row.addWidget(self._suc_sure)
        ozl.addLayout(sure_row)

        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background:{BORDER_S}; border:none;")
        ozl.addWidget(sep)

        tr = QHBoxLayout()
        tr.addWidget(_lbl("Toplam Ücret", bold=True, size=11))
        tr.addStretch()
        self._suc_toplam = QLabel("—")
        self._suc_toplam.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        self._suc_toplam.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        tr.addWidget(self._suc_toplam)
        ozl.addLayout(tr)

        kart_row = QHBoxLayout()
        kart_row.addWidget(_lbl("Yöntem", size=10, color=MUTED))
        kart_row.addStretch()
        self._suc_method = _lbl("Kredi Kartı", size=10, color=TEXT2)
        kart_row.addWidget(self._suc_method)
        ozl.addLayout(kart_row)

        self._suc_oz_wrap_lay.addWidget(oz)
        self._suc_oz_eff = QGraphicsOpacityEffect(self._suc_oz_wrap)
        self._suc_oz_eff.setOpacity(0.0)
        self._suc_oz_wrap.setGraphicsEffect(self._suc_oz_eff)
        v.addWidget(self._suc_oz_wrap)
        v.addStretch()

        # Buton
        self._suc_btn = QPushButton("Kiralamalarıma Git  →")
        self._suc_btn.setFixedHeight(58)
        self._suc_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._suc_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        self._suc_btn.setStyleSheet(
            f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
            f" border:none; border-radius:14px; padding:0 22px; }}"
            f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
        )
        self._suc_btn.clicked.connect(self.accept)
        self._suc_btn_eff = QGraphicsOpacityEffect(self._suc_btn)
        self._suc_btn_eff.setOpacity(0.0)
        self._suc_btn.setGraphicsEffect(self._suc_btn_eff)
        v.addWidget(self._suc_btn)

        # Confetti widget'ı page boyutuna uydur
        page.resizeEvent = lambda _e: self._confetti.setGeometry(
            0, 0, page.width(), page.height()
        )
        return page

    def __success_doldur(self):
        b = self.bilgi
        self._suc_arac.setText(b.get("arac") or "—")
        self._suc_toplam.setText(self.__toplam_str())

        # Tip etiketi
        rt = b.get("rental_type") or "minute"
        self._suc_tip.setText("Günlük" if rt == "daily" else "Dakikalık")

        # Süre
        if rt == "daily":
            gun = int(b.get("gun_sayisi") or 1)
            self._suc_sure.setText(f"{gun} gün")
        else:
            dakika = int(b.get("dakika") or 0)
            saat = dakika // 60; kalan = dakika % 60
            self._suc_sure.setText(
                f"{saat} saat {kalan} dk" if saat else f"{kalan} dk"
            )

        # Yöntem
        if self._yeni_kart_acik:
            no = _luhn_temiz(self._yk_no.text())
            self._suc_method.setText(
                f"Yeni Kart •••• {no[-4:] if len(no) >= 4 else '----'}"
            )
        else:
            kart = next(
                (k for k in self._kart_listesi if k["id"] == self._secili_kart_id),
                None,
            )
            if kart:
                self._suc_method.setText(f"{kart['marka']} •••• {kart['son4']}")

    def __success_animasyon_baslat(self):
        """
        Akış:
          0   ms: ✓ scale 0→128 (OutBack)
          200 ms: confetti başlar
          240 ms: başlık fade-in
          360 ms: alt yazı fade-in
          480 ms: özet kartı slide-up + fade-in
          720 ms: buton fade-in
        """
        # 1) Check icon — minimumSize 0→128 + maximumSize aynı tween (overshoot için OutBack)
        s_anim = QPropertyAnimation(self._suc_ico, b"minimumSize", self)
        s_anim.setDuration(520)
        s_anim.setStartValue(QSize(0, 0))
        s_anim.setEndValue(QSize(128, 128))
        s_anim.setEasingCurve(QEasingCurve.Type.OutBack)
        s_anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)

        s_anim2 = QPropertyAnimation(self._suc_ico, b"maximumSize", self)
        s_anim2.setDuration(520)
        s_anim2.setStartValue(QSize(0, 0))
        s_anim2.setEndValue(QSize(128, 128))
        s_anim2.setEasingCurve(QEasingCurve.Type.OutBack)
        s_anim2.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
        # GC önle
        self._suc_anims = [s_anim, s_anim2]

        # 2) Confetti
        QTimer.singleShot(200, self._confetti.start)
        # 4 saniye sonra confetti'yi yumuşak durdur
        QTimer.singleShot(4200, self._confetti.stop)

        # 3) Başlık fade-in
        def _fade(eff, delay, dur=320):
            anim = QPropertyAnimation(eff, b"opacity", self)
            anim.setDuration(dur)
            anim.setStartValue(0.0)
            anim.setEndValue(1.0)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            QTimer.singleShot(delay, anim.start)
            self._suc_anims.append(anim)

        _fade(self._suc_baslik_eff, 240)
        _fade(self._suc_alt_eff,    360)
        _fade(self._suc_oz_eff,     480, dur=420)
        _fade(self._suc_btn_eff,    720)

        # 4) Özet kartı slide-up — geometry'yi tween et (yukarı çıkar)
        def _slide_up():
            geo = self._suc_oz_wrap.geometry()
            start_geo = QRect(geo.x(), geo.y() + 22, geo.width(), geo.height())
            end_geo   = QRect(geo.x(), geo.y(),      geo.width(), geo.height())
            self._suc_oz_wrap.setGeometry(start_geo)
            anim = QPropertyAnimation(self._suc_oz_wrap, b"geometry", self)
            anim.setDuration(420)
            anim.setStartValue(start_geo)
            anim.setEndValue(end_geo)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
            self._suc_anims.append(anim)

        QTimer.singleShot(480, _slide_up)

    def odeme_tamamlandi_mi(self) -> bool:
        return self._odeme_basarili


# ============================================================
#   ÖDEME YÖNTEMLERİ — kayıtlı kartları yönet
# ============================================================
class OdemeYontemleriDialog(QDialog):
    """Profil → Ödemeler menüsünden açılır.
    Kayıtlı kartları listeler, yeni kart eklemeye + kart silmeye izin verir.
    """

    def __init__(self, kullanici_id, parent=None):
        super().__init__(parent)
        self._kullanici_id = kullanici_id
        self.setWindowTitle("Ödeme Yöntemlerim")
        self.setFixedSize(420, 800)
        self.setStyleSheet(
            f"QDialog {{ background:{BG}; color:{TEXT}; }}"
            f"QDialog QLabel {{ background:transparent; border:none; }}"
        )

        ana = QVBoxLayout(self)
        ana.setContentsMargins(0, 0, 0, 0)
        ana.setSpacing(0)

        # Üst bar
        top = QFrame()
        top.setFixedHeight(56)
        top.setStyleSheet(
            f"QFrame {{ background:{BG}; border-bottom:1px solid {BORDER_S}; }}"
            f"QFrame QLabel {{ background:transparent; border:none; }}"
        )
        tl = QHBoxLayout(top)
        tl.setContentsMargins(14, 8, 14, 8)
        tl.setSpacing(10)

        geri = QPushButton("←")
        geri.setFixedSize(38, 38)
        geri.setCursor(Qt.CursorShape.PointingHandCursor)
        geri.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        geri.setStyleSheet(
            f"QPushButton {{ background:{CARD}; color:{TEXT};"
            f" border:1px solid {BORDER}; border-radius:19px; }}"
            f"QPushButton:hover {{ border-color:{PRIMARY}; color:{PRIMARY}; }}"
        )
        geri.clicked.connect(self.accept)
        tl.addWidget(geri)
        b = QLabel("Ödeme Yöntemlerim")
        b.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        b.setStyleSheet(f"color:{TEXT};")
        b.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tl.addWidget(b, 1)
        tl.addSpacing(38)
        ana.addWidget(top)

        # Scroll
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(
            f"QScrollArea {{ background:{BG}; border:none; }}"
            f"QScrollBar:vertical {{ background:{BG}; width:6px; border-radius:3px; }}"
            f"QScrollBar::handle:vertical {{ background:{BORDER}; border-radius:3px; }}"
            f"QScrollBar::handle:vertical:hover {{ background:{PRIMARY}; }}"
            f"QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0; }}"
        )

        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")
        lay = QVBoxLayout(wrap)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        # Başlık satırı
        hh = QHBoxLayout()
        hh.addWidget(_lbl("Kayıtlı Kartlar", bold=True, size=12, color=TEXT))
        hh.addStretch()
        self._sayi_lbl = QLabel("0 kart")
        self._sayi_lbl.setFont(QFont("Segoe UI", 9))
        self._sayi_lbl.setStyleSheet(f"color:{MUTED}; background:transparent;")
        hh.addWidget(self._sayi_lbl)
        lay.addLayout(hh)

        # Kart listesi
        self._liste_lay = QVBoxLayout()
        self._liste_lay.setSpacing(8)
        lay.addLayout(self._liste_lay)

        # Yeni Kart Ekle butonu
        self._yeni_btn = QPushButton("＋  Yeni Kart Ekle")
        self._yeni_btn.setFixedHeight(46)
        self._yeni_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._yeni_btn.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        self._yeni_btn.setStyleSheet(
            f"QPushButton {{ background:{CARD}; color:{PRIMARY};"
            f" border:1.5px dashed {BORDER}; border-radius:12px; padding:0 14px; }}"
            f"QPushButton:hover {{ border-color:{PRIMARY}; }}"
        )
        self._yeni_btn.clicked.connect(self.__yeni_form_toggle)
        lay.addWidget(self._yeni_btn)

        # Yeni kart formu
        self._yeni_form = self.__yeni_kart_form()
        self._yeni_form.hide()
        lay.addWidget(self._yeni_form)

        lay.addStretch()
        scroll.setWidget(wrap)
        ana.addWidget(scroll, 1)

        # Liste yükle
        self.__listeyi_yenile()

    def __yeni_kart_form(self):
        kart = QFrame()
        kart.setObjectName("YnForm")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        kart.setStyleSheet(
            f"QFrame#YnForm {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:14px; }}"
            f"QFrame#YnForm QLabel {{ background:transparent; border:none; }}"
        )
        v = QVBoxLayout(kart)
        v.setContentsMargins(16, 14, 16, 14)
        v.setSpacing(10)
        v.addWidget(_lbl("Yeni Kart Bilgileri", bold=True, size=11, color=TEXT))

        def _inp(ph, max_len=None, password=False):
            e = QLineEdit()
            e.setPlaceholderText(ph)
            e.setMinimumHeight(40)
            e.setFont(QFont("Segoe UI", 11))
            e.setStyleSheet(
                f"QLineEdit {{ background:{GLASS}; color:{TEXT};"
                f" border:1px solid {BORDER_S}; border-radius:10px;"
                f" padding:0 14px; }}"
                f"QLineEdit:focus {{ border-color:{PRIMARY}; background:{CARD2}; }}"
            )
            if max_len:
                e.setMaxLength(max_len)
            if password:
                e.setEchoMode(QLineEdit.EchoMode.Password)
            return e

        v.addWidget(_lbl("Kart Numarası", size=10, color=MUTED))
        self._oy_no = _inp("1234 5678 9012 3456", max_len=19)
        self._oy_no.textChanged.connect(self.__no_format)
        v.addWidget(self._oy_no)

        h = QHBoxLayout()
        h.setSpacing(10)
        c1 = QVBoxLayout(); c1.setSpacing(6)
        c1.addWidget(_lbl("Son Kullanma", size=10, color=MUTED))
        self._oy_exp = _inp("AA/YY", max_len=5)
        self._oy_exp.textChanged.connect(self.__exp_format)
        c1.addWidget(self._oy_exp)
        h.addLayout(c1, 1)

        c2 = QVBoxLayout(); c2.setSpacing(6)
        c2.addWidget(_lbl("CVV", size=10, color=MUTED))
        self._oy_cvv = _inp("123", max_len=4, password=True)
        c2.addWidget(self._oy_cvv)
        h.addLayout(c2, 1)
        v.addLayout(h)

        v.addWidget(_lbl("Kart Adı (opsiyonel)", size=10, color=MUTED))
        self._oy_ad = _inp("ör. Ana Kart")
        v.addWidget(self._oy_ad)

        self._oy_err = QLabel("")
        self._oy_err.setFont(QFont("Segoe UI", 9))
        self._oy_err.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        self._oy_err.setMinimumHeight(16)
        self._oy_err.setWordWrap(True)
        v.addWidget(self._oy_err)

        kaydet = QPushButton("Kartı Kaydet")
        kaydet.setFixedHeight(44)
        kaydet.setCursor(Qt.CursorShape.PointingHandCursor)
        kaydet.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        kaydet.setStyleSheet(
            f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
            f" border:none; border-radius:11px; padding:0 18px; }}"
            f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
        )
        kaydet.clicked.connect(self.__kart_kaydet)
        v.addWidget(kaydet)
        return kart

    def __no_format(self, val):
        s = _luhn_temiz(val)[:16]
        formatted = " ".join(s[i:i + 4] for i in range(0, len(s), 4))
        if formatted != val:
            self._oy_no.blockSignals(True)
            self._oy_no.setText(formatted)
            self._oy_no.blockSignals(False)

    def __exp_format(self, val):
        s = re.sub(r"\D", "", val or "")[:4]
        formatted = s if len(s) <= 2 else s[:2] + "/" + s[2:]
        if formatted != val:
            self._oy_exp.blockSignals(True)
            self._oy_exp.setText(formatted)
            self._oy_exp.blockSignals(False)

    def __yeni_form_toggle(self):
        if self._yeni_form.isVisible():
            self._yeni_form.hide()
            self._yeni_btn.setText("＋  Yeni Kart Ekle")
        else:
            self._yeni_form.show()
            self._yeni_btn.setText("−  Formu Kapat")

    def __kart_kaydet(self):
        no = _luhn_temiz(self._oy_no.text())
        if len(no) != 16:
            self._oy_err.setText("⚠  Kart numarası 16 hane olmalıdır.")
            return
        exp = self._oy_exp.text().strip()
        if not re.match(r"^\d{2}/\d{2}$", exp):
            self._oy_err.setText("⚠  Son kullanma AA/YY formatında olmalıdır.")
            return
        cvv = self._oy_cvv.text().strip()
        if not re.match(r"^\d{3,4}$", cvv):
            self._oy_err.setText("⚠  CVV 3 hane olmalıdır.")
            return

        kart_ekle(self._kullanici_id, no, exp, self._oy_ad.text() or "Yeni Kart")
        # Form temizle + kapat
        for w in (self._oy_no, self._oy_exp, self._oy_cvv, self._oy_ad):
            w.clear()
        self._oy_err.setText("")
        self.__yeni_form_toggle()
        self.__listeyi_yenile()

    def __listeyi_yenile(self):
        # Eski kartları temizle
        while self._liste_lay.count():
            it = self._liste_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()

        kartlar = kart_listesi_getir(self._kullanici_id)
        self._sayi_lbl.setText(f"{len(kartlar)} kart")

        if not kartlar:
            empty = QLabel("Henüz kayıtlı kart yok.")
            empty.setFont(QFont("Segoe UI", 10))
            empty.setStyleSheet(f"color:{MUTED}; padding:24px; background:transparent;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._liste_lay.addWidget(empty)
            return

        for k in kartlar:
            self._liste_lay.addWidget(self.__kart_satiri(k))

    def __kart_satiri(self, k):
        kart = QFrame()
        kart.setObjectName(f"OK_{k['id']}")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        kart.setMinimumHeight(72)
        kart.setStyleSheet(
            f"QFrame#OK_{k['id']} {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:14px; }}"
            f"QFrame#OK_{k['id']} QLabel {{ background:transparent; border:none; }}"
            f"QFrame#OK_{k['id']}:hover {{ border-color:{PRIMARY}; background:{CARD2}; }}"
        )
        sh = QGraphicsDropShadowEffect(kart)
        sh.setOffset(0, 3); sh.setBlurRadius(12); sh.setColor(QColor(0, 0, 0, 110))
        kart.setGraphicsEffect(sh)

        h = QHBoxLayout(kart)
        h.setContentsMargins(14, 10, 10, 10)
        h.setSpacing(12)

        ic = QLabel("💳")
        ic.setFixedSize(40, 40)
        ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ic.setFont(QFont("Segoe UI", 16))
        ic.setStyleSheet(f"background:{GLASS}; color:{PRIMARY}; border-radius:11px;")
        h.addWidget(ic)

        col = QVBoxLayout()
        col.setSpacing(2)
        ad = _lbl(f"{k['marka']} •••• {k['son4']}", bold=True, size=12)
        col.addWidget(ad)
        alt = _lbl(f"{k.get('label', 'Kart')}  •  Son kullanma {k['exp']}",
                   size=9, color=MUTED)
        col.addWidget(alt)
        h.addLayout(col, 1)

        sil = QPushButton("✕")
        sil.setFixedSize(36, 36)
        sil.setCursor(Qt.CursorShape.PointingHandCursor)
        sil.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        sil.setStyleSheet(
            f"QPushButton {{ background:transparent; color:{MUTED};"
            f" border:1px solid {BORDER}; border-radius:18px; }}"
            f"QPushButton:hover {{ color:{DANGER}; border-color:{DANGER}; }}"
        )
        sil.clicked.connect(lambda _, kid=k["id"]: self.__kart_sil(kid))
        h.addWidget(sil)
        return kart

    def __kart_sil(self, kart_id):
        kart_sil(self._kullanici_id, kart_id)
        self.__listeyi_yenile()


# ============================================================
#   BAKİYE YÜKLE
# ============================================================
class BakiyeYukleDialog(QDialog):
    """Cüzdan + butonu → tutar girişi + kart seçimi + yükleme."""

    def __init__(self, kullanici_id, mevcut_bakiye=0.0, parent=None):
        super().__init__(parent)
        self._kullanici_id = kullanici_id
        self._mevcut       = float(mevcut_bakiye or 0)
        self._kart_listesi = kart_listesi_getir(kullanici_id)
        self._secili_kart_id = (
            self._kart_listesi[0]["id"] if self._kart_listesi else None
        )
        self._yuklenen     = 0.0
        self._basarili     = False

        self.setWindowTitle("Bakiye Yükle")
        self.setFixedSize(420, 800)
        self.setStyleSheet(
            f"QDialog {{ background:{BG}; color:{TEXT}; }}"
            f"QDialog QLabel {{ background:transparent; border:none; }}"
        )

        ana = QVBoxLayout(self)
        ana.setContentsMargins(0, 0, 0, 0)
        ana.setSpacing(0)

        self._stack = QStackedWidget()
        self._stack.addWidget(self.__form_sayfasi())
        self._stack.addWidget(self.__success_sayfasi())
        ana.addWidget(self._stack)

    # ── Form sayfası ────────────────────────────────────────
    def __form_sayfasi(self):
        page = QWidget()
        page.setStyleSheet(f"background:{BG};")
        outer = QVBoxLayout(page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Üst bar
        top = QFrame()
        top.setFixedHeight(56)
        top.setStyleSheet(
            f"QFrame {{ background:{BG}; border-bottom:1px solid {BORDER_S}; }}"
            f"QFrame QLabel {{ background:transparent; border:none; }}"
        )
        tl = QHBoxLayout(top)
        tl.setContentsMargins(14, 8, 14, 8)
        tl.setSpacing(10)
        geri = QPushButton("←")
        geri.setFixedSize(38, 38)
        geri.setCursor(Qt.CursorShape.PointingHandCursor)
        geri.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        geri.setStyleSheet(
            f"QPushButton {{ background:{CARD}; color:{TEXT};"
            f" border:1px solid {BORDER}; border-radius:19px; }}"
            f"QPushButton:hover {{ border-color:{PRIMARY}; color:{PRIMARY}; }}"
        )
        geri.clicked.connect(self.reject)
        tl.addWidget(geri)
        b = QLabel("Bakiye Yükle")
        b.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        b.setStyleSheet(f"color:{TEXT};")
        b.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tl.addWidget(b, 1)
        tl.addSpacing(38)
        outer.addWidget(top)

        # Scroll
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(
            f"QScrollArea {{ background:{BG}; border:none; }}"
            f"QScrollBar:vertical {{ background:{BG}; width:6px; border-radius:3px; }}"
            f"QScrollBar::handle:vertical {{ background:{BORDER}; border-radius:3px; }}"
            f"QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0; }}"
        )

        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")
        lay = QVBoxLayout(wrap)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(14)

        # Mevcut bakiye kartı
        bak = QFrame()
        bak.setObjectName("BakKart")
        bak.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        bak.setStyleSheet(
            f"QFrame#BakKart {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 #1F1810, stop:1 #2A2010);"
            f" border:1px solid #3A2F1A; border-radius:18px; }}"
            f"QFrame#BakKart QLabel {{ background:transparent; border:none; }}"
        )
        bv = QVBoxLayout(bak)
        bv.setContentsMargins(20, 16, 20, 16)
        bv.setSpacing(2)
        bv.addWidget(_lbl("Mevcut Bakiye", size=10, color=MUTED))
        b_lbl = QLabel(f"{self._mevcut:,.2f} TL")
        b_lbl.setFont(QFont("Segoe UI", 26, QFont.Weight.Bold))
        b_lbl.setStyleSheet(f"color:{PRIMARY};")
        bv.addWidget(b_lbl)
        lay.addWidget(bak)

        # Tutar girişi
        lay.addWidget(_lbl("Yüklenecek Tutar", bold=True, size=12, color=TEXT))
        self._tutar_input = QLineEdit()
        self._tutar_input.setPlaceholderText("0,00")
        self._tutar_input.setMinimumHeight(56)
        self._tutar_input.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        self._tutar_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._tutar_input.setStyleSheet(
            f"QLineEdit {{ background:{CARD}; color:{PRIMARY};"
            f" border:1.5px solid {BORDER_S}; border-radius:14px;"
            f" padding:0 18px; }}"
            f"QLineEdit:focus {{ border-color:{PRIMARY}; background:{CARD2}; }}"
        )
        self._tutar_input.textChanged.connect(self.__tutar_format)
        lay.addWidget(self._tutar_input)

        # Hızlı tutar butonları
        hz_row = QHBoxLayout()
        hz_row.setSpacing(6)
        for tut in (100, 250, 500, 1000):
            b = QPushButton(f"+{tut} TL")
            b.setFixedHeight(36)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            b.setStyleSheet(
                f"QPushButton {{ background:{CARD}; color:{PRIMARY};"
                f" border:1px solid {BORDER}; border-radius:11px; padding:0 14px; }}"
                f"QPushButton:hover {{ border-color:{PRIMARY}; background:{CARD2}; }}"
            )
            b.clicked.connect(lambda _, t=tut: self.__hizli_tutar(t))
            hz_row.addWidget(b, 1)
        lay.addLayout(hz_row)

        # Kart seçimi
        lay.addSpacing(4)
        lay.addWidget(_lbl("Ödeme Kartı", bold=True, size=12, color=TEXT))
        self._kart_lay = QVBoxLayout()
        self._kart_lay.setSpacing(8)
        lay.addLayout(self._kart_lay)
        self.__kart_listesini_yenile()

        # Hata mesajı
        self._err_lbl = QLabel("")
        self._err_lbl.setFont(QFont("Segoe UI", 9))
        self._err_lbl.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        self._err_lbl.setMinimumHeight(16)
        self._err_lbl.setWordWrap(True)
        lay.addWidget(self._err_lbl)

        lay.addStretch()
        scroll.setWidget(wrap)
        outer.addWidget(scroll, 1)

        # Alt: Yükle butonu
        alt = QFrame()
        alt.setStyleSheet(f"background:{BG}; border-top:1px solid {BORDER_S};")
        al = QVBoxLayout(alt)
        al.setContentsMargins(18, 12, 18, 16)
        al.setSpacing(6)

        self._yukle_btn = QPushButton("₺  Bakiye Yükle")
        self._yukle_btn.setFixedHeight(58)
        self._yukle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._yukle_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        self._yukle_btn.setStyleSheet(
            f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
            f" border:none; border-radius:14px; padding:0 22px; }}"
            f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
            f"QPushButton:disabled {{ background:{CARD2}; color:{MUTED}; }}"
        )
        self._yukle_btn.clicked.connect(self.__yukle)
        al.addWidget(self._yukle_btn)

        guv = QLabel("🔒  Güvenli ödeme — KDV dahildir.")
        guv.setFont(QFont("Segoe UI", 9))
        guv.setStyleSheet(f"color:{MUTED}; background:transparent;")
        guv.setAlignment(Qt.AlignmentFlag.AlignCenter)
        al.addWidget(guv)

        outer.addWidget(alt)
        return page

    def __tutar_format(self, val):
        # Sadece rakam ve virgül kalsın
        s = re.sub(r"[^\d,]", "", val or "")
        # En fazla bir virgül
        if s.count(",") > 1:
            parts = s.split(",")
            s = parts[0] + "," + "".join(parts[1:])[:2]
        # Virgül sonrası max 2 hane
        if "," in s:
            tam, ond = s.split(",", 1)
            s = tam + "," + ond[:2]
        if s != val:
            self._tutar_input.blockSignals(True)
            self._tutar_input.setText(s)
            self._tutar_input.blockSignals(False)

    def __hizli_tutar(self, tut):
        self._tutar_input.setText(f"{tut}")

    def __kart_listesini_yenile(self):
        while self._kart_lay.count():
            it = self._kart_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        self._kart_listesi = kart_listesi_getir(self._kullanici_id)
        if not self._kart_listesi:
            self._kart_lay.addWidget(_lbl(
                "Henüz kayıtlı kart yok. Önce Profil → Ödemeler'den kart ekleyin.",
                size=10, color=MUTED,
            ))
            return
        if self._secili_kart_id not in [k["id"] for k in self._kart_listesi]:
            self._secili_kart_id = self._kart_listesi[0]["id"]
        for k in self._kart_listesi:
            self._kart_lay.addWidget(self.__kart_radio(k))

    def __kart_radio(self, k):
        secili = (self._secili_kart_id == k["id"])
        kart = QFrame()
        kart.setObjectName(f"BK_{k['id']}")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        kart.setMinimumHeight(60)
        kart.setCursor(Qt.CursorShape.PointingHandCursor)
        bcol = PRIMARY if secili else BORDER_S
        bw   = 2 if secili else 1
        bg   = CARD2 if secili else CARD
        kart.setStyleSheet(
            f"QFrame#BK_{k['id']} {{ background:{bg};"
            f" border:{bw}px solid {bcol}; border-radius:12px; }}"
            f"QFrame#BK_{k['id']} QLabel {{ background:transparent; border:none; }}"
        )
        h = QHBoxLayout(kart)
        h.setContentsMargins(14, 8, 14, 8)
        h.setSpacing(12)
        ic = QLabel("💳")
        ic.setFixedSize(34, 34)
        ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ic.setFont(QFont("Segoe UI", 14))
        ic.setStyleSheet(f"background:{GLASS}; color:{PRIMARY}; border-radius:10px;")
        h.addWidget(ic)
        col = QVBoxLayout()
        col.setSpacing(2)
        col.addWidget(_lbl(f"{k['marka']} •••• {k['son4']}", bold=True, size=11))
        col.addWidget(_lbl(f"{k.get('label', 'Kart')}  •  {k['exp']}",
                           size=9, color=MUTED))
        h.addLayout(col, 1)
        dot = QLabel()
        dot.setFixedSize(18, 18)
        if secili:
            dot.setStyleSheet(
                f"background:{PRIMARY}; border:3px solid {CARD2};"
                f" border-radius:9px;"
            )
        else:
            dot.setStyleSheet(
                f"background:transparent; border:2px solid {BORDER};"
                f" border-radius:9px;"
            )
        h.addWidget(dot)

        def _click(_e, kid=k["id"]):
            self._secili_kart_id = kid
            self.__kart_listesini_yenile()
        kart.mousePressEvent = _click  # type: ignore[assignment]
        return kart

    def __yukle(self):
        # Tutar parse
        text = (self._tutar_input.text() or "").strip().replace(",", ".")
        try:
            tutar = float(text)
        except ValueError:
            self._err_lbl.setText("⚠  Geçerli bir tutar girin.")
            return
        if tutar <= 0:
            self._err_lbl.setText("⚠  Tutar 0'dan büyük olmalıdır.")
            return
        if tutar > 100_000:
            self._err_lbl.setText("⚠  Tek seferde en fazla 100.000 TL yüklenebilir.")
            return
        if not self._secili_kart_id:
            self._err_lbl.setText("⚠  Önce bir kart seçin veya kart ekleyin.")
            return
        self._err_lbl.setText("")

        # Loading
        self._yukle_btn.setEnabled(False)
        self._yukle_btn.setText("İşleniyor...")
        self._spinner_idx = 0
        self._spinner_frames = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
        self._spinner_timer = QTimer(self)

        def tick():
            ch = self._spinner_frames[self._spinner_idx % len(self._spinner_frames)]
            self._spinner_idx += 1
            self._yukle_btn.setText(f"  {ch}   Yükleniyor...")
        self._spinner_timer.timeout.connect(tick)
        self._spinner_timer.start(90)
        tick()

        def finish():
            self._spinner_timer.stop()
            self._yuklenen = tutar
            self._basarili = True
            self.__success_doldur()
            self._stack.setCurrentIndex(1)
        QTimer.singleShot(1200, finish)

    # ── Success sayfası ─────────────────────────────────────
    def __success_sayfasi(self):
        page = QWidget()
        page.setStyleSheet(f"background:{BG};")
        v = QVBoxLayout(page)
        v.setContentsMargins(28, 40, 28, 28)
        v.setSpacing(0)
        v.addStretch()

        ico = QLabel("✓")
        ico.setFixedSize(120, 120)
        ico.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ico.setFont(QFont("Segoe UI", 56, QFont.Weight.Bold))
        ico.setStyleSheet(
            f"background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
            f" border-radius:60px;"
        )
        sh = QGraphicsDropShadowEffect(ico)
        sh.setOffset(0, 6); sh.setBlurRadius(28)
        sh.setColor(QColor(212, 175, 55, 160))
        ico.setGraphicsEffect(sh)
        v.addWidget(ico, 0, Qt.AlignmentFlag.AlignCenter)
        v.addSpacing(20)

        b = QLabel("Bakiye Yüklendi")
        b.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        b.setStyleSheet(f"color:{TEXT}; background:transparent;")
        b.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v.addWidget(b)
        v.addSpacing(28)

        oz = QFrame()
        oz.setObjectName("BSucz")
        oz.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        oz.setStyleSheet(
            f"QFrame#BSucz {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:14px; }}"
            f"QFrame#BSucz QLabel {{ background:transparent; border:none; }}"
        )
        ozl = QVBoxLayout(oz)
        ozl.setContentsMargins(20, 16, 20, 16)
        ozl.setSpacing(8)

        r1 = QHBoxLayout()
        r1.addWidget(_lbl("Yüklenen Tutar", size=10, color=MUTED))
        r1.addStretch()
        self._suc_tutar = QLabel("—")
        self._suc_tutar.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        self._suc_tutar.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        r1.addWidget(self._suc_tutar)
        ozl.addLayout(r1)

        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background:{BORDER_S}; border:none;")
        ozl.addWidget(sep)

        r2 = QHBoxLayout()
        r2.addWidget(_lbl("Yeni Bakiye", bold=True, size=11))
        r2.addStretch()
        self._suc_yeni = QLabel("—")
        self._suc_yeni.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self._suc_yeni.setStyleSheet(f"color:{TEXT}; background:transparent;")
        r2.addWidget(self._suc_yeni)
        ozl.addLayout(r2)

        r3 = QHBoxLayout()
        r3.addWidget(_lbl("Kart", size=10, color=MUTED))
        r3.addStretch()
        self._suc_kart = _lbl("—", size=10, color=TEXT2)
        r3.addWidget(self._suc_kart)
        ozl.addLayout(r3)

        v.addWidget(oz)
        v.addStretch()

        btn = QPushButton("Tamam  ✓")
        btn.setFixedHeight(56)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        btn.setStyleSheet(
            f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
            f" border:none; border-radius:14px; padding:0 22px; }}"
            f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
        )
        btn.clicked.connect(self.accept)
        v.addWidget(btn)
        return page

    def __success_doldur(self):
        self._suc_tutar.setText(f"+ {self._yuklenen:,.2f} TL")
        self._suc_yeni.setText(f"{self._mevcut + self._yuklenen:,.2f} TL")
        kart = next(
            (k for k in self._kart_listesi if k["id"] == self._secili_kart_id),
            None,
        )
        if kart:
            self._suc_kart.setText(f"{kart['marka']} •••• {kart['son4']}")

    def yuklenen_tutar(self) -> float:
        return self._yuklenen if self._basarili else 0.0
