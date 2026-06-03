# ============================================================
#   ui/customer_panel.py — Müşteri Paneli (Premium Black/Gold)
#   Mobil + Masaüstü görünümünü tek panel içinde toggle eder.
# ============================================================

from PyQt6.QtCore    import Qt, QDateTime, QRectF
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton,
    QFrame, QStackedWidget, QComboBox,
    QScrollArea, QDateTimeEdit, QGridLayout,
    QGraphicsDropShadowEffect, QLineEdit, QDialog,
)
from PyQt6.QtGui import QFont, QColor, QPixmap, QPainter, QLinearGradient, QPainterPath
from ui.components import ToastNotification, EmptyStateWidget, gorsel_bul

# ── Premium Black/Gold Paleti (mavi/kırmızı yok) ────────────
BG       = "#0B0B0B"
SIDEBAR  = "#080808"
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
ACCENT   = "#2A2A2A"

SINIF_RENK = {
    "eco":      "#8FA88F",
    "standart": "#A0A0A0",
    "premium":  "#D4AF37",
    "vip":      "#E6C766",
}

SINIF_GRAD = {
    "eco":      "qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #1A1F1A,stop:1 #2F4030)",
    "standart": "qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #1A1A1A,stop:1 #2A2A2A)",
    "premium":  "qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #1A1610,stop:1 #4A3818)",
    "vip":      "qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #221E10,stop:1 #6A4F1C)",
}

SAYFA_LISTESI = [
    ("Ana Sayfa", "araclar"),
    ("Harita",    "harita"),
    ("Favoriler", "favoriler"),
    ("Kiralamam", "kiralamam"),
    ("Profil",    "profil"),
]

NAV_IKONLAR = {
    "araclar":   "⌂",
    "harita":    "◉",
    "favoriler": "♥",
    "kiralamam": "📋",
    "profil":    "◎",
}


# ── Yardımcılar ─────────────────────────────────────────────
class _ClickableRow(QFrame):
    """Tıklanabilir QFrame — menü/liste satırları için."""

    def __init__(self, on_click=None, parent=None):
        super().__init__(parent)
        self._on_click = on_click

    def mousePressEvent(self, event):
        if self._on_click and event.button() == Qt.MouseButton.LeftButton:
            self._on_click()
        super().mousePressEvent(event)


def _lbl(text, bold=False, size=13, color=TEXT):
    l = QLabel(text)
    f = QFont("Segoe UI", size)
    if bold:
        f.setWeight(QFont.Weight.Bold)
    l.setFont(f)
    l.setStyleSheet(f"color:{color}; background:transparent;")
    return l


def _sep():
    f = QFrame()
    f.setFrameShape(QFrame.Shape.HLine)
    f.setFixedHeight(1)
    f.setStyleSheet(
        f"background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
        f"stop:0 transparent, stop:0.2 {BORDER}, stop:0.8 {BORDER}, stop:1 transparent);"
        f"border:none;"
    )
    return f


def _btn_primary(text, w=None, h=36):
    b = QPushButton(text)
    b.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
    b.setFixedHeight(h)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.setStyleSheet(f"""
        QPushButton {{
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 {PRIMARY}, stop:1 {PRIM2});
            color: #0B0B0B; border: none; border-radius: 10px; padding: 0 18px;
        }}
        QPushButton:hover {{
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 {GOLD_SOFT}, stop:1 {PRIMARY});
        }}
        QPushButton:pressed {{ background: {PRIM2}; }}
    """)
    if w:
        b.setFixedWidth(w)
    return b


def _btn_ghost(text, w=None, h=36):
    b = QPushButton(text)
    b.setFont(QFont("Segoe UI", 10))
    b.setFixedHeight(h)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.setStyleSheet(f"""
        QPushButton {{
            background: {CARD}; color: {TEXT2};
            border: 1px solid {BORDER}; border-radius: 10px; padding: 0 16px;
        }}
        QPushButton:hover {{ background: {GLASS}; color: {PRIMARY}; border-color: {PRIMARY}; }}
    """)
    if w:
        b.setFixedWidth(w)
    return b


def _scroll_style():
    return f"""
        QScrollArea {{ background: {BG}; border: none; }}
        QScrollBar:vertical {{
            background: {BG}; width: 6px; border-radius: 3px;
        }}
        QScrollBar::handle:vertical {{
            background: {BORDER}; border-radius: 3px;
        }}
        QScrollBar::handle:vertical:hover {{ background: {PRIMARY}; }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
    """


# ============================================================
#   BANNER WİDGET — Görsel + gradient overlay + yuvarlatılmış köşe
# ============================================================
class BannerWidget(QWidget):
    RADIUS = 24

    def __init__(self, pixmap, sinif, renk, durum_ok, parent=None):
        super().__init__(parent)
        self._pixmap  = pixmap
        self._zoom    = 1.0
        self.setFixedHeight(175)

        if pixmap and not pixmap.isNull():
            # Sınıf badge — sol alt
            sinif_badge = QLabel(f"  {sinif.upper()}  ", self)
            sinif_badge.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            _txt = "#0B0B0B"
            sinif_badge.setStyleSheet(
                f"background:{renk}; color:{_txt}; border-radius:6px; padding:2px 6px;"
            )
            sinif_badge.adjustSize()
            sinif_badge.move(12, 175 - sinif_badge.height() - 12)
            sinif_badge.raise_()

            # Durum badge — sağ üst
            durum_text  = "  MÜSAİT  " if durum_ok else "  KİRADA  "
            durum_color = SUCCESS if durum_ok else DANGER
            durum_badge = QLabel(durum_text, self)
            durum_badge.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            durum_badge.setStyleSheet(
                f"background:{durum_color}; color:#fff; border-radius:5px; padding:2px 6px;"
            )
            durum_badge.adjustSize()
            durum_badge.move(self.width() - durum_badge.width() - 12, 12)
            durum_badge.raise_()
            self._durum_badge = durum_badge

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "_durum_badge"):
            self._durum_badge.move(self.width() - self._durum_badge.width() - 12, 12)

    def set_zoom(self, z):
        self._zoom = z
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        w, h = self.width(), self.height()
        r = self.RADIUS

        clip = QPainterPath()
        clip.moveTo(r, 0)
        clip.lineTo(w - r, 0)
        clip.arcTo(QRectF(w - 2 * r, 0, 2 * r, 2 * r), 90, -90)
        clip.lineTo(w, h)
        clip.lineTo(0, h)
        clip.lineTo(0, r)
        clip.arcTo(QRectF(0, 0, 2 * r, 2 * r), 180, -90)
        clip.closeSubpath()
        painter.setClipPath(clip)

        if self._pixmap and not self._pixmap.isNull():
            tw = int(w * self._zoom)
            th = int(h * self._zoom)
            scaled = self._pixmap.scaled(
                tw, th,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            xo = max(0, (scaled.width()  - w) // 2)
            yo = max(0, (scaled.height() - h) // 2)
            painter.drawPixmap(0, 0, scaled.copy(xo, yo, w, h))

            grad = QLinearGradient(0, 0, 0, h)
            grad.setColorAt(0.0,  QColor(0, 0, 0, 0))
            grad.setColorAt(0.45, QColor(7, 11, 22, 60))
            grad.setColorAt(1.0,  QColor(7, 11, 22, 220))
            painter.fillRect(0, 0, w, h, grad)


# ============================================================
#   ARAÇ KARTI WİDGET'İ
# ============================================================
class AracKartiWidget(QFrame):
    def __init__(self, arac, on_detay=None, on_kirala=None,
                 on_fav=None, on_cikar=None, parent=None):
        super().__init__(parent)
        self.arac = arac
        self.setFixedSize(290, 385)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        sinif    = arac.sinif.lower()
        renk     = SINIF_RENK.get(sinif, PRIMARY)
        grad_bg  = SINIF_GRAD.get(sinif, f"qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 {GLASS},stop:1 {CARD2})")
        durum_ok = arac.musait_mi

        self.setObjectName("AracKarti")
        self.setStyleSheet(f"""
            QFrame#AracKarti {{
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 {CARD2}, stop:1 {CARD});
                border: 1px solid {BORDER_S};
                border-radius: {BannerWidget.RADIUS}px;
            }}
        """)

        self._shadow = QGraphicsDropShadowEffect(self)
        self._shadow.setOffset(0, 6)
        self._shadow.setBlurRadius(22)
        self._shadow.setColor(QColor(0, 0, 0, 130))
        self.setGraphicsEffect(self._shadow)

        kok = QVBoxLayout(self)
        kok.setContentsMargins(0, 0, 0, 0)
        kok.setSpacing(0)

        # ── Banner ──────────────────────────────────────────
        _p     = gorsel_bul(arac)
        pixmap = QPixmap(_p) if _p else None

        if pixmap and not pixmap.isNull():
            self._banner = BannerWidget(pixmap, sinif, renk, durum_ok)
            kok.addWidget(self._banner)
        else:
            self._banner = None
            banner = QFrame()
            banner.setFixedHeight(175)
            banner.setStyleSheet(
                f"background:{grad_bg}; border:none;"
                f"border-top-left-radius:{BannerWidget.RADIUS}px;"
                f"border-top-right-radius:{BannerWidget.RADIUS}px;"
            )
            b_lay = QVBoxLayout(banner)
            b_lay.setContentsMargins(18, 16, 18, 14)
            b_lay.setSpacing(4)

            nm = QLabel(f"{arac.marka} {arac.model}")
            nm.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
            nm.setStyleSheet(f"color:{TEXT}; background:transparent;")
            b_lay.addWidget(nm)
            b_lay.addStretch()

            roz = QHBoxLayout()
            roz.setSpacing(6)
            sl = QLabel(f"  {arac.sinif.upper()}  ")
            sl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            _txt = "#0B0B0B"
            sl.setStyleSheet(f"background:{renk}; color:{_txt}; border-radius:6px; padding:2px 6px;")
            sl.setFixedHeight(20)
            roz.addWidget(sl)
            dl = QLabel("  MÜSAİT  " if durum_ok else "  KİRADA  ")
            dl.setStyleSheet(
                f"background:{SUCCESS if durum_ok else DANGER}; color:#fff;"
                f" border-radius:5px; padding:2px 6px; font-size:9px;"
            )
            dl.setFixedHeight(20)
            roz.addWidget(dl)
            roz.addStretch()
            b_lay.addLayout(roz)
            kok.addWidget(banner)

        # ── İçerik ──────────────────────────────────────────
        icerik = QWidget()
        icerik.setStyleSheet("background:transparent;")
        ic = QVBoxLayout(icerik)
        ic.setContentsMargins(16, 12, 16, 14)
        ic.setSpacing(6)

        # Satır 1: araç adı (sol) + puan (sağ)
        r1 = QHBoxLayout()
        nm_lbl = QLabel(f"{arac.marka} {arac.model}")
        nm_lbl.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        nm_lbl.setStyleSheet(f"color:{TEXT}; background:transparent;")
        stars = "★" * round(arac.puan) + "☆" * (5 - round(arac.puan))
        puan_lbl = QLabel(f"{stars} {arac.puan:.1f}")
        puan_lbl.setFont(QFont("Segoe UI", 10))
        puan_lbl.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        r1.addWidget(nm_lbl)
        r1.addStretch()
        r1.addWidget(puan_lbl)
        ic.addLayout(r1)

        # Satır 2: chip'ler + km
        r2 = QHBoxLayout()
        r2.setSpacing(5)

        def chip(text, icon=""):
            lbl = QLabel(f"{icon} {text}" if icon else text)
            lbl.setFont(QFont("Segoe UI", 9))
            lbl.setStyleSheet(
                f"background:{GLASS}; color:{TEXT2};"
                f" border:1px solid {BORDER_S};"
                f" border-radius:6px; padding:2px 7px;"
            )
            return lbl

        r2.addWidget(chip(arac.vites, "⚙"))
        r2.addWidget(chip(arac.yakit, "⛽"))
        r2.addStretch()
        km_lbl = QLabel(f"{arac.kilometre:,} km")
        km_lbl.setFont(QFont("Segoe UI", 9))
        km_lbl.setStyleSheet(f"color:{MUTED}; background:transparent;")
        r2.addWidget(km_lbl)
        ic.addLayout(r2)

        # Çizgi
        ic.addWidget(_sep())

        # Satır 3: fiyat (sağ hizalı, büyük)
        fiyat_row = QHBoxLayout()
        fiyat_row.addStretch()
        fiyat_l = QLabel(f"{arac.gunluk_fiyat:,.0f} TL")
        fiyat_l.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        fiyat_l.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        gun_l = QLabel("/gün")
        gun_l.setFont(QFont("Segoe UI", 10))
        gun_l.setStyleSheet(f"color:{MUTED}; background:transparent;")
        gun_l.setAlignment(Qt.AlignmentFlag.AlignBottom)
        fiyat_row.addWidget(fiyat_l)
        fiyat_row.addWidget(gun_l)
        ic.addLayout(fiyat_row)

        # Satır 4: butonlar
        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)

        btn_detay = QPushButton("Detay")
        btn_detay.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        btn_detay.setFixedHeight(34)
        btn_detay.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_detay.setStyleSheet(f"""
            QPushButton {{
                background: transparent; color: {PRIMARY};
                border: 1.5px solid {PRIMARY}; border-radius: 9px; padding: 0 12px;
            }}
            QPushButton:hover {{ background: {ACCENT}; color: {GOLD_SOFT}; }}
        """)
        if on_detay:
            btn_detay.clicked.connect(lambda: on_detay(arac))
        btn_row.addWidget(btn_detay)

        if durum_ok and on_kirala:
            btn_kirala = QPushButton("Kirala")
            btn_kirala.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            btn_kirala.setFixedHeight(34)
            btn_kirala.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_kirala.setStyleSheet(f"""
                QPushButton {{
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                        stop:0 {PRIMARY}, stop:1 {PRIM2});
                    color: #0B0B0B; border: none; border-radius: 9px; padding: 0 14px;
                }}
                QPushButton:hover {{
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                        stop:0 {GOLD_SOFT}, stop:1 {PRIMARY});
                }}
            """)
            btn_kirala.clicked.connect(lambda: on_kirala(arac))
            btn_row.addWidget(btn_kirala)

        # Favoriden çıkar butonu (favoriler sayfasında)
        if on_cikar:
            btn_cikar = QPushButton("✕")
            btn_cikar.setFont(QFont("Segoe UI", 11))
            btn_cikar.setFixedSize(34, 34)
            btn_cikar.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_cikar.setStyleSheet(f"""
                QPushButton {{
                    background: #1A1410; color: {DANGER};
                    border: 1.5px solid #3A281C; border-radius: 9px;
                }}
                QPushButton:hover {{
                    background: {DANGER}; color: #1a0a0c;
                }}
            """)
            btn_cikar.setToolTip("Favoriden Çıkar")
            btn_cikar.clicked.connect(lambda: on_cikar(arac))
            btn_row.addWidget(btn_cikar)
        elif on_fav:
            btn_fav = QPushButton("♥")
            btn_fav.setFont(QFont("Segoe UI", 12))
            btn_fav.setFixedSize(34, 34)
            btn_fav.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_fav.setStyleSheet(f"""
                QPushButton {{
                    background: #1A1410; color: {DANGER};
                    border: 1.5px solid #3A281C; border-radius: 9px;
                }}
                QPushButton:hover {{
                    background: #28180E; border-color: {DANGER};
                }}
            """)
            btn_fav.clicked.connect(lambda: on_fav(arac))
            btn_row.addWidget(btn_fav)

        ic.addLayout(btn_row)
        kok.addWidget(icerik)

    def enterEvent(self, event):
        self._shadow.setOffset(0, 10)
        self._shadow.setBlurRadius(34)
        self._shadow.setColor(QColor(255, 200, 87, 95))
        if self._banner:
            self._banner.set_zoom(1.06)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._shadow.setOffset(0, 6)
        self._shadow.setBlurRadius(22)
        self._shadow.setColor(QColor(0, 0, 0, 130))
        if self._banner:
            self._banner.set_zoom(1.0)
        super().leaveEvent(event)


# ============================================================
#   KULLANICI PANELİ
# ============================================================
class CustomerPanel(QWidget):
    """
    Müşteri paneli — tek widget içinde mobil/masaüstü iki görünüm.
    mobile_mode=True başlatılırsa pencere telefon hissi (400x800) verir.
    Üstteki toggle bar ile kullanıcı görünümü değiştirebilir.
    """

    def __init__(self, backend, hesap, mobile_mode=False, parent=None):
        super().__init__(parent)
        self.backend = backend
        self.hesap   = hesap
        self._mobile = bool(mobile_mode)
        # Cüzdan bakiyesi (in-memory, demo)
        self._cuzdan_bakiye = 245.75

        self.kullanici = next(
            (k for k in backend.kullanicilari_getir()
             if k.kullanici_id == hesap.kullanici_id),
            None
        )

        self.setWindowTitle(f"tik premium — {hesap.ad}")
        self.setStyleSheet(f"""
            QWidget {{ background:{BG}; color:{TEXT}; font-family: 'Segoe UI', Arial; }}
        """)

        # ── Kök layout: üstte toggle bar + altta mod konteynerı
        kok = QVBoxLayout(self)
        kok.setContentsMargins(0, 0, 0, 0)
        kok.setSpacing(0)

        kok.addWidget(self.__toggle_bar_olustur())

        # ── İçerik: yan yana sidebar + stack (masaüstü)
        #          / dikey: stack üstte + bottom-nav altta (mobil)
        self._content_holder = QWidget()
        self._content_holder.setStyleSheet(f"background:{BG};")
        kok.addWidget(self._content_holder, 1)

        self._desktop_sidebar = self.__sidebar_olustur()
        self._mobile_bottom_nav = self.__mobile_bottom_nav_olustur()

        self._stack = QStackedWidget()
        for _, anahtar in SAYFA_LISTESI:
            self._stack.addWidget(self.__sayfa_olustur(anahtar))

        self._kiralama_araci = None
        self._kiralama_sayfasi_widget = self.__kiralama_sayfasi_olustur()
        self._stack.addWidget(self._kiralama_sayfasi_widget)

        # Aktif Sürüş ekranı — yeni
        self._aktif_surus_widget = self.__aktif_surus_sayfasi_olustur()
        self._stack.addWidget(self._aktif_surus_widget)

        # ── Sabit hierarchy: holder = vertical (üst row + bottom nav)
        self._holder_lay = QVBoxLayout(self._content_holder)
        self._holder_lay.setContentsMargins(0, 0, 0, 0)
        self._holder_lay.setSpacing(0)

        # Üst row: sidebar (sol) + stack
        self._top_row = QWidget()
        self._top_row.setStyleSheet(f"background:{BG};")
        tr_lay = QHBoxLayout(self._top_row)
        tr_lay.setContentsMargins(0, 0, 0, 0)
        tr_lay.setSpacing(0)
        tr_lay.addWidget(self._desktop_sidebar)
        tr_lay.addWidget(self._stack, 1)
        self._holder_lay.addWidget(self._top_row, 1)
        self._holder_lay.addWidget(self._mobile_bottom_nav)

        # İlk mod uygulamasını sadece visibility üzerinden yap
        self.__apply_mode()
        self.__sayfa_gec("araclar")

        # Pencere boyutu
        if self._mobile:
            self.setFixedSize(420, 820)
        else:
            self.resize(1200, 760)

    # ── Toggle Bar (tek üst bar — logo + bildirim + mod toggle) ──
    def __toggle_bar_olustur(self):
        bar = QFrame()
        bar.setFixedHeight(50)
        bar.setStyleSheet(
            f"QFrame {{ background:{SIDEBAR}; border-bottom:1px solid {BORDER_S}; }}"
            f"QFrame QLabel {{ background:transparent; border:none; }}"
        )
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(14, 6, 14, 6)
        bl.setSpacing(8)

        # Sol: .tik premium mini logo
        d = QLabel(".tik")
        d.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        d.setStyleSheet(f"color:{PRIMARY};")
        bl.addWidget(d, 0, Qt.AlignmentFlag.AlignVCenter)
        prem = QLabel("premium")
        prem.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        prem.setStyleSheet(
            f"color:{PRIMARY};"
            f" border:1px solid {PRIMARY}; border-radius:8px;"
            f" padding:2px 7px; letter-spacing:1px;"
        )
        prem.setMinimumHeight(20)
        bl.addWidget(prem, 0, Qt.AlignmentFlag.AlignVCenter)
        bl.addStretch()

        # Bildirim ikonu (yeni — toggle bar artık üst bar görevini de yapıyor)
        bell = QPushButton("🔔")
        bell.setFixedSize(36, 36)
        bell.setCursor(Qt.CursorShape.PointingHandCursor)
        bell.setFont(QFont("Segoe UI", 13))
        bell.setStyleSheet(
            f"QPushButton {{ background:{CARD}; color:{TEXT};"
            f" border:1px solid {BORDER}; border-radius:18px; }}"
            f"QPushButton:hover {{ border-color:{PRIMARY}; color:{PRIMARY}; }}"
        )
        bell.clicked.connect(lambda: self._toast(
            "Yeni bildirim yok", kind="info", title="Bildirimler"
        ))
        bl.addWidget(bell, 0, Qt.AlignmentFlag.AlignVCenter)

        # Sağ: Mobil / Masaüstü toggle
        wrap = QFrame()
        wrap.setStyleSheet(
            f"QFrame {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:16px; }}"
        )
        wl = QHBoxLayout(wrap)
        wl.setContentsMargins(3, 2, 3, 2)
        wl.setSpacing(2)
        self._tg_mobile = QPushButton("📱")
        self._tg_mobile.setToolTip("Mobil görünüm")
        self._tg_desktop = QPushButton("🖥")
        self._tg_desktop.setToolTip("Masaüstü görünüm")
        for b in (self._tg_mobile, self._tg_desktop):
            b.setFixedSize(34, 28)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFont(QFont("Segoe UI", 11))
            b.setCheckable(True)
        self._tg_mobile.clicked.connect(lambda: self.__set_mode(True))
        self._tg_desktop.clicked.connect(lambda: self.__set_mode(False))
        wl.addWidget(self._tg_mobile)
        wl.addWidget(self._tg_desktop)
        bl.addWidget(wrap, 0, Qt.AlignmentFlag.AlignVCenter)
        return bar

    def __toggle_btn_style(self, aktif):
        if aktif:
            return (
                f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
                f" border:none; border-radius:14px; padding:0 14px; }}"
            )
        return (
            f"QPushButton {{ background:transparent; color:{MUTED};"
            f" border:none; border-radius:14px; padding:0 14px; }}"
            f"QPushButton:hover {{ color:{PRIMARY}; }}"
        )

    def __set_mode(self, mobile: bool):
        if self._mobile == mobile:
            self.__apply_mode()
            return
        self._mobile = mobile
        self.__apply_mode()
        # pencere boyutu uyarla
        if mobile:
            self.setMinimumSize(0, 0)
            self.setMaximumSize(16777215, 16777215)
            self.setFixedSize(420, 820)
        else:
            self.setMinimumSize(0, 0)
            self.setMaximumSize(16777215, 16777215)
            self.resize(1200, 760)

    def __apply_mode(self):
        """Sadece visibility üzerinden mod değiştir (reparent YOK)."""
        # toggle button stilleri
        self._tg_mobile.setChecked(self._mobile)
        self._tg_desktop.setChecked(not self._mobile)
        self._tg_mobile.setStyleSheet(self.__toggle_btn_style(self._mobile))
        self._tg_desktop.setStyleSheet(self.__toggle_btn_style(not self._mobile))

        # Mobile: sidebar gizli, bottom_nav görünür
        # Desktop: sidebar görünür, bottom_nav gizli
        self._desktop_sidebar.setVisible(not self._mobile)
        self._mobile_bottom_nav.setVisible(self._mobile)

        # Mobil modda kart grid'ini yenile (1 kolon vs 3 kolon)
        if hasattr(self, "_kart_grid"):
            self.__kart_grid_yenile()
        if hasattr(self, "_fav_grid"):
            self.__favori_grid_yenile()

    # ── Mobil Bottom Nav ────────────────────────────────────
    def __mobile_bottom_nav_olustur(self):
        # Mockup tarzı bottom nav: aktif sekme üstünde ince gold şerit + gold ikon
        nav = QFrame()
        nav.setFixedHeight(72)
        nav.setStyleSheet(
            f"QFrame {{ background:{SIDEBAR}; border-top:1px solid {BORDER_S}; }}"
        )
        nl = QHBoxLayout(nav)
        nl.setContentsMargins(6, 6, 6, 8)
        nl.setSpacing(0)

        self._mob_nav_butonlar = []
        # Mobil bottom nav etiketleri için kompakt isimler
        mob_etiket = {
            "araclar": "Ana Sayfa",
            "harita": "Harita",
            "favoriler": "Favoriler",
            "kiralamam": "Kiralamalar",
            "profil": "Profil",
        }
        for _, anahtar in SAYFA_LISTESI:
            ikon = NAV_IKONLAR.get(anahtar, "·")
            etiket = mob_etiket.get(anahtar, anahtar.title())
            btn = QPushButton(f"{ikon}\n{etiket}")
            btn.setFont(QFont("Segoe UI", 8))
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setCheckable(True)
            btn.setMinimumWidth(56)
            btn.setStyleSheet(self.__mob_nav_style(False))
            btn.clicked.connect(lambda checked, k=anahtar: self.__sayfa_gec(k))
            self._mob_nav_butonlar.append((anahtar, btn))
            nl.addWidget(btn, 1)
        return nav

    def __mob_nav_style(self, aktif):
        if aktif:
            return (
                f"QPushButton {{ background:transparent; color:{PRIMARY};"
                f" border:none; border-top:2px solid {PRIMARY};"
                f" border-radius:0px; font-weight:700;"
                f" padding-top:6px; padding-bottom:4px; }}"
                f"QPushButton:hover {{ background:rgba(212,175,55,0.06); }}"
            )
        return (
            f"QPushButton {{ background:transparent; color:{MUTED};"
            f" border:none; border-top:2px solid transparent;"
            f" border-radius:0px;"
            f" padding-top:6px; padding-bottom:4px; }}"
            f"QPushButton:hover {{ color:{TEXT}; }}"
        )

    # ── Sidebar ─────────────────────────────────────────────
    def __sidebar_olustur(self):
        sidebar = QFrame()
        sidebar.setFixedWidth(230)
        sidebar.setStyleSheet(
            f"background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            f"stop:0 {SIDEBAR}, stop:1 #060a18);"
            f"border-right: 1px solid {BORDER_S};"
        )
        sb_lay = QVBoxLayout(sidebar)
        sb_lay.setContentsMargins(0, 0, 0, 0)
        sb_lay.setSpacing(0)

        # Üst boşluk (logo toggle bar'da, burada gerek yok)
        top_pad = QWidget()
        top_pad.setFixedHeight(12)
        top_pad.setStyleSheet("background:transparent;")
        sb_lay.addWidget(top_pad)

        # Kullanıcı alanı
        av_w = QFrame()
        av_w.setFixedHeight(78)
        av_w.setStyleSheet("background: transparent; border: none;")
        av_lay = QHBoxLayout(av_w)
        av_lay.setContentsMargins(18, 14, 18, 14)
        av_lay.setSpacing(12)

        initials = "".join(w[0].upper() for w in self.hesap.ad.split()[:2])
        av_circle = QLabel(initials)
        av_circle.setFixedSize(40, 40)
        av_circle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        av_circle.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        av_circle.setStyleSheet(
            f"background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2});"
            f"color:#0B0B0B; border-radius:20px;"
        )
        av_lay.addWidget(av_circle)

        info_w = QWidget()
        info_w.setStyleSheet("background:transparent;")
        info_v = QVBoxLayout(info_w)
        info_v.setContentsMargins(0, 0, 0, 0)
        info_v.setSpacing(1)
        ad_lbl = QLabel(self.hesap.ad)
        ad_lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        ad_lbl.setStyleSheet(f"color:{TEXT}; background:transparent;")
        rol_lbl = QLabel("Premium Üye")
        rol_lbl.setFont(QFont("Segoe UI", 9))
        rol_lbl.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        info_v.addWidget(ad_lbl)
        info_v.addWidget(rol_lbl)
        av_lay.addWidget(info_w)
        av_lay.addStretch()
        sb_lay.addWidget(av_w)

        pad = QWidget()
        pad.setFixedHeight(8)
        pad.setStyleSheet("background:transparent;")
        sb_lay.addWidget(pad)

        # Nav butonlar
        self._nav_butonlar = []
        for baslik, anahtar in SAYFA_LISTESI:
            ikon = NAV_IKONLAR.get(anahtar, "·")
            btn  = QPushButton(f"  {ikon}   {baslik}")
            btn.setFont(QFont("Segoe UI", 11))
            btn.setFixedHeight(48)
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet(self.__nav_style(False))
            btn.clicked.connect(lambda checked, k=anahtar: self.__sayfa_gec(k))
            self._nav_butonlar.append((anahtar, btn))
            sb_lay.addWidget(btn)

        sb_lay.addStretch()

        cikis_wrap = QWidget()
        cikis_wrap.setStyleSheet("background:transparent;")
        cw = QVBoxLayout(cikis_wrap)
        cw.setContentsMargins(14, 8, 14, 20)
        cikis_btn = QPushButton("→  Çıkış Yap")
        cikis_btn.setFont(QFont("Segoe UI", 10))
        cikis_btn.setFixedHeight(38)
        cikis_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cikis_btn.setStyleSheet(f"""
            QPushButton {{
                background: {CARD}; color: {MUTED};
                border: 1px solid {BORDER_S}; border-radius: 10px;
                text-align: left; padding-left: 14px;
            }}
            QPushButton:hover {{
                background: {DANGER}; color: #1a0a0c; border-color: {DANGER};
            }}
        """)
        cikis_btn.clicked.connect(self.__cikis)
        cw.addWidget(cikis_btn)
        sb_lay.addWidget(cikis_wrap)
        return sidebar

    def __nav_style(self, aktif):
        if aktif:
            return (
                f"QPushButton {{"
                f"  background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
                f"    stop:0 rgba(255,200,87,0.18), stop:1 transparent);"
                f"  color: {PRIMARY}; border: none;"
                f"  border-left: 3px solid {PRIMARY};"
                f"  text-align: left; padding-left: 18px; border-radius: 0px;"
                f"  font-weight: 700;"
                f"}}"
                f"QPushButton:hover {{"
                f"  background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
                f"    stop:0 rgba(255,200,87,0.26), stop:1 transparent);"
                f"}}"
            )
        return (
            f"QPushButton {{"
            f"  background: transparent; color: {MUTED}; border: none;"
            f"  border-left: 3px solid transparent;"
            f"  text-align: left; padding-left: 18px; border-radius: 0px;"
            f"}}"
            f"QPushButton:hover {{"
            f"  background: rgba(255,200,87,0.06); color: {TEXT};"
            f"  border-left: 3px solid rgba(255,200,87,0.4);"
            f"}}"
        )

    def __sayfa_gec(self, anahtar):
        # Stack: [SAYFA_LISTESI...], kiralama, aktif_surus
        _extra = {"kiralama": 0, "aktif_surus": 1}
        if anahtar in _extra:
            self._stack.setCurrentIndex(len(SAYFA_LISTESI) + _extra[anahtar])
            for _, btn in self._nav_butonlar:
                btn.setChecked(False)
                btn.setStyleSheet(self.__nav_style(False))
            for _, btn in getattr(self, "_mob_nav_butonlar", []):
                btn.setChecked(False)
                btn.setStyleSheet(self.__mob_nav_style(False))
            return
        sirasi = [k for _, k in SAYFA_LISTESI]
        idx = sirasi.index(anahtar)
        self._stack.setCurrentIndex(idx)
        for i, (k, btn) in enumerate(self._nav_butonlar):
            btn.setChecked(i == idx)
            btn.setStyleSheet(self.__nav_style(i == idx))
        for i, (k, btn) in enumerate(getattr(self, "_mob_nav_butonlar", [])):
            btn.setChecked(i == idx)
            btn.setStyleSheet(self.__mob_nav_style(i == idx))
        self.__sayfalari_yenile(anahtar)

    def __sayfa_olustur(self, anahtar):
        if anahtar == "araclar":
            return self.__araclar_sayfasi()
        if anahtar == "harita":
            return self.__harita_sayfasi()
        if anahtar == "favoriler":
            return self.__favoriler_sayfasi()
        if anahtar == "kiralamam":
            return self.__kiralamam_sayfasi()
        if anahtar == "profil":
            return self.__profil_sayfasi()
        return QWidget()

    def __sayfalari_yenile(self, anahtar):
        if anahtar == "araclar":
            self.__kart_grid_yenile()
        elif anahtar == "harita":
            if hasattr(self, "_harita_widget"):
                self._harita_widget.yenile()
        elif anahtar == "favoriler":
            self.__favori_grid_yenile()
        elif anahtar == "kiralamam":
            self.__kiralama_tablosu_doldur()

    def __sayfa_baslik(self, lay, baslik, alt=""):
        b = QLabel(baslik)
        b.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        b.setStyleSheet(f"color:{TEXT}; background:transparent;")
        lay.addWidget(b)
        if alt:
            a = QLabel(alt)
            a.setFont(QFont("Segoe UI", 11))
            a.setStyleSheet(f"color:{MUTED}; background:transparent;")
            lay.addWidget(a)

    # ────────────────────────────────────────────────────────
    # ARAÇLAR — HERO + FİLTRE + KART GRİDİ
    # ────────────────────────────────────────────────────────
    def __araclar_sayfasi(self):
        is_mobile = self._mobile

        self._arac_page = QWidget()
        self._arac_page.setStyleSheet(f"background:{BG};")

        # MOBİL: tüm sayfa scroll'lanır (TikTak benzeri)
        outer = QVBoxLayout(self._arac_page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        page_scroll = QScrollArea()
        page_scroll.setWidgetResizable(True)
        page_scroll.setFrameShape(QFrame.Shape.NoFrame)
        page_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        page_scroll.setStyleSheet(_scroll_style())

        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")
        lay = QVBoxLayout(wrap)
        if is_mobile:
            lay.setContentsMargins(18, 16, 18, 18)
            lay.setSpacing(14)
        else:
            lay.setContentsMargins(30, 24, 30, 16)
            lay.setSpacing(16)

        # ── Selamlama + güçlü başlık (üst bar zaten toggle_bar) ──
        sel = QLabel(f"Merhaba, {self.hesap.ad.split()[0]} 👋")
        sel.setFont(QFont("Segoe UI", 11 if is_mobile else 12))
        sel.setStyleSheet(f"color:{TEXT2}; background:transparent;")
        lay.addWidget(sel)

        baslik = QLabel("Yola çıkmaya hazır mısın?")
        baslik.setFont(QFont("Segoe UI", 20 if is_mobile else 26, QFont.Weight.Bold))
        baslik.setStyleSheet(f"color:{TEXT}; background:transparent;")
        baslik.setWordWrap(True)
        lay.addWidget(baslik)

        # ── Arama kutusu (mobile'da daha yuvarlak) ──────────
        search_w = QFrame()
        sr = 24 if is_mobile else 14
        search_w.setStyleSheet(
            f"QFrame {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:{sr}px; }}"
        )
        search_w.setFixedHeight(48 if is_mobile else 50)
        sl = QHBoxLayout(search_w)
        sl.setContentsMargins(16, 0, 8, 0)
        sl.setSpacing(8)
        s_ico = QLabel("🔍")
        s_ico.setFont(QFont("Segoe UI", 13))
        s_ico.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        sl.addWidget(s_ico)
        self._arama = QLineEdit()
        self._arama.setPlaceholderText("Nereye gitmek istersin?")
        self._arama.setFont(QFont("Segoe UI", 11 if is_mobile else 12))
        self._arama.setStyleSheet(
            f"QLineEdit {{ background:transparent; color:{TEXT};"
            f" border:none; padding:0; }}"
        )
        self._arama.textChanged.connect(self.__kart_grid_yenile)
        sl.addWidget(self._arama, 1)
        s_filtre = QPushButton("⚙")
        s_filtre.setFixedSize(34, 34)
        s_filtre.setCursor(Qt.CursorShape.PointingHandCursor)
        s_filtre.setStyleSheet(
            f"QPushButton {{ background:{GLASS}; color:{PRIMARY};"
            f" border:1px solid {BORDER_S}; border-radius:9px; }}"
            f"QPushButton:hover {{ border-color:{PRIMARY}; }}"
        )
        sl.addWidget(s_filtre)
        lay.addWidget(search_w)

        # ── Kampanya kartı ──────────────────────────────────
        kamp = self.__kampanya_karti(is_mobile)
        lay.addWidget(kamp)

        # ── "Popüler Araçlar" başlığı ───────────────────────
        pop_row = QHBoxLayout()
        pop_lbl = QLabel("Popüler Araçlar")
        pop_lbl.setFont(QFont("Segoe UI", 14 if is_mobile else 15, QFont.Weight.Bold))
        pop_lbl.setStyleSheet(f"color:{TEXT}; background:transparent;")
        pop_row.addWidget(pop_lbl)
        pop_row.addStretch()
        tum_btn = QPushButton("Tümünü Gör")
        tum_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        tum_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        tum_btn.setStyleSheet(
            f"QPushButton {{ color:{PRIMARY}; background:transparent;"
            f" border:none; padding:2px 4px; }}"
            f"QPushButton:hover {{ color:{GOLD_SOFT}; }}"
        )
        tum_btn.clicked.connect(self.__tum_araclar_ac)
        pop_row.addWidget(tum_btn)
        lay.addLayout(pop_row)

        # ── Filtre Bar (mobile'da gizli, desktop'ta görünür) ──
        if not is_mobile:
            filtre = QFrame()
            filtre.setStyleSheet(
                f"background:{CARD}; border: 1px solid {BORDER_S}; border-radius: 14px;"
            )
            f_lay = QHBoxLayout(filtre)
            f_lay.setContentsMargins(18, 11, 18, 11)
            f_lay.setSpacing(10)

            _cs = (
                f"QComboBox {{ background:{GLASS}; color:{TEXT};"
                f" border: 1px solid {BORDER_S}; border-radius: 10px;"
                f" padding: 6px 12px; min-width: 115px; }}"
                f"QComboBox:hover {{ border-color: {PRIMARY}; }}"
                f"QComboBox:focus {{ border-color: {PRIMARY}; }}"
                f"QComboBox::drop-down {{ border: none; width: 16px; }}"
                f"QComboBox QAbstractItemView {{ background:{CARD2}; color:{TEXT};"
                f" selection-background-color:{ACCENT}; selection-color:{PRIMARY};"
                f" border: 1px solid {BORDER}; outline:0; }}"
            )

            def combo_f(items, ph):
                c = QComboBox()
                c.addItem(ph)
                c.addItems(items)
                c.setFont(QFont("Segoe UI", 10))
                c.setStyleSheet(_cs)
                return c

            self._f_sinif  = combo_f(["eco", "standart", "premium", "vip"], "Tüm Sınıflar")
            self._f_vites  = combo_f(["Manuel", "Otomatik"], "Tüm Vitesler")
            self._f_yakit  = combo_f(["Benzin", "Dizel", "Hibrit", "Elektrik"], "Tüm Yakıtlar")
            self._f_sadece = QComboBox()
            self._f_sadece.addItems(["Sadece Müsait", "Tüm Araçlar"])
            self._f_sadece.setFont(QFont("Segoe UI", 10))
            self._f_sadece.setStyleSheet(_cs)

            btn_filtrele = _btn_primary("Filtrele", h=36)
            btn_filtrele.clicked.connect(self.__kart_grid_yenile)
            btn_sifirla  = _btn_ghost("Sıfırla", h=36)
            btn_sifirla.clicked.connect(self.__filtre_sifirla)

            f_lay.addWidget(self._f_sinif)
            f_lay.addWidget(self._f_vites)
            f_lay.addWidget(self._f_yakit)
            f_lay.addWidget(self._f_sadece)
            f_lay.addWidget(btn_filtrele)
            f_lay.addWidget(btn_sifirla)
            f_lay.addStretch()
            lay.addWidget(filtre)
        else:
            # Mobile için dummy filtre state widget'ları (yenileme api'si bozulmasın)
            self._f_sinif  = QComboBox(); self._f_sinif.addItems(["Tüm Sınıflar"])
            self._f_vites  = QComboBox(); self._f_vites.addItems(["Tüm Vitesler"])
            self._f_yakit  = QComboBox(); self._f_yakit.addItems(["Tüm Yakıtlar"])
            self._f_sadece = QComboBox(); self._f_sadece.addItems(["Sadece Müsait", "Tüm Araçlar"])

        # ── Kart konteyner ──────────────────────────────────
        if is_mobile:
            # Yatay scroll strip — TikTak tarzı kartlar yan yana
            h_scroll = QScrollArea()
            h_scroll.setWidgetResizable(True)
            h_scroll.setFixedHeight(486)
            h_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            h_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            h_scroll.setFrameShape(QFrame.Shape.NoFrame)
            h_scroll.setStyleSheet(
                f"QScrollArea {{ background:{BG}; border:none; }}"
                f"QScrollBar:horizontal {{ background:{BG}; height:6px; border-radius:3px; }}"
                f"QScrollBar::handle:horizontal {{ background:{BORDER}; border-radius:3px; }}"
                f"QScrollBar::handle:horizontal:hover {{ background:{PRIMARY}; }}"
                f"QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width:0; }}"
            )
            self._kart_konteyner = QWidget()
            self._kart_konteyner.setStyleSheet(f"background:{BG};")
            self._kart_grid = QHBoxLayout(self._kart_konteyner)
            self._kart_grid.setContentsMargins(2, 4, 2, 8)
            self._kart_grid.setSpacing(12)
            h_scroll.setWidget(self._kart_konteyner)
            lay.addWidget(h_scroll)
            lay.addStretch()
        else:
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.Shape.NoFrame)
            scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            scroll.setStyleSheet(_scroll_style())
            self._kart_konteyner = QWidget()
            self._kart_konteyner.setStyleSheet(f"background:{BG};")
            self._kart_grid = QGridLayout(self._kart_konteyner)
            self._kart_grid.setContentsMargins(2, 8, 2, 8)
            self._kart_grid.setSpacing(20)
            scroll.setWidget(self._kart_konteyner)
            lay.addWidget(scroll)

        page_scroll.setWidget(wrap)
        outer.addWidget(page_scroll)
        return self._arac_page

    # ── Kampanya kartı (Hafta içi %50) ──────────────────────
    def __kampanya_karti(self, is_mobile):
        kamp = QFrame()
        kamp.setObjectName("KampKart")
        kamp.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        h = 132 if is_mobile else 116
        kamp.setFixedHeight(h)
        kamp.setStyleSheet(
            f"QFrame#KampKart {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 #141414, stop:1 #1F1810);"
            f" border:1px solid #3A2F1A; border-radius:18px; }}"
            f"QFrame#KampKart QLabel {{ background:transparent; border:none; }}"
        )
        ksh = QGraphicsDropShadowEffect(kamp)
        ksh.setOffset(0, 6); ksh.setBlurRadius(24); ksh.setColor(QColor(0, 0, 0, 140))
        kamp.setGraphicsEffect(ksh)

        kl = QHBoxLayout(kamp)
        kl.setContentsMargins(16, 12, 14, 12)
        kl.setSpacing(12)

        # Sol: metin sütunu (taşma korumalı)
        kcol = QVBoxLayout()
        kcol.setSpacing(4)
        kcol.setContentsMargins(0, 0, 0, 0)

        # Üst açıklama — tek satır, fazlası elide
        ku = QLabel("Hafta içi 10:00 - 15:00")
        ku.setFont(QFont("Segoe UI", 10))
        ku.setStyleSheet(f"color:{TEXT2};")
        kcol.addWidget(ku)

        # Orta: %50 badge + "daha uygun!"
        kbig = QHBoxLayout()
        kbig.setSpacing(8)
        kbig.setContentsMargins(0, 0, 0, 0)
        kpct = QLabel("%50")
        kpct.setFont(QFont("Segoe UI", 17, QFont.Weight.Bold))
        kpct.setStyleSheet(
            f"background:{PRIMARY}; color:#0B0B0B; border-radius:11px;"
            f" padding:2px 10px;"
        )
        kpct.setMinimumHeight(32)
        kpct.setMaximumHeight(32)
        kbig.addWidget(kpct, 0, Qt.AlignmentFlag.AlignVCenter)
        kdesc = QLabel("daha uygun!")
        kdesc.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        kdesc.setStyleSheet(f"color:{TEXT};")
        kbig.addWidget(kdesc, 0, Qt.AlignmentFlag.AlignVCenter)
        kbig.addStretch()
        kcol.addLayout(kbig)

        if is_mobile:
            # "Detaylı Bilgi" mini buton — taşma korumalı yükseklik
            det = QPushButton("Detaylı Bilgi  →")
            det.setFixedHeight(28)
            det.setCursor(Qt.CursorShape.PointingHandCursor)
            det.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            det.setStyleSheet(
                f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
                f" border:none; border-radius:14px; padding:0 14px; }}"
                f"QPushButton:hover {{ background:{GOLD_SOFT}; }}"
            )
            det_row = QHBoxLayout()
            det_row.setContentsMargins(0, 0, 0, 0)
            det_row.addWidget(det)
            det_row.addStretch()
            kcol.addLayout(det_row)

        kl.addLayout(kcol, 1)

        if not is_mobile:
            # Desktop: sağ tarafta mini istatistikler
            st_col = QHBoxLayout()
            st_col.setSpacing(20)

            def stat_mini(num, label):
                c = QVBoxLayout()
                c.setSpacing(1)
                n = QLabel(num)
                n.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
                n.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
                n.setAlignment(Qt.AlignmentFlag.AlignCenter)
                lab = QLabel(label)
                lab.setFont(QFont("Segoe UI", 9))
                lab.setStyleSheet(f"color:{MUTED}; background:transparent;")
                lab.setAlignment(Qt.AlignmentFlag.AlignCenter)
                c.addWidget(n); c.addWidget(lab)
                return c, n

            col1, self._stat_toplam  = stat_mini("—", "Toplam")
            col2, self._stat_musait  = stat_mini("—", "Müsait")
            col3, self._stat_premium = stat_mini("—", "Premium")
            st_col.addLayout(col1); st_col.addLayout(col2); st_col.addLayout(col3)
            kl.addLayout(st_col)
        else:
            # Mobile: sağ alanda kompakt gold gift icon — kart bütünleşik dursun
            ic_lbl = QLabel("🎁")
            ic_lbl.setFixedSize(64, 64)
            ic_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ic_lbl.setFont(QFont("Segoe UI", 28))
            ic_lbl.setStyleSheet(
                f"background:rgba(212,175,55,0.14); color:{PRIMARY};"
                f" border-radius:32px;"
            )
            kl.addWidget(ic_lbl, 0, Qt.AlignmentFlag.AlignVCenter)

            # Mobile: stat label dummy (kart_grid_yenile bozulmasın)
            self._stat_toplam  = QLabel("")
            self._stat_musait  = QLabel("")
            self._stat_premium = QLabel("")
        return kamp

    def __filtre_sifirla(self):
        self._f_sinif.setCurrentIndex(0)
        self._f_vites.setCurrentIndex(0)
        self._f_yakit.setCurrentIndex(0)
        self._f_sadece.setCurrentIndex(0)
        self.__kart_grid_yenile()

    # ── Tümünü Gör — mobil için tüm araçları dikey listede göster ──
    def __tum_araclar_ac(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Tüm Araçlar")
        if self._mobile:
            dlg.setFixedSize(420, 820)
        else:
            dlg.resize(720, 820)
        dlg.setStyleSheet(
            f"QDialog {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            f"stop:0 #050505, stop:1 {BG}); color:{TEXT}; }}"
        )

        kok = QVBoxLayout(dlg)
        kok.setContentsMargins(0, 0, 0, 0)
        kok.setSpacing(0)

        # Üst bar: geri + başlık
        bar = QFrame()
        bar.setFixedHeight(56)
        bar.setStyleSheet(
            f"QFrame {{ background:{BG}; border-bottom:1px solid {BORDER_S}; }}"
        )
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(12, 0, 14, 0)
        bl.setSpacing(10)
        geri = QPushButton("←")
        geri.setFixedSize(38, 38)
        geri.setCursor(Qt.CursorShape.PointingHandCursor)
        geri.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        geri.setStyleSheet(
            f"QPushButton {{ background:{CARD}; color:{PRIMARY};"
            f" border:1px solid {BORDER}; border-radius:19px; }}"
            f"QPushButton:hover {{ border-color:{PRIMARY}; color:{GOLD_SOFT}; }}"
        )
        geri.clicked.connect(dlg.accept)
        bl.addWidget(geri)
        bs = QLabel("Tüm Araçlar")
        bs.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        bs.setStyleSheet(f"color:{TEXT}; background:transparent;")
        bl.addWidget(bs)
        bl.addStretch()
        sayim = QLabel("")
        sayim.setFont(QFont("Segoe UI", 10))
        sayim.setStyleSheet(f"color:{MUTED}; background:transparent;")
        bl.addWidget(sayim)
        kok.addWidget(bar)

        # Scroll alanı
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(_scroll_style())
        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")

        araclar = self.backend.araclari_getir()
        sayim.setText(f"{len(araclar)} araç")

        if self._mobile:
            grid = QGridLayout(wrap)
            grid.setContentsMargins(14, 14, 14, 18)
            grid.setHorizontalSpacing(10)
            grid.setVerticalSpacing(12)
            cols = 2
            for i, arac in enumerate(araclar):
                grid.addWidget(
                    self.__mobil_mini_arac_karti(arac),
                    i // cols, i % cols,
                    Qt.AlignmentFlag.AlignHCenter,
                )
            if not araclar:
                grid.addWidget(EmptyStateWidget(
                    "🔍", "Araç Bulunamadı",
                    "Şu anda gösterilecek araç yok."
                ), 0, 0, 1, cols)
            # Kalan satırları üste itmek için boş satır
            grid.setRowStretch(grid.rowCount(), 1)
        else:
            grid = QGridLayout(wrap)
            grid.setContentsMargins(20, 16, 20, 18)
            grid.setHorizontalSpacing(16)
            grid.setVerticalSpacing(16)
            cols = 3
            for i, arac in enumerate(araclar):
                grid.addWidget(AracKartiWidget(
                    arac,
                    on_detay=self.__arac_detay_ac_dogrudan,
                    on_kirala=self.__kiralamayi_ac,
                    on_fav=self.__hizli_favori_toggle,
                ), i // cols, i % cols)
            if not araclar:
                grid.addWidget(EmptyStateWidget(
                    "🔍", "Araç Bulunamadı",
                    "Şu anda gösterilecek araç yok."
                ), 0, 0, 1, cols)
            grid.setRowStretch(grid.rowCount(), 1)

        scroll.setWidget(wrap)
        kok.addWidget(scroll, 1)

        dlg.exec()

    # ── Tümünü Gör grid'i için kompakt premium kart (2'li grid) ──
    def __mobil_mini_arac_karti(self, arac):
        """
        Daha küçük ve premium hisli mobil araç kartı (≈186×258).
        - Üst: araç görseli + alt gradient + sol üstte sınıf rozeti + sağ üstte favori
        - Alt: marka/model + dakika fiyatı + Müsait/Kirada
        - Tüm kart tıklanabilir (detay açar).
        """
        from pricing import SINIF_FIYAT

        sinif = (arac.sinif or "standart").lower()
        sinif_renk = SINIF_RENK.get(sinif, PRIMARY)
        durum_ok = arac.musait_mi
        saatlik = SINIF_FIYAT.get(sinif, 0)
        dk_fiyat = round(saatlik / 60, 2) if saatlik else 0

        W, H, IMG_H = 186, 258, 122

        kart = QFrame()
        kart.setFixedSize(W, H)
        kart.setObjectName("MiniArac")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        kart.setCursor(Qt.CursorShape.PointingHandCursor)
        kart.setStyleSheet(
            f"QFrame#MiniArac {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            f"stop:0 {CARD2}, stop:1 {CARD});"
            f" border:1px solid {BORDER_S}; border-radius:16px; }}"
            f"QFrame#MiniArac QLabel {{ background:transparent; border:none; }}"
        )
        sh = QGraphicsDropShadowEffect(kart)
        sh.setOffset(0, 5); sh.setBlurRadius(18); sh.setColor(QColor(0, 0, 0, 160))
        kart.setGraphicsEffect(sh)

        def _enter(_e):
            sh.setBlurRadius(26); sh.setColor(QColor(212, 175, 55, 120))
            kart.setStyleSheet(
                f"QFrame#MiniArac {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
                f"stop:0 {CARD2}, stop:1 {CARD});"
                f" border:1.5px solid {PRIMARY}; border-radius:16px; }}"
                f"QFrame#MiniArac QLabel {{ background:transparent; border:none; }}"
            )
        def _leave(_e):
            sh.setBlurRadius(18); sh.setColor(QColor(0, 0, 0, 160))
            kart.setStyleSheet(
                f"QFrame#MiniArac {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
                f"stop:0 {CARD2}, stop:1 {CARD});"
                f" border:1px solid {BORDER_S}; border-radius:16px; }}"
                f"QFrame#MiniArac QLabel {{ background:transparent; border:none; }}"
            )
        def _click(_e):
            self.__arac_detay_ac_dogrudan(arac)
        kart.enterEvent = _enter         # type: ignore[assignment]
        kart.leaveEvent = _leave         # type: ignore[assignment]
        kart.mousePressEvent = _click    # type: ignore[assignment]

        # ─── ÜST: GÖRSEL + OVERLAY'LER ───────────────────────
        gorsel_w = QFrame(kart)
        gorsel_w.setStyleSheet(
            f"background:{CARD}; border:none;"
            f" border-top-left-radius:16px; border-top-right-radius:16px;"
        )
        gorsel_w.setGeometry(0, 0, W, IMG_H)

        path = gorsel_bul(arac)
        if path:
            px = QPixmap(path).scaled(
                W, IMG_H,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            img = QLabel(gorsel_w)
            img.setPixmap(px.copy(
                max(0, (px.width() - W) // 2), 0, W, IMG_H,
            ))
            img.setGeometry(0, 0, W, IMG_H)
        else:
            ic = QLabel("🚗", gorsel_w)
            ic.setFont(QFont("Segoe UI", 32))
            ic.setStyleSheet(f"color:{PRIMARY};")
            ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ic.setGeometry(0, 0, W, IMG_H)

        grad = QFrame(gorsel_w)
        grad.setStyleSheet(
            f"QFrame {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            f"stop:0 rgba(11,11,11,0), stop:1 rgba(11,11,11,200)); border:none; }}"
        )
        grad.setGeometry(0, IMG_H - 48, W, 48)

        # Sol üst: sınıf rozeti
        if sinif == "vip":
            sinif_lbl = QLabel(f"  {sinif.upper()}  ", gorsel_w)
            sinif_lbl.setStyleSheet(
                f"background:rgba(0,0,0,0.85); color:{PRIMARY};"
                f" border:1px solid {PRIMARY}; border-radius:7px;"
                f" padding:2px 7px; letter-spacing:1px;"
            )
        else:
            sinif_lbl = QLabel(f"  {sinif.upper()}  ", gorsel_w)
            sinif_lbl.setStyleSheet(
                f"background:{sinif_renk}; color:#0B0B0B;"
                f" border-radius:7px; padding:2px 7px; letter-spacing:1px;"
            )
        sinif_lbl.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
        sinif_lbl.adjustSize()
        sinif_lbl.move(10, 10)

        # Sağ üst: favori butonu
        fav_var = self.backend.favori_var_mi(self.hesap.kullanici_id, arac.arac_id)
        fav_btn = QPushButton(("♥" if fav_var else "♡"), gorsel_w)
        fav_btn.setFixedSize(28, 28)
        fav_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        fav_btn.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        if fav_var:
            fav_btn.setStyleSheet(
                f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
                f" border:none; border-radius:14px; }}"
                f"QPushButton:hover {{ background:{GOLD_SOFT}; }}"
            )
        else:
            fav_btn.setStyleSheet(
                f"QPushButton {{ background:rgba(11,11,11,0.7); color:{TEXT};"
                f" border:1px solid {BORDER}; border-radius:14px; }}"
                f"QPushButton:hover {{ background:rgba(0,0,0,0.9); color:{PRIMARY};"
                f" border-color:{PRIMARY}; }}"
            )
        fav_btn.move(W - 28 - 10, 10)
        # Click event'inin karta yansımaması için stop
        def _fav_click(_=False, a=arac, d=None):
            self.__hizli_favori_toggle(a)
            # Kart yeniden çizilsin diye dialogda yenileme yok — sadece toast
        fav_btn.clicked.connect(_fav_click)

        # ─── ALT: BİLGİ ALANI ────────────────────────────────
        alt = QFrame(kart)
        alt.setStyleSheet("background:transparent; border:none;")
        alt.setGeometry(0, IMG_H, W, H - IMG_H)
        al = QVBoxLayout(alt)
        al.setContentsMargins(12, 8, 12, 10)
        al.setSpacing(2)

        marka_lbl = QLabel(f"{arac.marka} {arac.model}")
        marka_lbl.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        marka_lbl.setStyleSheet(f"color:{TEXT};")
        marka_lbl.setWordWrap(False)
        # uzun isimleri elide et
        fm = marka_lbl.fontMetrics()
        marka_lbl.setText(fm.elidedText(
            f"{arac.marka} {arac.model}", Qt.TextElideMode.ElideRight, W - 24
        ))
        al.addWidget(marka_lbl)

        meta = QLabel(
            f"{(arac.vites or '—')[:3].title()} • {(arac.yakit or '—')[:3].title()} • {arac.koltuk} K"
        )
        meta.setFont(QFont("Segoe UI", 8))
        meta.setStyleSheet(f"color:{MUTED};")
        al.addWidget(meta)

        al.addStretch()

        # Fiyat + durum satırı
        son = QHBoxLayout()
        son.setSpacing(6)
        son.setContentsMargins(0, 0, 0, 0)
        fiyat_lbl = QLabel(f"{dk_fiyat:.2f}")
        fiyat_lbl.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        fiyat_lbl.setStyleSheet(f"color:{PRIMARY};")
        son.addWidget(fiyat_lbl, 0, Qt.AlignmentFlag.AlignBottom)
        birim_lbl = QLabel("TL/dk")
        birim_lbl.setFont(QFont("Segoe UI", 8))
        birim_lbl.setStyleSheet(f"color:{TEXT2};")
        son.addWidget(birim_lbl, 0, Qt.AlignmentFlag.AlignBottom)
        son.addStretch()

        durum_lbl = QLabel("Müsait" if durum_ok else "Kirada")
        durum_lbl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        if durum_ok:
            durum_lbl.setStyleSheet(
                f"color:#0B0B0B; background:{PRIMARY};"
                f" border-radius:6px; padding:2px 7px;"
            )
        else:
            durum_lbl.setStyleSheet(
                f"color:{MUTED}; background:{GLASS};"
                f" border:1px solid {BORDER}; border-radius:6px; padding:2px 7px;"
            )
        son.addWidget(durum_lbl, 0, Qt.AlignmentFlag.AlignBottom)
        al.addLayout(son)

        return kart

    def __kart_grid_yenile(self):
        sinif  = self._f_sinif.currentText()  if self._f_sinif.currentIndex()  > 0 else None
        vites  = self._f_vites.currentText()  if self._f_vites.currentIndex()  > 0 else None
        yakit  = self._f_yakit.currentText()  if self._f_yakit.currentIndex()  > 0 else None
        sadece = self._f_sadece.currentIndex() == 0

        araclar = self.backend.araclari_filtrele(
            sinif=sinif, vites=vites, yakit=yakit, sadece_musait=sadece
        )

        # Hero istatistikleri güncelle (sadece desktop'ta görünür)
        tum = self.backend.araclari_getir()
        self._stat_toplam.setText(str(len(tum)))
        self._stat_musait.setText(str(len([a for a in tum if a.musait_mi])))
        self._stat_premium.setText(str(len([a for a in tum if a.sinif in ("premium", "vip")])))

        while self._kart_grid.count():
            item = self._kart_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        is_mobile = self._mobile
        if is_mobile:
            # Yatay strip: küçük mobil kart
            for arac in araclar:
                kart = self.__mobil_arac_karti(arac)
                self._kart_grid.addWidget(kart)
            self._kart_grid.addStretch()
            if not araclar:
                bos = EmptyStateWidget(
                    "🔍", "Araç Bulunamadı",
                    "Filtre kriterlerinizi değiştirin veya sıfırlayın."
                )
                self._kart_grid.addWidget(bos)
            return

        # Desktop grid (3 kolon)
        cols = 3
        for i, arac in enumerate(araclar):
            kart = AracKartiWidget(
                arac,
                on_detay=self.__arac_detay_ac_dogrudan,
                on_kirala=self.__kiralamayi_ac,
                on_fav=self.__hizli_favori_toggle,
            )
            self._kart_grid.addWidget(kart, i // cols, i % cols)

        if not araclar:
            bos = EmptyStateWidget(
                "🔍", "Araç Bulunamadı",
                "Filtre kriterlerinizi değiştirin veya sıfırlayın."
            )
            self._kart_grid.addWidget(bos, 0, 0, 1, cols)

    # ── Mobil için premium araç kartı ───────────────────────
    def __mobil_arac_karti(self, arac):
        """
        Premium mobil araç kartı (240×460):
          - Üst: araç görseli + alt gradient + sol üstte sınıf rozeti + sağ üstte favori
          - Marka/Model + alt bilgi (vites • yakıt • koltuk)
          - Yakıt/batarya gold progress + durum etiketi
          - Dakika fiyatı (büyük) + km ücreti + opsiyonel günlük badge + Müsait/Kirada
          - Detay + Kirala butonları
        """
        from pricing import SINIF_FIYAT, KM_TARIFE, GUNLUK_TARIFE

        sinif = (arac.sinif or "standart").lower()
        sinif_renk = SINIF_RENK.get(sinif, PRIMARY)
        durum_ok = arac.musait_mi
        is_elektrik = (arac.yakit or "").lower() in ("elektrik", "hibrit")

        # Sınıfa göre demo yakıt %
        if sinif == "vip":
            yakit_pct, yakit_durum = 92, "Tam dolu"
        elif sinif == "premium":
            yakit_pct, yakit_durum = 78, "Yeterli"
        elif sinif == "standart":
            yakit_pct, yakit_durum = 64, "Orta"
        else:
            yakit_pct, yakit_durum = 45, "Düşük"

        kart = QFrame()
        kart.setFixedSize(240, 460)
        kart.setObjectName("MobArac")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        kart.setCursor(Qt.CursorShape.PointingHandCursor)
        kart.setStyleSheet(
            f"QFrame#MobArac {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            f"stop:0 {CARD2}, stop:1 {CARD});"
            f" border:1px solid {BORDER_S}; border-radius:20px; }}"
            f"QFrame#MobArac QLabel {{ background:transparent; border:none; }}"
        )

        # Hover gold glow
        sh = QGraphicsDropShadowEffect(kart)
        sh.setOffset(0, 6); sh.setBlurRadius(20); sh.setColor(QColor(0, 0, 0, 140))
        kart.setGraphicsEffect(sh)

        def _enter(_e):
            sh.setBlurRadius(30); sh.setColor(QColor(212, 175, 55, 110))
            kart.setStyleSheet(
                f"QFrame#MobArac {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
                f"stop:0 {CARD2}, stop:1 {CARD});"
                f" border:1.5px solid {PRIMARY}; border-radius:20px; }}"
                f"QFrame#MobArac QLabel {{ background:transparent; border:none; }}"
            )
        def _leave(_e):
            sh.setBlurRadius(20); sh.setColor(QColor(0, 0, 0, 140))
            kart.setStyleSheet(
                f"QFrame#MobArac {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
                f"stop:0 {CARD2}, stop:1 {CARD});"
                f" border:1px solid {BORDER_S}; border-radius:20px; }}"
                f"QFrame#MobArac QLabel {{ background:transparent; border:none; }}"
            )
        kart.enterEvent = _enter   # type: ignore[assignment]
        kart.leaveEvent = _leave   # type: ignore[assignment]

        # ─── 1. ÜST GÖRSEL ALANI (overlay'lerle) ────────────
        gorsel_w = QFrame(kart)
        gorsel_w.setObjectName("ImgWrap")
        gorsel_w.setStyleSheet(
            f"QFrame#ImgWrap {{ background:{CARD};"
            f" border-top-left-radius:20px; border-top-right-radius:20px;"
            f" border:none; }}"
        )
        gorsel_w.setGeometry(0, 0, 240, 150)

        # Araç görseli
        path = gorsel_bul(arac)
        if path:
            px = QPixmap(path).scaled(
                240, 150,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            img = QLabel(gorsel_w)
            img.setPixmap(px.copy(
                max(0, (px.width() - 240) // 2), 0, 240, 150
            ))
            img.setGeometry(0, 0, 240, 150)
        else:
            ic = QLabel("🚗", gorsel_w)
            ic.setFont(QFont("Segoe UI", 44))
            ic.setStyleSheet(f"color:{PRIMARY};")
            ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ic.setGeometry(0, 0, 240, 150)

        # Alt gradient (görseli alttan kart zeminine bağla)
        grad = QFrame(gorsel_w)
        grad.setStyleSheet(
            f"QFrame {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            f"stop:0 rgba(11,11,11,0), stop:1 rgba(20,20,20,200)); border:none; }}"
        )
        grad.setGeometry(0, 90, 240, 60)

        # Sol üst: sınıf rozeti
        if sinif == "vip":
            sinif_lbl = QLabel(f"  {sinif.upper()}  ", gorsel_w)
            sinif_lbl.setStyleSheet(
                f"background:rgba(0,0,0,0.85); color:{PRIMARY};"
                f" border:1px solid {PRIMARY}; border-radius:8px;"
                f" padding:3px 9px; letter-spacing:1px;"
            )
        else:
            sinif_lbl = QLabel(f"  {sinif.upper()}  ", gorsel_w)
            sinif_lbl.setStyleSheet(
                f"background:{sinif_renk}; color:#0B0B0B;"
                f" border-radius:8px; padding:3px 9px; letter-spacing:1px;"
            )
        sinif_lbl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        sinif_lbl.adjustSize()
        sinif_lbl.move(12, 12)

        # Sağ üst: favori
        fav_var = self.backend.favori_var_mi(self.hesap.kullanici_id, arac.arac_id)
        fav_btn = QPushButton(("♥" if fav_var else "♡"), gorsel_w)
        fav_btn.setFixedSize(34, 34)
        fav_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        fav_btn.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        if fav_var:
            fav_btn.setStyleSheet(
                f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
                f" border:none; border-radius:17px; }}"
                f"QPushButton:hover {{ background:{GOLD_SOFT}; }}"
            )
        else:
            fav_btn.setStyleSheet(
                f"QPushButton {{ background:rgba(11,11,11,0.7); color:{TEXT};"
                f" border:1px solid {BORDER}; border-radius:17px; }}"
                f"QPushButton:hover {{ background:rgba(0,0,0,0.9); color:{PRIMARY};"
                f" border-color:{PRIMARY}; }}"
            )
        fav_btn.move(240 - 34 - 12, 12)
        fav_btn.clicked.connect(
            lambda _=False, a=arac: (
                self.__hizli_favori_toggle(a),
                self.__kart_grid_yenile(),
            )
        )

        # ─── 2-6. ALT İÇERİK ───────────────────────────────
        body = QWidget(kart)
        body.setStyleSheet("background:transparent;")
        body.setGeometry(0, 150, 240, 460 - 150)
        bv = QVBoxLayout(body)
        bv.setContentsMargins(14, 12, 14, 12)
        bv.setSpacing(8)

        # Marka/Model + alt info
        ad_lbl = QLabel()
        ad_lbl.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        ad_lbl.setStyleSheet(f"color:{TEXT};")
        fm = ad_lbl.fontMetrics()
        ad_text = fm.elidedText(
            f"{arac.marka} {arac.model}", Qt.TextElideMode.ElideRight, 210
        )
        ad_lbl.setText(ad_text)
        bv.addWidget(ad_lbl)

        info_text = f"{arac.vites or 'Manuel'} • {arac.yakit or 'Benzin'} • {arac.koltuk or 5} Koltuk"
        info_lbl = QLabel()
        info_lbl.setFont(QFont("Segoe UI", 9))
        info_lbl.setStyleSheet(f"color:{MUTED};")
        info_text_elided = info_lbl.fontMetrics().elidedText(
            info_text, Qt.TextElideMode.ElideRight, 210
        )
        info_lbl.setText(info_text_elided)
        bv.addWidget(info_lbl)

        # Yakıt/Batarya satırı
        yakit_row = QHBoxLayout()
        yakit_row.setSpacing(6)
        y_ico = QLabel("🔋" if is_elektrik else "⛽")
        y_ico.setFont(QFont("Segoe UI", 11))
        y_ico.setStyleSheet(f"color:{PRIMARY};")
        yakit_row.addWidget(y_ico)
        y_pct_lbl = QLabel(f"%{yakit_pct}")
        y_pct_lbl.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        y_pct_lbl.setStyleSheet(f"color:{TEXT};")
        yakit_row.addWidget(y_pct_lbl)
        yakit_row.addStretch()
        y_durum_lbl = QLabel(yakit_durum)
        y_durum_lbl.setFont(QFont("Segoe UI", 8))
        y_durum_lbl.setStyleSheet(f"color:{MUTED};")
        yakit_row.addWidget(y_durum_lbl)
        bv.addLayout(yakit_row)

        # Yakıt progress bar (gold)
        yk_back = QFrame()
        yk_back.setFixedHeight(5)
        yk_back.setStyleSheet(
            f"QFrame {{ background:{GLASS}; border:none; border-radius:3px; }}"
        )
        yk_fill = QFrame(yk_back)
        yk_fill.setStyleSheet(
            f"QFrame {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {GOLD_SOFT}); border:none; border-radius:3px; }}"
        )
        # 240 - 28 padding = 212 max width; %78 = 165
        fill_w = int((240 - 28) * (yakit_pct / 100.0))
        yk_fill.setGeometry(0, 0, fill_w, 5)
        bv.addWidget(yk_back)

        # Spacer mini
        spacer1 = QFrame()
        spacer1.setFixedHeight(2)
        spacer1.setStyleSheet("background:transparent; border:none;")
        bv.addWidget(spacer1)

        # Fiyat satırları
        saatlik = SINIF_FIYAT.get(sinif, 0)
        dk_f = round(saatlik / 60, 2) if saatlik else 0
        km_f = KM_TARIFE.get(sinif, 26.99)
        gunluk = GUNLUK_TARIFE.get(sinif, 0)

        # Dakika fiyatı (büyük) + sağda durum rozeti
        fiyat_row = QHBoxLayout()
        fiyat_row.setSpacing(4)
        dk_lbl = QLabel(f"{dk_f:,.2f}")
        dk_lbl.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        dk_lbl.setStyleSheet(f"color:{PRIMARY};")
        fiyat_row.addWidget(dk_lbl)
        dk_unit_lbl = QLabel("TL/dk")
        dk_unit_lbl.setFont(QFont("Segoe UI", 9))
        dk_unit_lbl.setStyleSheet(f"color:{MUTED};")
        dk_unit_lbl.setAlignment(Qt.AlignmentFlag.AlignBottom)
        fiyat_row.addWidget(dk_unit_lbl)
        fiyat_row.addStretch()

        if durum_ok:
            durum_lbl = QLabel("Müsait")
            durum_lbl.setStyleSheet(
                f"background:{PRIMARY}; color:#0B0B0B; border-radius:8px;"
                f" padding:2px 8px;"
            )
        else:
            durum_lbl = QLabel("Kirada")
            durum_lbl.setStyleSheet(
                f"background:{GLASS}; color:{MUTED};"
                f" border:1px solid {BORDER_S}; border-radius:8px; padding:2px 8px;"
            )
        durum_lbl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        durum_lbl.setMinimumHeight(20)
        fiyat_row.addWidget(durum_lbl, 0, Qt.AlignmentFlag.AlignBottom)
        bv.addLayout(fiyat_row)

        # Km ücreti
        km_lbl = QLabel(f"+{km_f:,.2f} TL/km")
        km_lbl.setFont(QFont("Segoe UI", 9))
        km_lbl.setStyleSheet(f"color:{MUTED};")
        bv.addWidget(km_lbl)

        # Günlük badge (varsa)
        if gunluk:
            gunluk_lbl = QLabel(f"  Günlük {gunluk:,.0f} TL  ")
            gunluk_lbl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            gunluk_lbl.setStyleSheet(
                f"background:rgba(212,175,55,0.12); color:{PRIMARY};"
                f" border:1px solid rgba(212,175,55,0.4);"
                f" border-radius:8px; padding:2px 8px;"
            )
            gunluk_lbl.setMinimumHeight(20)
            gunluk_row = QHBoxLayout()
            gunluk_row.addWidget(gunluk_lbl, 0, Qt.AlignmentFlag.AlignLeft)
            gunluk_row.addStretch()
            bv.addLayout(gunluk_row)

        bv.addStretch()

        # Aksiyon butonları (Detay + Kirala)
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        det_btn = QPushButton("Detay")
        det_btn.setFixedHeight(36)
        det_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        det_btn.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        det_btn.setStyleSheet(
            f"QPushButton {{ background:transparent; color:{PRIMARY};"
            f" border:1.5px solid {PRIMARY}; border-radius:10px; padding:0 10px; }}"
            f"QPushButton:hover {{ background:{CARD2}; color:{GOLD_SOFT}; }}"
        )
        det_btn.clicked.connect(lambda _=False, a=arac: self.__arac_detay_ac_dogrudan(a))
        btn_row.addWidget(det_btn, 1)

        if durum_ok:
            kira_btn = QPushButton("Kirala  →")
            kira_btn.setFixedHeight(36)
            kira_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            kira_btn.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            kira_btn.setStyleSheet(
                f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
                f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
                f" border:none; border-radius:10px; padding:0 10px; }}"
                f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
                f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
            )
            kira_btn.clicked.connect(lambda _=False, a=arac: self.__kiralamayi_ac(a))
            btn_row.addWidget(kira_btn, 1)
        else:
            kira_btn = QPushButton("Kirada")
            kira_btn.setFixedHeight(36)
            kira_btn.setEnabled(False)
            kira_btn.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            kira_btn.setStyleSheet(
                f"QPushButton {{ background:{GLASS}; color:{MUTED};"
                f" border:1px solid {BORDER_S}; border-radius:10px; padding:0 10px; }}"
            )
            btn_row.addWidget(kira_btn, 1)
        bv.addLayout(btn_row)

        # Kart gövdesine tıklama (buton dışı) → detay
        def _click(e, a=arac):
            self.__arac_detay_ac_dogrudan(a)
        kart.mousePressEvent = _click  # type: ignore[assignment]
        return kart

    def __arac_detay_ac_dogrudan(self, arac):
        from ui.dialogs import AracDetayDiyalogu
        dlg = AracDetayDiyalogu(arac, self.backend, self.hesap, self)
        sonuc = dlg.exec()
        if sonuc == AracDetayDiyalogu.KIRALA_CODE:
            self.__kiralamayi_ac(arac)
        elif sonuc == AracDetayDiyalogu.HARITA_CODE:
            # Harita sekmesine geç ve seçilen aracı odakla
            self.__sayfa_gec("harita")
            if hasattr(self, "_harita_widget"):
                try:
                    self._harita_widget.focus_arac(arac.arac_id)
                except Exception:
                    pass
        else:
            self.__kart_grid_yenile()

    def __hizli_favori_toggle(self, arac):
        ok, msg = self.backend.favori_toggle(self.hesap.kullanici_id, arac.arac_id)
        kind = "success" if ok else "error"
        self._toast(msg, kind=kind)

    # ────────────────────────────────────────────────────────
    # HARİTA — Leaflet + Bottom Sheet
    # ────────────────────────────────────────────────────────
    def __harita_sayfasi(self):
        from ui.harita import HaritaWidget
        page = QWidget()
        page.setStyleSheet(f"background:{BG};")
        outer = QVBoxLayout(page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self._harita_widget = HaritaWidget(self.backend, mobile_mode=self._mobile)
        self._harita_widget.detay_istendi.connect(self.__arac_detay_ac_dogrudan)
        self._harita_widget.kirala_istendi.connect(self.__kiralamayi_ac)
        outer.addWidget(self._harita_widget, 1)
        return page

    # ────────────────────────────────────────────────────────
    # FAVORİLER — Kart grid (tablo değil)
    # ────────────────────────────────────────────────────────
    def __favoriler_sayfasi(self):
        self._fav_page = QWidget()
        self._fav_page.setStyleSheet(f"background:{BG};")
        lay = QVBoxLayout(self._fav_page)
        lay.setContentsMargins(30, 24, 30, 16)
        lay.setSpacing(16)

        self.__sayfa_baslik(lay, "Favorilerim", "Kaydettiğiniz araçlar")
        lay.addWidget(_sep())

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(_scroll_style())

        self._fav_konteyner = QWidget()
        self._fav_konteyner.setStyleSheet(f"background:{BG};")
        self._fav_grid = QGridLayout(self._fav_konteyner)
        self._fav_grid.setContentsMargins(2, 4, 2, 8)
        self._fav_grid.setSpacing(20)

        scroll.setWidget(self._fav_konteyner)
        lay.addWidget(scroll)
        return self._fav_page

    def __favori_grid_yenile(self):
        """Favoriler kart gridini DB'den çekilen verilerle doldurur."""
        while self._fav_grid.count():
            item = self._fav_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        araclar = self.backend.kullanici_favorileri(self.hesap.kullanici_id)

        if not araclar:
            bos = EmptyStateWidget(
                "♥", "Henüz Favori Yok",
                "Araç kartlarında ♥ butonuna tıklayarak favorilerinize ekleyebilirsiniz."
            )
            self._fav_grid.addWidget(bos, 0, 0, 1, 3)
            return

        cols = 1 if self._mobile else 3
        for i, arac in enumerate(araclar):
            kart = AracKartiWidget(
                arac,
                on_detay=self.__arac_detay_ac_dogrudan,
                on_kirala=self.__kiralamayi_ac,
                on_cikar=self.__favori_kaldir_ve_yenile,
            )
            self._fav_grid.addWidget(kart, i // cols, i % cols)

    def __favori_kaldir_ve_yenile(self, arac):
        self.backend.favori_kaldir(self.hesap.kullanici_id, arac.arac_id)
        self.__favori_grid_yenile()

    # ────────────────────────────────────────────────────────
    # KİRALAMAM — kart tabanlı liste (mobil & desktop)
    # ────────────────────────────────────────────────────────
    def __kiralamam_sayfasi(self):
        is_mobile = self._mobile
        self._kira_page = QWidget()
        self._kira_page.setStyleSheet(f"background:{BG};")

        outer = QVBoxLayout(self._kira_page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(_scroll_style())

        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")
        lay = QVBoxLayout(wrap)
        if is_mobile:
            lay.setContentsMargins(18, 16, 18, 18)
            lay.setSpacing(12)
        else:
            lay.setContentsMargins(30, 24, 30, 16)
            lay.setSpacing(14)

        # Başlık
        b = QLabel("Kiralamalarım")
        b.setFont(QFont("Segoe UI", 20 if is_mobile else 22, QFont.Weight.Bold))
        b.setStyleSheet(f"color:{TEXT}; background:transparent;")
        lay.addWidget(b)
        alt = QLabel("Geçmiş ve aktif kiralamalarınız")
        alt.setFont(QFont("Segoe UI", 11))
        alt.setStyleSheet(f"color:{MUTED}; background:transparent;")
        lay.addWidget(alt)
        lay.addSpacing(4)

        # Aktif kiralamayı bitir butonu (üstte, full-width mobile)
        btn_bitir = QPushButton("✓  Aktif Kiralamayı Bitir")
        btn_bitir.setFixedHeight(46)
        btn_bitir.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_bitir.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        btn_bitir.setStyleSheet(
            f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
            f" border:none; border-radius:12px; padding:0 18px; }}"
            f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
            f"QPushButton:disabled {{ background:{CARD2}; color:{MUTED}; }}"
        )
        btn_bitir.clicked.connect(self.__kiralama_bitir)
        lay.addWidget(btn_bitir)

        # Kart konteyner
        self._kira_kart_konteyner = QWidget()
        self._kira_kart_konteyner.setStyleSheet(f"background:{BG};")
        self._kira_kart_lay = QVBoxLayout(self._kira_kart_konteyner)
        self._kira_kart_lay.setContentsMargins(0, 4, 0, 0)
        self._kira_kart_lay.setSpacing(10)
        lay.addWidget(self._kira_kart_konteyner)
        lay.addStretch()

        scroll.setWidget(wrap)
        outer.addWidget(scroll)
        return self._kira_page

    def __kiralama_tablosu_doldur(self):
        """Kiralama listesini kart tabanlı olarak yeniden çizer."""
        if not hasattr(self, "_kira_kart_lay"):
            return
        # Eski kartları temizle
        while self._kira_kart_lay.count():
            it = self._kira_kart_lay.takeAt(0)
            if it.widget():
                it.widget().deleteLater()

        if not self.kullanici:
            return
        ok, sonuc = self.backend.kullanici_kiralama_gecmisi(self.kullanici.kullanici_id)
        if not ok:
            return
        kiralamalar = sonuc["kiralamalar"]

        # Aktif sürüş banner'ı (varsa en üstte)
        aktifler = [k for k in kiralamalar if k.aktif_mi]
        if aktifler:
            self._kira_kart_lay.addWidget(self.__aktif_surus_banner(aktifler[0]))

        if not kiralamalar:
            bos = EmptyStateWidget(
                "📋", "Henüz Kiralama Yok",
                "İlk kiralamanızı yapmak için Ana Sayfa'dan bir araç seçin."
            )
            self._kira_kart_lay.addWidget(bos)
            return

        for k in kiralamalar:
            self._kira_kart_lay.addWidget(self.__kiralamam_kart(k))

    def __aktif_surus_banner(self, k):
        """'Aktif Sürüşün Var → Devam Et' uyarı kartı."""
        banner = _ClickableRow(on_click=self.__aktif_surus_devam)
        banner.setObjectName("AktBan")
        banner.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        banner.setCursor(Qt.CursorShape.PointingHandCursor)
        banner.setMinimumHeight(74)
        banner.setStyleSheet(
            f"QFrame#AktBan {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 #1F1810, stop:1 #2A2010);"
            f" border:1.5px solid {PRIMARY}; border-radius:16px; }}"
            f"QFrame#AktBan:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 #2A2010, stop:1 #3A2C12); }}"
            f"QFrame#AktBan QLabel {{ background:transparent; border:none; }}"
        )
        bh = QHBoxLayout(banner)
        bh.setContentsMargins(16, 12, 16, 12)
        bh.setSpacing(12)

        ico = QLabel("●")
        ico.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        ico.setStyleSheet(f"color:{PRIMARY};")
        ico.setFixedWidth(20)
        bh.addWidget(ico, 0, Qt.AlignmentFlag.AlignVCenter)

        col = QVBoxLayout()
        col.setSpacing(2)
        t1 = QLabel("Aktif Sürüşün Var")
        t1.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        t1.setStyleSheet(f"color:{PRIMARY};")
        col.addWidget(t1)
        t2 = QLabel(k.arac_bilgisi or "—")
        t2.setFont(QFont("Segoe UI", 10))
        t2.setStyleSheet(f"color:{TEXT2};")
        col.addWidget(t2)
        bh.addLayout(col, 1)

        chev = QLabel("Devam Et  →")
        chev.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        chev.setStyleSheet(f"color:{PRIMARY};")
        bh.addWidget(chev, 0, Qt.AlignmentFlag.AlignVCenter)
        return banner

    def __aktif_surus_devam(self):
        """Banner'a tıklayınca aktif sürüş ekranına dön."""
        # Aktif kiralamanın araç ID'sini bul
        if not self.kullanici:
            return
        aktifler = [
            k for k in self.backend.aktif_kiralamalar()
            if k.kullanici_id == self.kullanici.kullanici_id
        ]
        if not aktifler:
            return
        k = aktifler[0]
        arac = next(
            (a for a in self.backend.araclari_getir() if a.arac_id == k.arac_id),
            None
        )
        if arac:
            self.__aktif_surus_baslat(
                arac, k.baslangic_saati,
                rental_type=k.rental_type,
                gun_sayisi=k.gun_sayisi,
            )

    def __kiralamam_kart(self, k):
        """Tek kiralama kartı — mobil & desktop ortak."""
        from datetime import datetime
        aktif = k.aktif_mi

        kart = QFrame()
        kart.setObjectName("KiraKart")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        bord = PRIMARY if aktif else BORDER_S
        bw   = 2 if aktif else 1
        kart.setStyleSheet(
            f"QFrame#KiraKart {{ background:{CARD};"
            f" border:{bw}px solid {bord}; border-radius:16px; }}"
            f"QFrame#KiraKart QLabel {{ background:transparent; border:none; }}"
        )
        ksh = QGraphicsDropShadowEffect(kart)
        ksh.setOffset(0, 4); ksh.setBlurRadius(16); ksh.setColor(QColor(0, 0, 0, 110))
        kart.setGraphicsEffect(ksh)

        kv = QVBoxLayout(kart)
        kv.setContentsMargins(16, 14, 16, 14)
        kv.setSpacing(10)

        # Üst satır: araç adı solda + durum rozeti sağda
        top = QHBoxLayout()
        top.setSpacing(8)
        ad_lbl = QLabel(k.arac_bilgisi or "-")
        ad_lbl.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        ad_lbl.setStyleSheet(f"color:{TEXT}; background:transparent;")
        ad_lbl.setWordWrap(True)
        top.addWidget(ad_lbl, 1)

        durum_lbl = QLabel("AKTİF" if aktif else "TAMAMLANDI")
        durum_lbl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        if aktif:
            durum_lbl.setStyleSheet(
                f"background:{PRIMARY}; color:#0B0B0B; border-radius:9px;"
                f" padding:3px 10px; letter-spacing:1px;"
            )
        else:
            durum_lbl.setStyleSheet(
                f"background:{GLASS}; color:{MUTED}; border:1px solid {BORDER_S};"
                f" border-radius:9px; padding:3px 10px; letter-spacing:1px;"
            )
        durum_lbl.setMinimumHeight(22)
        top.addWidget(durum_lbl, 0, Qt.AlignmentFlag.AlignTop)
        kv.addLayout(top)

        # Tipe göre alt chip (Dakikalık / Günlük)
        tip = getattr(k, "rental_type", "minute") or "minute"
        gun_sayisi = getattr(k, "gun_sayisi", 0) or 0
        tip_text = (f"📅  Günlük · {gun_sayisi} gün"
                    if tip == "daily" else "⏱  Dakikalık")
        tip_lbl = QLabel(tip_text)
        tip_lbl.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        tip_lbl.setStyleSheet(
            f"background:transparent; color:{PRIMARY};"
            f" border:1px solid {PRIMARY}; border-radius:9px;"
            f" padding:2px 8px;"
        )
        tip_lbl.setMinimumHeight(22)
        tip_row = QHBoxLayout()
        tip_row.addWidget(tip_lbl, 0, Qt.AlignmentFlag.AlignLeft)
        tip_row.addStretch()
        kv.addLayout(tip_row)

        # Tarih satırları
        def kv_satir(label, value):
            r = QHBoxLayout()
            l = QLabel(label)
            l.setFont(QFont("Segoe UI", 10))
            l.setStyleSheet(f"color:{MUTED}; background:transparent;")
            v = QLabel(value)
            v.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            v.setStyleSheet(f"color:{TEXT}; background:transparent;")
            v.setWordWrap(False)
            r.addWidget(l); r.addStretch(); r.addWidget(v)
            return r

        # Süre hesabı
        sure_text = "—"
        try:
            bas_dt = datetime.strptime(k.baslangic_saati, "%Y-%m-%d %H:%M:%S")
            if k.bitis_saati:
                bit_dt = datetime.strptime(k.bitis_saati, "%Y-%m-%d %H:%M:%S")
            else:
                bit_dt = datetime.now()
            delta = bit_dt - bas_dt
            tot_min = max(0, int(delta.total_seconds() // 60))
            saat = tot_min // 60
            dk = tot_min % 60
            if saat > 0:
                sure_text = f"{saat} sa {dk} dk"
            else:
                sure_text = f"{dk} dk"
        except Exception:
            pass

        kv.addLayout(kv_satir("Başlangıç", k.baslangic_saati or "—"))
        kv.addLayout(kv_satir("Bitiş",     k.bitis_saati or "—"))
        kv.addLayout(kv_satir("Süre",      sure_text))

        ucret_str = f"{k.toplam_fiyat:,.2f} TL" if k.toplam_fiyat else "—"
        ucret_row = QHBoxLayout()
        ul = QLabel("Ücret")
        ul.setFont(QFont("Segoe UI", 10))
        ul.setStyleSheet(f"color:{MUTED}; background:transparent;")
        uv = QLabel(ucret_str)
        uv.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        uv.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        ucret_row.addWidget(ul); ucret_row.addStretch(); ucret_row.addWidget(uv)
        kv.addLayout(ucret_row)

        # Ödeme durumu chip'i (sadece tamamlanmış kiralamalar için anlamlı)
        odeme_status = (getattr(k, "payment_status", "pending") or "pending")
        if not aktif:
            ode_row = QHBoxLayout()
            ol = QLabel("Ödeme")
            ol.setFont(QFont("Segoe UI", 10))
            ol.setStyleSheet(f"color:{MUTED}; background:transparent;")
            ode_row.addWidget(ol)
            ode_row.addStretch()
            if odeme_status == "paid":
                chip = QLabel("✓  Ödendi")
                chip.setStyleSheet(
                    f"background:{PRIMARY}; color:#0B0B0B; border-radius:9px;"
                    f" padding:3px 10px;"
                )
            else:
                chip = QLabel("⏳  Ödeme Bekliyor")
                chip.setStyleSheet(
                    f"background:transparent; color:{PRIMARY};"
                    f" border:1px solid {PRIMARY}; border-radius:9px;"
                    f" padding:3px 10px;"
                )
            chip.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            chip.setMinimumHeight(22)
            ode_row.addWidget(chip)
            kv.addLayout(ode_row)

        # Butonlar
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        det_btn = QPushButton("Detay")
        det_btn.setFixedHeight(36)
        det_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        det_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        det_btn.setStyleSheet(
            f"QPushButton {{ background:transparent; color:{PRIMARY};"
            f" border:1.5px solid {PRIMARY}; border-radius:10px; padding:0 16px; }}"
            f"QPushButton:hover {{ background:{CARD2}; color:{GOLD_SOFT}; }}"
        )
        det_btn.clicked.connect(lambda: self.__kiralamam_detay_ac(k))
        btn_row.addWidget(det_btn, 1)

        if aktif:
            bit_btn = QPushButton("Kiralamayı Bitir  →")
            bit_btn.setFixedHeight(36)
            bit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            bit_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            bit_btn.setStyleSheet(
                f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
                f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
                f" border:none; border-radius:10px; padding:0 16px; }}"
                f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
                f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
            )
            bit_btn.clicked.connect(lambda: self.__kiralama_bitir_id(k.arac_id))
            btn_row.addWidget(bit_btn, 1)
        elif odeme_status != "paid":
            # Tamamlanmış ama ödenmemiş → Ödemeyi Tamamla butonu
            ode_btn = QPushButton("Ödemeyi Tamamla  →")
            ode_btn.setFixedHeight(36)
            ode_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            ode_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            ode_btn.setStyleSheet(
                f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
                f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
                f" border:none; border-radius:10px; padding:0 16px; }}"
                f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
                f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
            )
            ode_btn.clicked.connect(lambda: self.__bekleyen_odeme_ac(k))
            btn_row.addWidget(ode_btn, 1)

        kv.addLayout(btn_row)
        return kart

    def __bekleyen_odeme_ac(self, k):
        """Tamamlanmış ama ödenmemiş kiralama için ödeme dialog'unu aç."""
        from ui.odeme import OdemeDialog
        # k bilgilerinden ödeme dialoguna uyumlu sözlük üret
        bilgi = {
            "kiralama_id":  k.kiralama_id,
            "arac":         k.arac_bilgisi,
            "rental_type":  k.rental_type or "minute",
            "gun_sayisi":   k.gun_sayisi or 0,
            "dakika":       0,
            "ek_km":        0,
            "toplam_fiyat": k.toplam_fiyat or 0,
            "baslangic":    k.baslangic_saati,
            "bitis":        k.bitis_saati,
        }
        # Dakika hesabı (geçmiş kiralamadan)
        try:
            from datetime import datetime as _dt
            bas = _dt.strptime(k.baslangic_saati, "%Y-%m-%d %H:%M:%S")
            bit = _dt.strptime(k.bitis_saati, "%Y-%m-%d %H:%M:%S") if k.bitis_saati else _dt.now()
            bilgi["dakika"] = max(0, int((bit - bas).total_seconds() // 60))
        except Exception:
            pass
        odeme = OdemeDialog(bilgi, self.backend, parent=self)
        odeme.exec()
        if odeme.odeme_tamamlandi_mi():
            self._toast("Ödemeniz alındı.", kind="success", title="Ödeme Tamamlandı")
        self.__kiralama_tablosu_doldur()

    def __kiralamam_detay_ac(self, k):
        """Kiralama kartında 'Detay' butonu — araç detayını aç."""
        arac = next(
            (a for a in self.backend.araclari_getir() if a.arac_id == k.arac_id),
            None
        )
        if arac:
            self.__arac_detay_ac_dogrudan(arac)

    def __kiralama_bitir_id(self, arac_id):
        """Belirli araç ID'sine göre aktif kiralamayı bitirir."""
        ok, bilgi = self.backend.kiralama_bitir(arac_id, ek_km=0)
        if ok:
            fiyat = bilgi.get("toplam_fiyat")
            if fiyat:
                self._toast(
                    f"{bilgi['arac']} · {bilgi['dakika']} dk · {fiyat:,.2f} TL",
                    kind="success", title="Kiralama Tamamlandı"
                )
            else:
                self._toast("Kiralama tamamlandı.", kind="success")
            self.__kiralama_tablosu_doldur()
        else:
            self._toast(str(bilgi), kind="error", title="İşlem Başarısız")

    def __kiralama_bitir(self):
        if not self.kullanici:
            return
        aktifler = self.backend.aktif_kiralamalar()
        benim = [k for k in aktifler if k.kullanici_id == self.kullanici.kullanici_id]
        if not benim:
            self._toast(
                "Aktif bir kiralamanız bulunmamaktadır.",
                kind="info", title="Bilgi"
            )
            return
        k = benim[0]
        ok, bilgi = self.backend.kiralama_bitir(k.arac_id, ek_km=0)
        if ok:
            fiyat = bilgi.get("toplam_fiyat")
            if fiyat:
                self._toast(
                    f"{bilgi['arac']} · {bilgi['dakika']} dk · {fiyat:,.2f} TL",
                    kind="success", title="Kiralama Tamamlandı"
                )
            else:
                self._toast("Kiralama başarıyla tamamlandı.", kind="success")
            self.__kiralama_tablosu_doldur()
        else:
            self._toast(str(bilgi), kind="error", title="İşlem Başarısız")

    # ────────────────────────────────────────────────────────
    # PROFİL  (mockup tarzı: profil kartı + cüzdan + menü + davet)
    # ────────────────────────────────────────────────────────
    def __profil_sayfasi(self):
        page = QWidget()
        page.setStyleSheet(f"background:{BG};")

        outer = QVBoxLayout(page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(_scroll_style())

        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")
        lay = QVBoxLayout(wrap)
        is_mobile = self._mobile
        if is_mobile:
            lay.setContentsMargins(18, 16, 18, 18)
            lay.setSpacing(14)
        else:
            lay.setContentsMargins(30, 24, 30, 16)
            lay.setSpacing(16)

        # ── Üst bar: ayarlar ikonu (sağda) ──────────────────
        top = QHBoxLayout()
        top.addStretch()
        ayar_btn = QPushButton("⚙")
        ayar_btn.setFixedSize(38, 38)
        ayar_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        ayar_btn.setFont(QFont("Segoe UI", 14))
        ayar_btn.setStyleSheet(
            f"QPushButton {{ background:{CARD}; color:{PRIMARY};"
            f" border:1px solid {BORDER}; border-radius:19px; }}"
            f"QPushButton:hover {{ border-color:{PRIMARY}; }}"
        )
        top.addWidget(ayar_btn)
        lay.addLayout(top)

        # ── Profil kartı: avatar + ad + Premium Üye + telefon
        prof_kart = QFrame()
        prof_kart.setObjectName("ProfKart")
        prof_kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        prof_kart.setStyleSheet(
            f"QFrame#ProfKart {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:18px; }}"
            f"QFrame#ProfKart QLabel {{ background:transparent; border:none; }}"
        )
        prof_kart.setMinimumHeight(100)
        psh = QGraphicsDropShadowEffect(prof_kart)
        psh.setOffset(0, 4); psh.setBlurRadius(18); psh.setColor(QColor(0, 0, 0, 110))
        prof_kart.setGraphicsEffect(psh)
        ph = QHBoxLayout(prof_kart)
        ph.setContentsMargins(16, 14, 16, 14)
        ph.setSpacing(14)

        # Avatar (initials)
        ad = self.hesap.ad
        initials = "".join(w[0].upper() for w in ad.split()[:2])
        av = QLabel(initials)
        av.setFixedSize(56, 56)
        av.setAlignment(Qt.AlignmentFlag.AlignCenter)
        av.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        av.setStyleSheet(
            f"background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2});"
            f" color:#0B0B0B; border-radius:28px;"
        )
        ph.addWidget(av)

        info = QVBoxLayout()
        info.setSpacing(3)

        # "Premium Üye" rozeti — taşma önleme: minimum height + padding
        prem_lbl = QLabel("Premium Üye")
        prem_lbl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        prem_lbl.setStyleSheet(
            f"color:{PRIMARY}; background:transparent;"
            f" border:1px solid {PRIMARY}; border-radius:10px;"
            f" padding:3px 10px; letter-spacing:1px;"
        )
        prem_lbl.setMinimumHeight(22)
        prem_row = QHBoxLayout()
        prem_row.setSpacing(6)
        prem_row.addWidget(prem_lbl, 0, Qt.AlignmentFlag.AlignLeft)
        prem_row.addStretch()
        info.addLayout(prem_row)

        ad_lbl = QLabel(ad)
        ad_lbl.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        ad_lbl.setStyleSheet(f"color:{TEXT}; background:transparent;")
        info.addWidget(ad_lbl)

        tel = (self.kullanici.telefon if self.kullanici else None) or "+90 ••• ••• ••• ••"
        tel_lbl = QLabel(tel)
        tel_lbl.setFont(QFont("Segoe UI", 10))
        tel_lbl.setStyleSheet(f"color:{MUTED}; background:transparent;")
        info.addWidget(tel_lbl)

        ph.addLayout(info, 1)
        lay.addWidget(prof_kart)

        # ── Cüzdan kartı ────────────────────────────────────
        cuz = QFrame()
        cuz.setObjectName("CuzKart")
        cuz.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        cuz.setStyleSheet(
            f"QFrame#CuzKart {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:16px; }}"
            f"QFrame#CuzKart QLabel {{ background:transparent; border:none; }}"
        )
        cuz.setMinimumHeight(78)
        ch = QHBoxLayout(cuz)
        ch.setContentsMargins(18, 12, 12, 12)
        ch.setSpacing(12)

        cuz_ico = QLabel("👛")
        cuz_ico.setFont(QFont("Segoe UI", 18))
        cuz_ico.setFixedSize(40, 40)
        cuz_ico.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cuz_ico.setStyleSheet(
            f"background:{GLASS}; color:{PRIMARY};"
            f" border:none; border-radius:11px;"
        )
        ch.addWidget(cuz_ico)

        cuz_col = QVBoxLayout()
        cuz_col.setSpacing(0)
        cuz_cap = QLabel("Cüzdanım")
        cuz_cap.setFont(QFont("Segoe UI", 9))
        cuz_cap.setStyleSheet(f"color:{MUTED}; background:transparent;")
        cuz_col.addWidget(cuz_cap)
        self._cuzdan_val_lbl = QLabel(f"{self._cuzdan_bakiye:,.2f} TL")
        self._cuzdan_val_lbl.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        self._cuzdan_val_lbl.setStyleSheet(f"color:{TEXT}; background:transparent;")
        cuz_col.addWidget(self._cuzdan_val_lbl)
        ch.addLayout(cuz_col, 1)

        plus_btn = QPushButton("+")
        plus_btn.setFixedSize(40, 40)
        plus_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        plus_btn.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        plus_btn.setStyleSheet(
            f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
            f" border:none; border-radius:20px; }}"
            f"QPushButton:hover {{ background:{GOLD_SOFT}; }}"
        )
        plus_btn.clicked.connect(self.__cuzdan_yukle)
        ch.addWidget(plus_btn)
        lay.addWidget(cuz)

        # ── Ehliyet doğrulama kartı ──────────────────────────
        eh_kart = QFrame()
        eh_kart.setObjectName("EhKart")
        eh_kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        eh_kart.setStyleSheet(
            f"QFrame#EhKart {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:16px; }}"
            f"QFrame#EhKart QLabel {{ background:transparent; border:none; }}"
        )
        eh_kart.setMinimumHeight(112)
        eh = QVBoxLayout(eh_kart)
        eh.setContentsMargins(18, 14, 18, 14)
        eh.setSpacing(8)

        # Üst satır: ikon + başlık + durum rozeti
        eh_head = QHBoxLayout()
        eh_head.setSpacing(10)
        eh_ico = QLabel("🪪")
        eh_ico.setFixedSize(36, 36)
        eh_ico.setAlignment(Qt.AlignmentFlag.AlignCenter)
        eh_ico.setFont(QFont("Segoe UI", 16))
        eh_ico.setStyleSheet(
            f"background:{GLASS}; color:{PRIMARY}; border-radius:10px;"
        )
        eh_head.addWidget(eh_ico)

        eh_col = QVBoxLayout()
        eh_col.setSpacing(0)
        eh_col.addWidget(_lbl("Ehliyet Doğrulama", bold=True, size=12))
        eh_col.addWidget(_lbl("Sürücü belgesi durumu", size=9, color=MUTED))
        eh_head.addLayout(eh_col, 1)

        # Demo backend metoduna göre doğrulama durumu
        try:
            durum, _ = self.backend.ehliyet_durum(
                self.hesap.kullanici_id,
                dogum_tarihi="01.01.1995",
            )
        except Exception:
            durum = "Bekleniyor"

        if durum == "Doğrulandı":
            eh_durum_lbl = QLabel("✓  Doğrulandı")
            eh_durum_lbl.setStyleSheet(
                f"background:{PRIMARY}; color:#0B0B0B; border-radius:9px;"
                f" padding:3px 10px;"
            )
        else:
            eh_durum_lbl = QLabel("⏳  Bekleniyor")
            eh_durum_lbl.setStyleSheet(
                f"background:transparent; color:{PRIMARY};"
                f" border:1px solid {PRIMARY}; border-radius:9px;"
                f" padding:3px 10px;"
            )
        eh_durum_lbl.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        eh_durum_lbl.setMinimumHeight(22)
        eh_head.addWidget(eh_durum_lbl, 0, Qt.AlignmentFlag.AlignTop)
        eh.addLayout(eh_head)

        # Ehliyet bilgileri
        ehliyet_no = (self.kullanici.ehliyet_no
                      if self.kullanici else "—")
        eh_satir1 = QHBoxLayout()
        eh_satir1.addWidget(_lbl("Ehliyet No", size=10, color=MUTED))
        eh_satir1.addStretch()
        eh_satir1.addWidget(_lbl(ehliyet_no, bold=True, size=11))
        eh.addLayout(eh_satir1)

        eh_satir2 = QHBoxLayout()
        eh_satir2.addWidget(_lbl("Doğum Tarihi", size=10, color=MUTED))
        eh_satir2.addStretch()
        eh_satir2.addWidget(_lbl("01.01.1995", bold=True, size=11))
        eh.addLayout(eh_satir2)
        lay.addWidget(eh_kart)

        # ── Menü listesi ─────────────────────────────────────
        menu_kart = QFrame()
        menu_kart.setObjectName("MenuKart")
        menu_kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        menu_kart.setStyleSheet(
            f"QFrame#MenuKart {{ background:{CARD};"
            f" border:1px solid {BORDER_S}; border-radius:16px; }}"
            f"QFrame#MenuKart QLabel {{ background:transparent; border:none; }}"
        )
        mc = QVBoxLayout(menu_kart)
        mc.setContentsMargins(0, 0, 0, 0)
        mc.setSpacing(0)

        def menu_sat(ikon, baslik, on_click=None, badge=None, last=False):
            # QFrame container — QPushButton içinde layout sorunlu, bu temiz
            row = _ClickableRow(on_click)
            row.setCursor(Qt.CursorShape.PointingHandCursor)
            row.setFixedHeight(58)
            row.setObjectName("MenuRow")
            row.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
            row.setStyleSheet(
                f"QFrame#MenuRow {{ background:transparent; border:none;"
                f" border-bottom:{'1px solid '+BORDER_S if not last else 'none'}; }}"
                f"QFrame#MenuRow:hover {{ background:{CARD2}; }}"
            )
            rl = QHBoxLayout(row)
            rl.setContentsMargins(14, 0, 14, 0)
            rl.setSpacing(12)

            ic = QLabel(ikon)
            ic.setFixedSize(36, 36)
            ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ic.setFont(QFont("Segoe UI", 14))
            ic.setStyleSheet(
                f"background:{GLASS}; color:{PRIMARY};"
                f" border:none; border-radius:10px;"
            )
            rl.addWidget(ic)

            t = QLabel(baslik)
            t.setFont(QFont("Segoe UI", 12))
            t.setStyleSheet(f"color:{TEXT}; background:transparent; border:none;")
            rl.addWidget(t)
            rl.addStretch()

            if badge:
                b = QLabel(badge)
                b.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
                b.setStyleSheet(
                    f"background:{PRIMARY}; color:#0B0B0B;"
                    f" border:none; border-radius:9px;"
                    f" padding:2px 9px;"
                )
                b.setMinimumHeight(20)
                rl.addWidget(b, 0, Qt.AlignmentFlag.AlignVCenter)

            chev = QLabel("›")
            chev.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
            chev.setStyleSheet(f"color:{MUTED}; background:transparent; border:none;")
            chev.setFixedWidth(14)
            rl.addWidget(chev)

            mc.addWidget(row)

        menu_sat("🚗", "Sürüşlerim",     on_click=lambda: self.__sayfa_gec("kiralamam"))
        menu_sat("♥",  "Favorilerim",    on_click=lambda: self.__sayfa_gec("favoriler"))
        menu_sat("💳", "Ödemeler",       on_click=self.__odeme_yontemleri_ac)
        menu_sat("🎁", "Davet Et, Kazan", on_click=lambda: self._toast("Davet kodu kopyalandı!", kind="success"), badge="Yeni")
        menu_sat("?",  "Yardım & Destek", on_click=self.__destek_chatbot_ac)
        menu_sat("⚙",  "Ayarlar",         on_click=self.__telefon_guncelle_sheet, last=True)
        lay.addWidget(menu_kart)

        # ── Arkadaşını Davet Et promo kartı ─────────────────
        davet = QFrame()
        davet.setObjectName("DavetKart")
        davet.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        davet.setStyleSheet(
            f"QFrame#DavetKart {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 #1F1810, stop:1 #2A2010);"
            f" border:1px solid #3A2F1A; border-radius:18px; }}"
            f"QFrame#DavetKart QLabel {{ background:transparent; border:none; }}"
        )
        davet.setMinimumHeight(92)
        dh = QHBoxLayout(davet)
        dh.setContentsMargins(18, 14, 18, 14)
        dh.setSpacing(14)

        d_ico = QLabel("🚗")
        d_ico.setFixedSize(48, 48)
        d_ico.setAlignment(Qt.AlignmentFlag.AlignCenter)
        d_ico.setFont(QFont("Segoe UI", 20))
        d_ico.setStyleSheet(
            f"background:rgba(212,175,55,0.18); color:{PRIMARY};"
            f" border:none; border-radius:24px;"
        )
        dh.addWidget(d_ico)

        d_col = QVBoxLayout()
        d_col.setSpacing(2)
        d_t1 = QLabel("Arkadaşını Davet Et")
        d_t1.setFont(QFont("Segoe UI", 11))
        d_t1.setStyleSheet(f"color:{TEXT2}; background:transparent;")
        d_col.addWidget(d_t1)
        d_t2 = QLabel("50 TL kazan!")
        d_t2.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        d_t2.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        d_col.addWidget(d_t2)
        dh.addLayout(d_col, 1)

        gift = QLabel("🎁")
        gift.setFont(QFont("Segoe UI", 26))
        gift.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        dh.addWidget(gift)
        lay.addWidget(davet)

        # ── (Eski) Telefon güncelleme — gizli kalır, ayarlar
        # menüsünden çağrılır. Profil kartı inputu için
        # lazy-init'lenir ki __telefon_guncelle bozulmasın.
        if not hasattr(self, "_tel_input"):
            self._tel_input = QLineEdit(
                self.kullanici.telefon if self.kullanici else ""
            )
            self._tel_input.hide()

        lay.addStretch()

        # ── Oturum Kapat (en altta) ──────────────────────────
        cikis_btn = QPushButton("⎋   Oturum Kapat")
        cikis_btn.setMinimumHeight(48)
        cikis_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cikis_btn.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        cikis_btn.setStyleSheet(
            f"QPushButton {{ background:{CARD}; color:{DANGER};"
            f" border:1px solid #3A281C; border-radius:14px;"
            f" letter-spacing:1px; }}"
            f"QPushButton:hover {{ background:#1A1410;"
            f" border-color:{DANGER}; color:#E69060; }}"
            f"QPushButton:pressed {{ background:#241814; }}"
        )
        cikis_btn.clicked.connect(self.__cikis)
        lay.addWidget(cikis_btn)
        # Versiyon notu (küçük, opsiyonel premium dokunuş)
        ver_lbl = QLabel(".tik premium  ·  v1.0")
        ver_lbl.setFont(QFont("Segoe UI", 8))
        ver_lbl.setStyleSheet(f"color:{MUTED}; background:transparent;")
        ver_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(ver_lbl)

        scroll.setWidget(wrap)
        outer.addWidget(scroll)
        return page

    def __destek_chatbot_ac(self):
        """Profil > Yardım & Destek → chatbot dialog."""
        from ui.destek import DestekChatbotDialog
        dlg = DestekChatbotDialog(
            self.backend, self.hesap, self.kullanici, parent=self,
        )
        # Bot araç önerisinden Detay/Kirala emit edilirse parent panel'e yönlendir
        dlg.detay_istendi.connect(self.__arac_detay_ac_dogrudan)
        dlg.kirala_istendi.connect(self.__kiralamayi_ac)
        dlg.exec()

    def __odeme_yontemleri_ac(self):
        """Profil > Ödemeler → kayıtlı kart yönetimi."""
        from ui.odeme import OdemeYontemleriDialog
        dlg = OdemeYontemleriDialog(self.hesap.kullanici_id, parent=self)
        dlg.exec()

    def __cuzdan_yukle(self):
        """Cüzdan + butonu → bakiye yükleme dialog'u."""
        from ui.odeme import BakiyeYukleDialog
        dlg = BakiyeYukleDialog(
            self.hesap.kullanici_id,
            mevcut_bakiye=self._cuzdan_bakiye,
            parent=self,
        )
        if dlg.exec():
            yuklenen = dlg.yuklenen_tutar()
            if yuklenen > 0:
                self._cuzdan_bakiye += yuklenen
                if hasattr(self, "_cuzdan_val_lbl"):
                    self._cuzdan_val_lbl.setText(
                        f"{self._cuzdan_bakiye:,.2f} TL"
                    )
                self._toast(
                    f"+{yuklenen:,.2f} TL bakiyeye eklendi.",
                    kind="success", title="Bakiye Yüklendi",
                )

    def __telefon_guncelle_sheet(self):
        """Ayarlar tıklanınca açılan basit telefon güncelleme dialog'u."""
        from PyQt6.QtWidgets import QDialog
        dlg = QDialog(self)
        dlg.setWindowTitle("Ayarlar — Telefon Güncelle")
        dlg.setMinimumWidth(320)
        dlg.setStyleSheet(f"background:{CARD}; color:{TEXT};")
        dl = QVBoxLayout(dlg)
        dl.setContentsMargins(20, 18, 20, 18)
        dl.setSpacing(10)

        dl.addWidget(_lbl("Telefon Numarası", bold=True, size=12, color=TEXT))
        inp = QLineEdit(self.kullanici.telefon if self.kullanici else "")
        inp.setPlaceholderText("05XX XXX XX XX")
        inp.setFont(QFont("Segoe UI", 12))
        inp.setStyleSheet(
            f"QLineEdit {{ background:{GLASS}; color:{TEXT};"
            f" border:1px solid {BORDER_S}; border-radius:10px;"
            f" padding:8px 12px; }}"
            f"QLineEdit:focus {{ border-color:{PRIMARY}; }}"
        )
        dl.addWidget(inp)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        kaydet = _btn_primary("Kaydet", h=36)
        kaydet.clicked.connect(dlg.accept)
        iptal = _btn_ghost("Vazgeç", h=36)
        iptal.clicked.connect(dlg.reject)
        btn_row.addWidget(iptal)
        btn_row.addWidget(kaydet)
        dl.addLayout(btn_row)

        if dlg.exec() and self.kullanici:
            self._tel_input.setText(inp.text().strip())
            self.__telefon_guncelle()

    # ────────────────────────────────────────────────────────
    # KİRALAMA SAYFASI (Stack index 4)
    # ────────────────────────────────────────────────────────
    def __kiralamayi_ac(self, arac):
        # Önce kullanım şartları onayı
        if not getattr(self, "_sartlar_kabul_edildi", False):
            from ui.sartlar import KullanimSartlariDialog
            dlg = KullanimSartlariDialog(parent=self)
            if not dlg.exec():
                return
            self._sartlar_kabul_edildi = True
        self._kiralama_araci = arac
        self.__kiralama_sayfasi_doldur(arac)
        self.__sayfa_gec("kiralama")

    def __kiralama_sayfasi_olustur(self):
        from PyQt6.QtWidgets import QSlider
        page = QWidget()
        page.setStyleSheet(f"background:{BG};")

        outer = QVBoxLayout(page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Üst bar: geri + başlık
        top = QFrame()
        top.setFixedHeight(56)
        top.setStyleSheet(
            f"QFrame {{ background:{BG}; border-bottom:1px solid {BORDER_S}; }}"
        )
        tl = QHBoxLayout(top)
        tl.setContentsMargins(14, 8, 14, 8)
        tl.setSpacing(10)

        geri_btn = QPushButton("←")
        geri_btn.setFixedSize(38, 38)
        geri_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        geri_btn.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        geri_btn.setStyleSheet(
            f"QPushButton {{ background:{CARD}; color:{TEXT};"
            f" border:1px solid {BORDER}; border-radius:19px; }}"
            f"QPushButton:hover {{ border-color:{PRIMARY}; color:{PRIMARY}; }}"
        )
        geri_btn.clicked.connect(lambda: self.__sayfa_gec("araclar"))
        tl.addWidget(geri_btn)

        baslik = QLabel("Kiralamaya Başla")
        baslik.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        baslik.setStyleSheet(f"color:{TEXT}; background:transparent;")
        baslik.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tl.addWidget(baslik, 1)
        tl.addSpacing(38)  # geri butonu kadar dengeleme
        outer.addWidget(top)

        # Scroll içerik
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(_scroll_style())

        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")
        lay = QVBoxLayout(wrap)
        lay.setContentsMargins(18, 16, 18, 18)
        lay.setSpacing(14)

        # ── Araç kartı (üstte; doldur ile güncellenir) ──────
        self._kira_bilgi_kart = QFrame()
        self._kira_bilgi_kart.setObjectName("KiraBilgi")
        self._kira_bilgi_kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._kira_bilgi_kart.setStyleSheet(
            f"QFrame#KiraBilgi {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:18px; }}"
            f"QFrame#KiraBilgi QLabel {{ background:transparent; border:none; }}"
        )
        self._kira_bilgi_kart.setMinimumHeight(96)
        self._kira_bilgi_lay = QHBoxLayout(self._kira_bilgi_kart)
        self._kira_bilgi_lay.setContentsMargins(16, 14, 16, 14)
        self._kira_bilgi_lay.setSpacing(14)
        lay.addWidget(self._kira_bilgi_kart)

        # ── Kiralama Tipi: Segmented Button ─────────────────
        self._kira_tipi = "minute"  # state
        seg_wrap = QFrame()
        seg_wrap.setStyleSheet(
            f"QFrame {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:14px; }}"
        )
        seg_wrap.setFixedHeight(50)
        sw = QHBoxLayout(seg_wrap)
        sw.setContentsMargins(4, 4, 4, 4)
        sw.setSpacing(4)
        self._tip_minute_btn = QPushButton("⏱  Dakikalık")
        self._tip_daily_btn  = QPushButton("📅  Günlük")
        for b in (self._tip_minute_btn, self._tip_daily_btn):
            b.setFixedHeight(42)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            b.setCheckable(True)
        self._tip_minute_btn.clicked.connect(lambda: self.__kira_tipi_set("minute"))
        self._tip_daily_btn.clicked.connect(lambda: self.__kira_tipi_set("daily"))
        sw.addWidget(self._tip_minute_btn, 1)
        sw.addWidget(self._tip_daily_btn, 1)
        lay.addWidget(seg_wrap)
        self.__kira_tipi_stilleri()

        # ── Süre kartı (içerik tipe göre değişir) ───────────
        sure_kart = QFrame()
        sure_kart.setObjectName("SureKart")
        sure_kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        sure_kart.setStyleSheet(
            f"QFrame#SureKart {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:18px; }}"
            f"QFrame#SureKart QLabel {{ background:transparent; border:none; }}"
        )
        sk = QVBoxLayout(sure_kart)
        sk.setContentsMargins(18, 14, 18, 14)
        sk.setSpacing(10)

        # Üst etiket: "Süre" / "Gün Sayısı" + sağda büyük gold değer
        sure_head = QHBoxLayout()
        self._sure_kart_etiket = QLabel("Süre")
        self._sure_kart_etiket.setFont(QFont("Segoe UI", 10))
        self._sure_kart_etiket.setStyleSheet(f"color:{MUTED};")
        sure_head.addWidget(self._sure_kart_etiket)
        sure_head.addStretch()
        self._sure_text = QLabel("0 saat 45 dk")
        self._sure_text.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        self._sure_text.setStyleSheet(f"color:{TEXT};")
        sure_head.addWidget(self._sure_text)
        sk.addLayout(sure_head)

        # ── Dakikalık grup (slider) ────────────────────────
        self._minute_group = QFrame()
        self._minute_group.setStyleSheet("background:transparent; border:none;")
        mg = QVBoxLayout(self._minute_group)
        mg.setContentsMargins(0, 0, 0, 0)
        mg.setSpacing(6)

        self._kira_slider = QSlider(Qt.Orientation.Horizontal)
        self._kira_slider.setMinimum(15)
        self._kira_slider.setMaximum(1440)
        self._kira_slider.setSingleStep(15)
        self._kira_slider.setPageStep(60)
        self._kira_slider.setValue(45)
        self._kira_slider.setStyleSheet(
            f"QSlider::groove:horizontal {{ background:{GLASS};"
            f" height:6px; border-radius:3px; }}"
            f"QSlider::sub-page:horizontal {{"
            f" background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {GOLD_SOFT});"
            f" height:6px; border-radius:3px; }}"
            f"QSlider::handle:horizontal {{ background:{PRIMARY};"
            f" width:18px; height:18px; margin:-7px 0;"
            f" border:2px solid #0B0B0B; border-radius:9px; }}"
            f"QSlider::handle:horizontal:hover {{ background:{GOLD_SOFT}; }}"
        )
        self._kira_slider.valueChanged.connect(self.__kira_fiyat_guncelle)
        mg.addWidget(self._kira_slider)

        slot_row = QHBoxLayout()
        ds = QLabel("0 dk")
        ds.setFont(QFont("Segoe UI", 9))
        ds.setStyleSheet(f"color:{MUTED};")
        de = QLabel("24 saat")
        de.setFont(QFont("Segoe UI", 9))
        de.setStyleSheet(f"color:{MUTED};")
        slot_row.addWidget(ds); slot_row.addStretch(); slot_row.addWidget(de)
        mg.addLayout(slot_row)
        sk.addWidget(self._minute_group)

        # ── Günlük grup (gün sayısı: − sayı + ) ─────────────
        self._daily_group = QFrame()
        self._daily_group.setStyleSheet("background:transparent; border:none;")
        dg = QHBoxLayout(self._daily_group)
        dg.setContentsMargins(0, 0, 0, 0)
        dg.setSpacing(10)

        def step_btn(text):
            b = QPushButton(text)
            b.setFixedSize(44, 44)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
            b.setStyleSheet(
                f"QPushButton {{ background:{GLASS}; color:{PRIMARY};"
                f" border:1px solid {BORDER_S}; border-radius:14px; }}"
                f"QPushButton:hover {{ border-color:{PRIMARY};"
                f" background:{CARD2}; }}"
                f"QPushButton:disabled {{ color:{MUTED};"
                f" border-color:{BORDER_S}; }}"
            )
            return b

        self._gun_eksi = step_btn("−")
        self._gun_arti = step_btn("+")
        self._gun_lbl  = QLabel("1 gün")
        self._gun_lbl.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        self._gun_lbl.setStyleSheet(f"color:{TEXT};")
        self._gun_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._gun_eksi.clicked.connect(lambda: self.__gun_degistir(-1))
        self._gun_arti.clicked.connect(lambda: self.__gun_degistir(+1))
        self._kira_gun_sayisi = 1

        dg.addStretch()
        dg.addWidget(self._gun_eksi)
        dg.addSpacing(6)
        dg.addWidget(self._gun_lbl, 0, Qt.AlignmentFlag.AlignVCenter)
        dg.addSpacing(6)
        dg.addWidget(self._gun_arti)
        dg.addStretch()

        gun_alt_row = QHBoxLayout()
        gunluk_cap = QLabel("Min 1 gün")
        gunluk_cap.setFont(QFont("Segoe UI", 9))
        gunluk_cap.setStyleSheet(f"color:{MUTED};")
        gun_alt_row.addWidget(gunluk_cap)
        gun_alt_row.addStretch()
        gunluk_cap2 = QLabel("Max 30 gün")
        gunluk_cap2.setFont(QFont("Segoe UI", 9))
        gunluk_cap2.setStyleSheet(f"color:{MUTED};")
        gun_alt_row.addWidget(gunluk_cap2)

        # daily_group içine alt etiketleri ayrı bir vbox olarak ekle
        daily_outer = QFrame()
        daily_outer.setStyleSheet("background:transparent; border:none;")
        do = QVBoxLayout(daily_outer)
        do.setContentsMargins(0, 0, 0, 0)
        do.setSpacing(6)
        do.addWidget(self._daily_group)
        do.addLayout(gun_alt_row)
        sk.addWidget(daily_outer)
        self._daily_outer = daily_outer
        self._daily_outer.hide()

        lay.addWidget(sure_kart)

        # ── Tahmini Fiyat kartı ─────────────────────────────
        fiyat_kart = QFrame()
        fiyat_kart.setStyleSheet(
            f"QFrame {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:18px; }}"
        )
        fk = QVBoxLayout(fiyat_kart)
        fk.setContentsMargins(18, 14, 18, 14)
        fk.setSpacing(10)

        fk_head = QLabel("Tahmini Fiyat")
        fk_head.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        fk_head.setStyleSheet(f"color:{TEXT}; background:transparent;")
        fk.addWidget(fk_head)

        def f_satir(label_text, value_text, value_color=TEXT):
            r = QHBoxLayout()
            l = QLabel(label_text)
            l.setFont(QFont("Segoe UI", 10))
            l.setStyleSheet(f"color:{MUTED}; background:transparent; border:none;")
            v = QLabel(value_text)
            v.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            v.setStyleSheet(f"color:{value_color}; background:transparent; border:none;")
            r.addWidget(l); r.addStretch(); r.addWidget(v)
            return r, l, v

        r1, self._fyt_dk_unit_lbl,  self._fyt_dk_unit  = f_satir("Dakika Ücreti",       "—")
        fk.addLayout(r1)
        r2, self._fyt_dk_total_lbl, self._fyt_dk_total = f_satir("45 dk",                "—", PRIMARY)
        fk.addLayout(r2)
        r3, self._fyt_km_unit_lbl,  self._fyt_km_unit  = f_satir("Kilometre Ücreti (Tahmini)", "—")
        fk.addLayout(r3)
        r4, self._fyt_km_total_lbl, self._fyt_km_total = f_satir("Tahmini 10 km",        "—", PRIMARY)
        fk.addLayout(r4)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background:{BORDER_S}; border:none;")
        fk.addWidget(sep)

        toplam_row = QHBoxLayout()
        tl_lbl = QLabel("Tahmini Toplam")
        tl_lbl.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        tl_lbl.setStyleSheet(f"color:{TEXT}; background:transparent;")
        toplam_row.addWidget(tl_lbl)
        toplam_row.addStretch()
        self._fyt_toplam = QLabel("—")
        self._fyt_toplam.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        self._fyt_toplam.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        toplam_row.addWidget(self._fyt_toplam)
        fk.addLayout(toplam_row)

        kdv = QLabel("Fiyata KDV dahildir.")
        kdv.setFont(QFont("Segoe UI", 9))
        kdv.setStyleSheet(f"color:{MUTED}; background:transparent;")
        kdv.setAlignment(Qt.AlignmentFlag.AlignCenter)
        fk.addWidget(kdv)
        lay.addWidget(fiyat_kart)

        # ── Onayla butonu (full-width) ──────────────────────
        self._kira_onayla_btn = QPushButton()
        self._kira_onayla_btn.setFixedHeight(60)
        self._kira_onayla_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._kira_onayla_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        self._kira_onayla_btn.setStyleSheet(
            f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
            f" border:none; border-radius:14px; padding:0 22px;"
            f" text-align:left; padding-left:22px; }}"
            f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
            f"QPushButton:disabled {{ background:{CARD2}; color:{MUTED}; }}"
        )
        self._kira_onayla_btn.clicked.connect(self.__kiralama_onayla)
        lay.addWidget(self._kira_onayla_btn)

        vazgec_btn = QPushButton("Vazgeç")
        vazgec_btn.setFixedHeight(36)
        vazgec_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        vazgec_btn.setFont(QFont("Segoe UI", 10))
        vazgec_btn.setStyleSheet(
            f"QPushButton {{ background:transparent; color:{MUTED};"
            f" border:none; }}"
            f"QPushButton:hover {{ color:{TEXT}; }}"
        )
        vazgec_btn.clicked.connect(lambda: self.__sayfa_gec("araclar"))
        lay.addWidget(vazgec_btn)

        lay.addStretch()
        scroll.setWidget(wrap)
        outer.addWidget(scroll, 1)

        # Hidden datetime kontrolü — backend.fiyat_on_izle başlangıç/bitiş ister
        self._kira_bas_dt = QDateTimeEdit(QDateTime.currentDateTime())
        self._kira_bit_dt = QDateTimeEdit(QDateTime.currentDateTime().addSecs(45 * 60))
        self._kira_bas_dt.hide()
        self._kira_bit_dt.hide()
        return page

    def __kiralama_sayfasi_doldur(self, arac):
        # Üstteki araç kartını yenile
        while self._kira_bilgi_lay.count():
            item = self._kira_bilgi_lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        sinif = (arac.sinif or "standart").lower()
        sinif_renk = SINIF_RENK.get(sinif, PRIMARY)

        # Sol: küçük araç görseli
        gorsel_lbl = QLabel()
        gorsel_lbl.setFixedSize(96, 70)
        gorsel_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        gorsel_lbl.setStyleSheet(
            f"background:{GLASS}; border:1px solid {BORDER_S}; border-radius:10px;"
        )
        path = gorsel_bul(arac)
        if path:
            px = QPixmap(path).scaled(
                94, 68,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            gorsel_lbl.setPixmap(px)
        else:
            gorsel_lbl.setText("🚗")
            gorsel_lbl.setFont(QFont("Segoe UI", 22))
            gorsel_lbl.setStyleSheet(
                f"background:{GLASS}; border:1px solid {BORDER_S}; border-radius:10px;"
                f" color:{PRIMARY};"
            )
        self._kira_bilgi_lay.addWidget(gorsel_lbl)

        # Orta: marka + km
        ortcol = QVBoxLayout()
        ortcol.setSpacing(4)
        ad_lbl = QLabel(f"{arac.marka} {arac.model}")
        ad_lbl.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        ad_lbl.setStyleSheet(f"color:{TEXT}; background:transparent;")
        ortcol.addWidget(ad_lbl)
        km_lbl = QLabel(f"{arac.arac_id} • {arac.kilometre:,} km")
        km_lbl.setFont(QFont("Segoe UI", 10))
        km_lbl.setStyleSheet(f"color:{MUTED}; background:transparent;")
        ortcol.addWidget(km_lbl)
        self._kira_bilgi_lay.addLayout(ortcol, 1)

        # Sağ: sınıf rozeti
        if sinif == "vip":
            sinif_lbl = QLabel(f"  {sinif.upper()}  ")
            sinif_lbl.setStyleSheet(
                f"background:#000; color:{PRIMARY};"
                f" border:1px solid {PRIMARY}; border-radius:8px;"
                f" padding:2px 8px; letter-spacing:1px;"
            )
        else:
            sinif_lbl = QLabel(f"  {sinif.upper()}  ")
            sinif_lbl.setStyleSheet(
                f"background:{sinif_renk}; color:#0B0B0B;"
                f" border-radius:8px; padding:2px 8px; letter-spacing:1px;"
            )
        sinif_lbl.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        sinif_lbl.setFixedHeight(22)
        self._kira_bilgi_lay.addWidget(sinif_lbl, 0, Qt.AlignmentFlag.AlignTop)

        # Baseline durum: dakikalık 45 dk + günlük 1 gün
        self._kira_slider.setValue(45)
        self._kira_gun_sayisi = 1
        if hasattr(self, "_gun_lbl"):
            self._gun_lbl.setText("1 gün")
            self._gun_eksi.setEnabled(False)
            self._gun_arti.setEnabled(True)
        # Tip default: minute
        self.__kira_tipi_set("minute")

    # ── Kiralama Tipi yardımcıları ──────────────────────────
    def __kira_tipi_stilleri(self):
        if not hasattr(self, "_tip_minute_btn"):
            return
        for btn, key in (
            (self._tip_minute_btn, "minute"),
            (self._tip_daily_btn,  "daily"),
        ):
            aktif = (self._kira_tipi == key)
            btn.setChecked(aktif)
            if aktif:
                btn.setStyleSheet(
                    f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
                    f" border:none; border-radius:11px; padding:0 14px; }}"
                    f"QPushButton:hover {{ background:{GOLD_SOFT}; }}"
                )
            else:
                btn.setStyleSheet(
                    f"QPushButton {{ background:transparent; color:{MUTED};"
                    f" border:none; border-radius:11px; padding:0 14px; }}"
                    f"QPushButton:hover {{ color:{TEXT}; }}"
                )

    def __kira_tipi_set(self, tip: str):
        if tip not in ("minute", "daily"):
            tip = "minute"
        self._kira_tipi = tip
        self.__kira_tipi_stilleri()
        # Süre kartı içeriğini değiştir
        if tip == "minute":
            self._minute_group.show()
            self._daily_outer.hide()
            self._sure_kart_etiket.setText("Süre")
        else:
            self._minute_group.hide()
            self._daily_outer.show()
            self._sure_kart_etiket.setText("Gün Sayısı")
        # Fiyatlandırma kartı satırlarını yeniden bağla
        self.__fiyat_satirlarini_yenile_layout()
        self.__kira_fiyat_guncelle()

    def __gun_degistir(self, delta: int):
        yeni = max(1, min(30, self._kira_gun_sayisi + delta))
        self._kira_gun_sayisi = yeni
        self._gun_eksi.setEnabled(yeni > 1)
        self._gun_arti.setEnabled(yeni < 30)
        self._gun_lbl.setText(f"{yeni} gün")
        self.__kira_fiyat_guncelle()

    def __fiyat_satirlarini_yenile_layout(self):
        """Tipe göre fiyat satır etiketlerini güncelle."""
        if not hasattr(self, "_fyt_dk_unit"):
            return
        # Etiketleri tipe göre değiştirmek için satırları yeniden çiz
        # _fyt_* QLabel'lar zaten value tarafı; label tarafı dinamik değil → __kira_fiyat_guncelle'de
        # textleri zaten değiştiriyoruz. Burada özel işleme gerek yok.

    def __kira_fiyat_guncelle(self):
        if not self._kiralama_araci or not hasattr(self, "_kira_slider"):
            return
        from pricing import (
            fiyat_hesapla_dakikalik, fiyat_hesapla_gunluk,
        )

        arac = self._kiralama_araci
        sinif = (arac.sinif or "standart").lower()
        tip = getattr(self, "_kira_tipi", "minute")

        if tip == "daily":
            # Günlük modu — sabit hesap
            gun = max(1, int(getattr(self, "_kira_gun_sayisi", 1)))
            self._sure_text.setText(f"{gun} gün")
            sonuc = fiyat_hesapla_gunluk(sinif, gun)
            gunluk_unit = sonuc["gunluk_fiyat"]
            toplam = sonuc["toplam_fiyat"]

            # Fiyat satırları
            self._fyt_dk_unit_lbl.setText("Günlük Ücret")
            self._fyt_dk_unit.setText(f"{gunluk_unit:,.2f} TL/gün")
            self._fyt_dk_total_lbl.setText(f"{gun} gün")
            self._fyt_dk_total.setText(f"{toplam:,.2f} TL")
            self._fyt_km_unit_lbl.setText("Kilometre Ücreti")
            self._fyt_km_unit.setText("Sınırsız")
            self._fyt_km_total_lbl.setText("Tahmini km")
            self._fyt_km_total.setText("—")

            self._fyt_toplam.setText(f"{toplam:,.2f} TL")
            self._kira_onayla_btn.setText(
                f"  Erdem Hocaya Hediye Et        {toplam:,.2f} TL"
            )
            self._kira_onayla_btn.setEnabled(True)
            return

        # Dakikalık modu (mevcut akış)
        sure_dk = self._kira_slider.value()
        saat = sure_dk // 60
        kalan_dk = sure_dk % 60
        self._sure_text.setText(f"{saat} saat {kalan_dk} dk")

        # Datetime sync (legacy)
        now = QDateTime.currentDateTime()
        bit = now.addSecs(int(sure_dk * 60))
        self._kira_bas_dt.setDateTime(now)
        self._kira_bit_dt.setDateTime(bit)

        # Tahmini km — 30 km/h baz alınarak
        tahmin_km = max(1, int(round(sure_dk * 0.5)))
        sonuc = fiyat_hesapla_dakikalik(sinif, sure_dk, tahmin_km)

        dk_f = sonuc["dk_fiyat"]
        km_f = sonuc["km_fiyat"]
        sure_uc = sonuc["sure_ucreti"]
        km_uc   = sonuc["km_ucreti"]
        toplam  = sonuc["toplam_fiyat"]

        self._fyt_dk_unit_lbl.setText("Dakika Ücreti")
        self._fyt_dk_unit.setText(f"{dk_f:.2f} TL/dk")
        self._fyt_dk_total_lbl.setText(f"{sure_dk} dk")
        self._fyt_dk_total.setText(f"{sure_uc:,.2f} TL")
        self._fyt_km_unit_lbl.setText("Kilometre Ücreti (Tahmini)")
        self._fyt_km_unit.setText(f"+{km_f:.2f} TL/km")
        self._fyt_km_total_lbl.setText(f"Tahmini {tahmin_km} km")
        self._fyt_km_total.setText(f"{km_uc:,.2f} TL")

        self._fyt_toplam.setText(f"{toplam:,.2f} TL")
        self._kira_onayla_btn.setText(
            f"  Erdem Hocaya Hediye Et        {toplam:,.2f} TL"
        )
        self._kira_onayla_btn.setEnabled(sure_dk >= 15)

    def __kiralama_onayla(self):
        arac = self._kiralama_araci
        if not arac:
            return
        tip = getattr(self, "_kira_tipi", "minute")
        gun_sayisi = int(getattr(self, "_kira_gun_sayisi", 0)) if tip == "daily" else 0

        # Dakikalık modda VIP minimum 3 saat kontrolü
        if tip == "minute":
            sure_dk = self._kira_slider.value()
            if arac.sinif == "vip" and sure_dk < 180:
                self._toast(
                    f"VIP araçlar için minimum 3 saat gereklidir. "
                    f"Seçilen süre: {sure_dk} dk.",
                    kind="warning", title="VIP Minimum Süre"
                )
                return

        ok, bilgi = self.backend.kiralama_baslat(
            arac.arac_id, self.hesap.kullanici_id,
            rental_type=tip, gun_sayisi=gun_sayisi
        )
        if ok:
            tip_text = ("Günlük" if tip == "daily" else "Dakikalık")
            self._toast(
                f"{bilgi['arac']} · {tip_text} kiralama başlatıldı.",
                kind="success", title="Kiralama Başlatıldı",
                duration=4000
            )
            self._kiralama_araci = None
            self.__kart_grid_yenile()
            self.__kiralama_tablosu_doldur()
            # Aktif Sürüş ekranını aç (rental_type ile)
            self.__aktif_surus_baslat(
                arac, bilgi.get("baslangic"),
                rental_type=tip, gun_sayisi=gun_sayisi
            )
        else:
            self._toast(str(bilgi), kind="error", title="Kiralama Başarısız")

    # ════════════════════════════════════════════════════════
    # AKTİF SÜRÜŞ EKRANI
    # ════════════════════════════════════════════════════════
    def __aktif_surus_sayfasi_olustur(self):
        """Aktif sürüş sayfasının skeleton'ı — doldur ile araç bilgileri yazılır."""
        page = QWidget()
        page.setStyleSheet(f"background:{BG};")
        outer = QVBoxLayout(page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Üst bar: "Aktif Sürüş" başlığı + canlı timer rozeti
        top = QFrame()
        top.setFixedHeight(56)
        top.setStyleSheet(
            f"QFrame {{ background:{SIDEBAR}; border-bottom:1px solid {BORDER_S}; }}"
            f"QFrame QLabel {{ background:transparent; border:none; }}"
        )
        tl = QHBoxLayout(top)
        tl.setContentsMargins(16, 8, 16, 8)
        tl.setSpacing(10)

        live_dot = QLabel("●")
        live_dot.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        live_dot.setStyleSheet(f"color:{PRIMARY};")
        tl.addWidget(live_dot)

        baslik = QLabel("Aktif Sürüş")
        baslik.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        baslik.setStyleSheet(f"color:{TEXT};")
        tl.addWidget(baslik)
        tl.addStretch()

        self._as_top_timer = QLabel("00:00:00")
        self._as_top_timer.setFont(QFont("Consolas", 13, QFont.Weight.Bold))
        self._as_top_timer.setStyleSheet(
            f"color:#0B0B0B; background:{PRIMARY};"
            f" border-radius:11px; padding:4px 12px; letter-spacing:1px;"
        )
        self._as_top_timer.setMinimumHeight(28)
        tl.addWidget(self._as_top_timer)
        outer.addWidget(top)

        # Scroll içerik
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(_scroll_style())

        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")
        lay = QVBoxLayout(wrap)
        lay.setContentsMargins(16, 16, 16, 18)
        lay.setSpacing(12)

        # ── 1. Araç kartı (üst) ─────────────────────────────
        self._as_arac_kart = QFrame()
        self._as_arac_kart.setObjectName("ASArac")
        self._as_arac_kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._as_arac_kart.setStyleSheet(
            f"QFrame#ASArac {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            f"stop:0 {CARD2}, stop:1 {CARD});"
            f" border:1px solid {BORDER_S}; border-radius:18px; }}"
            f"QFrame#ASArac QLabel {{ background:transparent; border:none; }}"
        )
        ash = QGraphicsDropShadowEffect(self._as_arac_kart)
        ash.setOffset(0, 6); ash.setBlurRadius(22); ash.setColor(QColor(0, 0, 0, 140))
        self._as_arac_kart.setGraphicsEffect(ash)
        self._as_arac_lay = QVBoxLayout(self._as_arac_kart)
        self._as_arac_lay.setContentsMargins(16, 14, 16, 14)
        self._as_arac_lay.setSpacing(10)
        lay.addWidget(self._as_arac_kart)

        # ── 2. Canlı sayaç + Toplam Ücret ───────────────────
        live_kart = QFrame()
        live_kart.setObjectName("ASLive")
        live_kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        live_kart.setStyleSheet(
            f"QFrame#ASLive {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:18px; }}"
            f"QFrame#ASLive QLabel {{ background:transparent; border:none; }}"
        )
        lk = QVBoxLayout(live_kart)
        lk.setContentsMargins(20, 16, 20, 16)
        lk.setSpacing(6)

        cap = QLabel("Geçen Süre")
        cap.setFont(QFont("Segoe UI", 10))
        cap.setStyleSheet(f"color:{MUTED};")
        cap.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lk.addWidget(cap)

        self._as_big_timer = QLabel("00:00:00")
        self._as_big_timer.setFont(QFont("Consolas", 36, QFont.Weight.Bold))
        self._as_big_timer.setStyleSheet(f"color:{TEXT};")
        self._as_big_timer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lk.addWidget(self._as_big_timer)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background:{BORDER_S}; border:none;")
        lk.addWidget(sep)

        cap2 = QLabel("Toplam Ücret")
        cap2.setFont(QFont("Segoe UI", 10))
        cap2.setStyleSheet(f"color:{MUTED};")
        cap2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lk.addWidget(cap2)

        self._as_total = QLabel("0,00 TL")
        self._as_total.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        self._as_total.setStyleSheet(f"color:{PRIMARY};")
        self._as_total.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lk.addWidget(self._as_total)

        self._as_dk_unit = QLabel("0,00 TL/dk")
        self._as_dk_unit.setFont(QFont("Segoe UI", 10))
        self._as_dk_unit.setStyleSheet(f"color:{MUTED};")
        self._as_dk_unit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lk.addWidget(self._as_dk_unit)
        lay.addWidget(live_kart)

        # ── 3. Yakıt/Batarya ─────────────────────────────────
        yakit_kart = QFrame()
        yakit_kart.setObjectName("ASYakit")
        yakit_kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        yakit_kart.setStyleSheet(
            f"QFrame#ASYakit {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:16px; }}"
            f"QFrame#ASYakit QLabel {{ background:transparent; border:none; }}"
        )
        yk = QVBoxLayout(yakit_kart)
        yk.setContentsMargins(16, 14, 16, 14)
        yk.setSpacing(8)

        y_head = QHBoxLayout()
        self._as_yakit_etiket = QLabel("⛽  Yakıt")
        self._as_yakit_etiket.setFont(QFont("Segoe UI", 10))
        self._as_yakit_etiket.setStyleSheet(f"color:{TEXT2};")
        y_head.addWidget(self._as_yakit_etiket)
        y_head.addStretch()
        self._as_yakit_pct = QLabel("%78")
        self._as_yakit_pct.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        self._as_yakit_pct.setStyleSheet(f"color:{PRIMARY};")
        y_head.addWidget(self._as_yakit_pct)
        yk.addLayout(y_head)

        # Custom progress bar
        prog_back = QFrame()
        prog_back.setFixedHeight(8)
        prog_back.setStyleSheet(
            f"QFrame {{ background:{GLASS}; border:none; border-radius:4px; }}"
        )
        pb_lay = QHBoxLayout(prog_back)
        pb_lay.setContentsMargins(0, 0, 0, 0)
        pb_lay.setSpacing(0)
        self._as_yakit_fill = QFrame()
        self._as_yakit_fill.setStyleSheet(
            f"QFrame {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {GOLD_SOFT});"
            f" border:none; border-radius:4px; }}"
        )
        # parent QFrame'in absolute child'ı yerine layout ile genişlik vereceğiz
        prog_outer = QHBoxLayout()
        prog_outer.setContentsMargins(0, 0, 0, 0)
        prog_outer.setSpacing(0)
        self._as_yakit_back = prog_back
        self._as_yakit_fill.setParent(prog_back)
        self._as_yakit_fill.setGeometry(0, 0, 200, 8)
        yk.addWidget(prog_back)

        self._as_yakit_durum = QLabel("Tam dolu")
        self._as_yakit_durum.setFont(QFont("Segoe UI", 9))
        self._as_yakit_durum.setStyleSheet(f"color:{MUTED};")
        yk.addWidget(self._as_yakit_durum)
        lay.addWidget(yakit_kart)

        # ── 4. Sürüş Skoru ──────────────────────────────────
        skor_kart = QFrame()
        skor_kart.setObjectName("ASSkor")
        skor_kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        skor_kart.setStyleSheet(
            f"QFrame#ASSkor {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:16px; }}"
            f"QFrame#ASSkor QLabel {{ background:transparent; border:none; }}"
        )
        sk_lay = QVBoxLayout(skor_kart)
        sk_lay.setContentsMargins(16, 14, 16, 14)
        sk_lay.setSpacing(10)

        sk_head = QLabel("Sürüş Skoru")
        sk_head.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        sk_head.setStyleSheet(f"color:{TEXT};")
        sk_lay.addWidget(sk_head)

        # 92/100 büyük gold
        big_score_row = QHBoxLayout()
        bs_num = QLabel("92")
        bs_num.setFont(QFont("Segoe UI", 36, QFont.Weight.Bold))
        bs_num.setStyleSheet(f"color:{PRIMARY};")
        big_score_row.addWidget(bs_num)
        bs_max = QLabel("/ 100")
        bs_max.setFont(QFont("Segoe UI", 13))
        bs_max.setStyleSheet(f"color:{MUTED};")
        bs_max.setAlignment(Qt.AlignmentFlag.AlignBottom)
        big_score_row.addWidget(bs_max)
        big_score_row.addStretch()
        guv_lbl = QLabel("Güvenli Sürüş")
        guv_lbl.setFont(QFont("Segoe UI", 10))
        guv_lbl.setStyleSheet(f"color:{TEXT2};")
        big_score_row.addWidget(guv_lbl, 0, Qt.AlignmentFlag.AlignBottom)
        sk_lay.addLayout(big_score_row)

        # 2 mini skor
        mini_row = QHBoxLayout()
        mini_row.setSpacing(8)

        def mini_skor(val, label):
            f = QFrame()
            f.setObjectName("MiniSk")
            f.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
            f.setStyleSheet(
                f"QFrame#MiniSk {{ background:{GLASS}; border:1px solid {BORDER_S};"
                f" border-radius:11px; }}"
                f"QFrame#MiniSk QLabel {{ background:transparent; border:none; }}"
            )
            v = QVBoxLayout(f)
            v.setContentsMargins(12, 10, 12, 10)
            v.setSpacing(2)
            n = QLabel(val)
            n.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
            n.setStyleSheet(f"color:{TEXT};")
            v.addWidget(n)
            l = QLabel(label)
            l.setFont(QFont("Segoe UI", 9))
            l.setStyleSheet(f"color:{MUTED};")
            l.setWordWrap(True)
            v.addWidget(l)
            return f

        mini_row.addWidget(mini_skor("1", "Ani Hızlanma"), 1)
        mini_row.addWidget(mini_skor("42 km/h", "Ortalama Hız"), 1)
        sk_lay.addLayout(mini_row)
        lay.addWidget(skor_kart)

        # ── 5. Mini Harita preview ──────────────────────────
        mh_kart = QFrame()
        mh_kart.setObjectName("ASMH")
        mh_kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        mh_kart.setFixedHeight(150)
        mh_kart.setStyleSheet(
            f"QFrame#ASMH {{ background:"
            f" qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            f"stop:0 #0F0F0F, stop:0.5 #161616, stop:1 #0F0F0F);"
            f" border:1px solid {BORDER_S}; border-radius:16px; }}"
            f"QFrame#ASMH QLabel {{ background:transparent; border:none; }}"
        )
        mh_overlay = QFrame(mh_kart)
        mh_overlay.setStyleSheet(f"background:transparent; border:none;")
        mh_overlay.setGeometry(0, 0, 400, 150)

        # "Grid" görünümü için ince gold çizgi rozeti + araç pini
        mh_grid = QLabel(mh_kart)
        mh_grid.setStyleSheet(
            f"background:transparent; border:none;"
            f" color:rgba(212,175,55,0.06);"
        )
        # Pin
        pin = QLabel("◉", mh_kart)
        pin.setFont(QFont("Segoe UI", 20))
        pin.setStyleSheet(f"color:{PRIMARY}; background:transparent; border:none;")
        pin.adjustSize()
        pin.move(160, 60)
        # Konum nokta
        usr = QLabel("●", mh_kart)
        usr.setFont(QFont("Segoe UI", 12))
        usr.setStyleSheet(f"color:{TEXT}; background:transparent; border:none;")
        usr.adjustSize()
        usr.move(120, 90)

        mh_layout = QHBoxLayout(mh_kart)
        mh_layout.setContentsMargins(14, 0, 14, 14)
        mh_layout.addStretch()
        mh_btn = QPushButton("Haritada Aç  →")
        mh_btn.setFixedHeight(32)
        mh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        mh_btn.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        mh_btn.setStyleSheet(
            f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
            f" border:none; border-radius:11px; padding:0 14px; }}"
            f"QPushButton:hover {{ background:{GOLD_SOFT}; }}"
        )
        mh_btn.clicked.connect(self.__as_haritada_ac)
        mh_layout.addWidget(mh_btn, 0, Qt.AlignmentFlag.AlignBottom)
        lay.addWidget(mh_kart)

        # ── 6. Araç Kontrolleri ─────────────────────────────
        kontrol_kart = QFrame()
        kontrol_kart.setObjectName("ASKon")
        kontrol_kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        kontrol_kart.setStyleSheet(
            f"QFrame#ASKon {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:16px; }}"
            f"QFrame#ASKon QLabel {{ background:transparent; border:none; }}"
        )
        kn = QVBoxLayout(kontrol_kart)
        kn.setContentsMargins(16, 14, 16, 14)
        kn.setSpacing(10)
        kn.addWidget(_lbl("Araç Kontrolleri", bold=True, size=11, color=TEXT))

        def k_btn(ikon, etiket, on_click):
            b = QPushButton(f"{ikon}\n{etiket}")
            b.setFixedHeight(64)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFont(QFont("Segoe UI", 9))
            b.setStyleSheet(
                f"QPushButton {{ background:{GLASS}; color:{TEXT};"
                f" border:1px solid {BORDER_S}; border-radius:12px; padding:6px; }}"
                f"QPushButton:hover {{ background:{CARD2}; color:{PRIMARY};"
                f" border-color:{PRIMARY}; }}"
            )
            b.clicked.connect(on_click)
            return b

        # 2x2 grid
        k_grid = QGridLayout()
        k_grid.setSpacing(8)
        self._as_kilit_btn = k_btn("🔒", "Kapıları Kilitle", self.__as_kilit_toggle)
        k_grid.addWidget(self._as_kilit_btn,                                      0, 0)
        k_grid.addWidget(k_btn("📢", "Korna",         lambda: self._toast("Korna sinyali gönderildi", kind="info")), 0, 1)
        k_grid.addWidget(k_btn("💡", "Farları Yak",    lambda: self._toast("Farlar açıldı", kind="info")),         1, 0)
        k_grid.addWidget(k_btn("📍", "Konum Paylaş",   lambda: self._toast("Konum paylaşıldı", kind="success")),    1, 1)
        kn.addLayout(k_grid)

        # Hasar bildir butonu — kontrol kartının altında full-width
        kn.addSpacing(4)
        hasar_btn = QPushButton("⚠  Hasar Bildir")
        hasar_btn.setFixedHeight(40)
        hasar_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        hasar_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        hasar_btn.setStyleSheet(
            f"QPushButton {{ background:transparent; color:{PRIMARY};"
            f" border:1.5px solid {PRIMARY}; border-radius:11px; padding:0 16px; }}"
            f"QPushButton:hover {{ background:{CARD2}; color:{GOLD_SOFT};"
            f" border-color:{GOLD_SOFT}; }}"
        )
        hasar_btn.clicked.connect(self.__as_hasar_bildir)
        kn.addWidget(hasar_btn)
        lay.addWidget(kontrol_kart)

        # ── 7. Özet kartlar (geçen süre / toplam / km / başl. / kalan) ──
        ozet_kart = QFrame()
        ozet_kart.setObjectName("ASOzet")
        ozet_kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        ozet_kart.setStyleSheet(
            f"QFrame#ASOzet {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:16px; }}"
            f"QFrame#ASOzet QLabel {{ background:transparent; border:none; }}"
        )
        oz = QVBoxLayout(ozet_kart)
        oz.setContentsMargins(16, 14, 16, 14)
        oz.setSpacing(10)
        oz.addWidget(_lbl("Sürüş Özeti", bold=True, size=11, color=TEXT))

        def oz_satir(label, ref):
            r = QHBoxLayout()
            l = QLabel(label)
            l.setFont(QFont("Segoe UI", 10))
            l.setStyleSheet(f"color:{MUTED};")
            v = QLabel("—")
            v.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            v.setStyleSheet(f"color:{TEXT};")
            setattr(self, ref, v)
            r.addWidget(l); r.addStretch(); r.addWidget(v)
            return r

        oz.addLayout(oz_satir("Başlangıç Saati", "_as_baslangic_lbl"))
        oz.addLayout(oz_satir("Geçen Süre",       "_as_gecen_lbl"))
        oz.addLayout(oz_satir("Tahmini Mesafe",   "_as_km_lbl"))
        oz.addLayout(oz_satir("Konum",            "_as_konum_lbl"))
        lay.addWidget(ozet_kart)

        # ── 8. Alt butonlar ─────────────────────────────────
        # Detay + Haritada Gör (yan yana)
        alt_row = QHBoxLayout()
        alt_row.setSpacing(8)
        det_btn = QPushButton("Araç Detay")
        det_btn.setFixedHeight(42)
        det_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        det_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        det_btn.setStyleSheet(
            f"QPushButton {{ background:transparent; color:{PRIMARY};"
            f" border:1.5px solid {PRIMARY}; border-radius:11px; padding:0 14px; }}"
            f"QPushButton:hover {{ background:{CARD2}; color:{GOLD_SOFT}; }}"
        )
        det_btn.clicked.connect(self.__as_detay_ac)
        alt_row.addWidget(det_btn, 1)

        har_btn = QPushButton("📍  Haritada Gör")
        har_btn.setFixedHeight(42)
        har_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        har_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        har_btn.setStyleSheet(
            f"QPushButton {{ background:{GLASS}; color:{TEXT};"
            f" border:1px solid {BORDER}; border-radius:11px; padding:0 14px; }}"
            f"QPushButton:hover {{ background:{CARD2}; border-color:{PRIMARY};"
            f" color:{PRIMARY}; }}"
        )
        har_btn.clicked.connect(self.__as_haritada_ac)
        alt_row.addWidget(har_btn, 1)
        lay.addLayout(alt_row)

        # Bitir butonu — büyük gold full-width
        bitir_btn = QPushButton("Kiralamayı Bitir   →")
        bitir_btn.setFixedHeight(58)
        bitir_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        bitir_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        bitir_btn.setStyleSheet(
            f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
            f" border:none; border-radius:14px; padding:0 22px; }}"
            f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
        )
        bitir_btn.clicked.connect(self.__as_bitir)
        lay.addWidget(bitir_btn)

        scroll.setWidget(wrap)
        outer.addWidget(scroll, 1)
        return page

    def __aktif_surus_baslat(self, arac, baslangic_str,
                             rental_type="minute", gun_sayisi=0):
        """Yeni bir kiralama başladığında çağrılır."""
        from datetime import datetime
        try:
            self._as_baslangic_dt = datetime.strptime(
                baslangic_str, "%Y-%m-%d %H:%M:%S"
            )
        except Exception:
            self._as_baslangic_dt = datetime.now()
        self._as_arac = arac
        self._as_kilit = False
        self._as_rental_type = rental_type or "minute"
        self._as_gun_sayisi  = max(1, int(gun_sayisi)) if rental_type == "daily" else 0
        self.__as_arac_kart_doldur(arac)
        self._as_baslangic_lbl.setText(self._as_baslangic_dt.strftime("%H:%M"))
        self._as_konum_lbl.setText("İstanbul")

        # Yakıt/batarya — sınıfa göre demo
        sinif = (arac.sinif or "standart").lower()
        if sinif == "vip":
            pct, label, durum = 92, "%92", "Tam dolu"
        elif sinif == "premium":
            pct, label, durum = 78, "%78", "Tam dolu"
        elif sinif == "standart":
            pct, label, durum = 64, "%64", "Yeterli"
        else:
            pct, label, durum = 45, "%45", "Düşük"
        is_elektrik = (arac.yakit or "").lower() in ("elektrik", "hibrit")
        self._as_yakit_etiket.setText(("🔋  Batarya" if is_elektrik else "⛽  Yakıt"))
        self._as_yakit_pct.setText(label)
        self._as_yakit_durum.setText(durum)
        # Progress fill genişliğini geometry ile ayarla
        self._as_yakit_pct_value = pct

        # Timer
        if not hasattr(self, "_as_timer"):
            from PyQt6.QtCore import QTimer
            self._as_timer = QTimer(self)
            self._as_timer.timeout.connect(self.__aktif_surus_tick)
        self.__aktif_surus_tick()
        self._as_timer.start(1000)
        self.__sayfa_gec("aktif_surus")
        # Yakıt fill konumlama (sayfa render edildikten sonra)
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(50, self.__as_yakit_progress_uygula)

    def __as_arac_kart_doldur(self, arac):
        # Önce eski içeriği temizle
        while self._as_arac_lay.count():
            it = self._as_arac_lay.takeAt(0)
            if it.widget():
                it.widget().deleteLater()

        # Üst row: küçük görsel + marka/model + sınıf rozeti + Sürüş Aktif rozet
        top = QHBoxLayout()
        top.setSpacing(12)

        gorsel_lbl = QLabel()
        gorsel_lbl.setFixedSize(96, 70)
        gorsel_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        gorsel_lbl.setStyleSheet(
            f"background:{GLASS}; border:1px solid {BORDER_S}; border-radius:11px;"
        )
        path = gorsel_bul(arac)
        if path:
            px = QPixmap(path).scaled(
                94, 68,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            gorsel_lbl.setPixmap(px)
        else:
            gorsel_lbl.setText("🚗")
            gorsel_lbl.setFont(QFont("Segoe UI", 26))
            gorsel_lbl.setStyleSheet(
                f"background:{GLASS}; border:1px solid {BORDER_S}; border-radius:11px;"
                f" color:{PRIMARY};"
            )
        top.addWidget(gorsel_lbl)

        info = QVBoxLayout()
        info.setSpacing(4)

        head = QHBoxLayout()
        sinif = (arac.sinif or "standart").lower()
        sinif_renk = SINIF_RENK.get(sinif, PRIMARY)
        if sinif == "vip":
            sinif_lbl = QLabel(f"  {sinif.upper()}  ")
            sinif_lbl.setStyleSheet(
                f"background:#000; color:{PRIMARY};"
                f" border:1px solid {PRIMARY}; border-radius:8px;"
                f" padding:2px 8px; letter-spacing:1px;"
            )
        else:
            sinif_lbl = QLabel(f"  {sinif.upper()}  ")
            sinif_lbl.setStyleSheet(
                f"background:{sinif_renk}; color:#0B0B0B;"
                f" border-radius:8px; padding:2px 8px; letter-spacing:1px;"
            )
        sinif_lbl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        sinif_lbl.setMinimumHeight(20)
        head.addWidget(sinif_lbl, 0, Qt.AlignmentFlag.AlignVCenter)

        aktif_lbl = QLabel("● SÜRÜŞ AKTİF")
        aktif_lbl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        aktif_lbl.setStyleSheet(
            f"background:{PRIMARY}; color:#0B0B0B;"
            f" border-radius:8px; padding:2px 8px; letter-spacing:1px;"
        )
        aktif_lbl.setMinimumHeight(20)
        head.addWidget(aktif_lbl, 0, Qt.AlignmentFlag.AlignVCenter)

        # Kiralama tipi rozeti
        tip = getattr(self, "_as_rental_type", "minute")
        tip_text = ("GÜNLÜK" if tip == "daily" else "DAKİKALIK")
        tip_lbl = QLabel(tip_text)
        tip_lbl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        tip_lbl.setStyleSheet(
            f"background:transparent; color:{PRIMARY};"
            f" border:1px solid {PRIMARY}; border-radius:8px;"
            f" padding:2px 8px; letter-spacing:1px;"
        )
        tip_lbl.setMinimumHeight(20)
        head.addWidget(tip_lbl, 0, Qt.AlignmentFlag.AlignVCenter)
        head.addStretch()
        info.addLayout(head)

        ad_lbl = QLabel(f"{arac.marka} {arac.model}")
        ad_lbl.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        ad_lbl.setStyleSheet(f"color:{TEXT};")
        info.addWidget(ad_lbl)

        # Plaka — DB'de yoksa ID'den fake üret
        plaka = self.__fake_plaka(arac.arac_id)
        plaka_lbl = QLabel(f"🪪  {plaka}")
        plaka_lbl.setFont(QFont("Segoe UI", 10))
        plaka_lbl.setStyleSheet(f"color:{TEXT2};")
        info.addWidget(plaka_lbl)

        top.addLayout(info, 1)
        self._as_arac_lay.addLayout(top)

    @staticmethod
    def __fake_plaka(arac_id: str) -> str:
        import hashlib
        h = hashlib.md5(str(arac_id).encode()).hexdigest()
        sehir_kodu = (int(h[:2], 16) % 81) + 1  # 1..81
        harf = "ABCEFGHJKLMNPRSTVYZ"
        l1 = harf[int(h[2:4], 16) % len(harf)]
        l2 = harf[int(h[4:6], 16) % len(harf)]
        num = int(h[6:10], 16) % 10000
        return f"{sehir_kodu:02d} {l1}{l2} {num:04d}"

    def __as_yakit_progress_uygula(self):
        if not hasattr(self, "_as_yakit_back") or not hasattr(self, "_as_yakit_pct_value"):
            return
        w = max(1, self._as_yakit_back.width())
        fill_w = int(w * (self._as_yakit_pct_value / 100.0))
        self._as_yakit_fill.setGeometry(0, 0, fill_w, 8)

    def __aktif_surus_tick(self):
        from datetime import datetime, timedelta
        if not hasattr(self, "_as_baslangic_dt") or not hasattr(self, "_as_arac"):
            return
        from pricing import SINIF_FIYAT, GUNLUK_TARIFE

        elapsed = datetime.now() - self._as_baslangic_dt
        secs = max(0, int(elapsed.total_seconds()))
        h = secs // 3600
        m = (secs % 3600) // 60
        s = secs % 60
        ts = f"{h:02d}:{m:02d}:{s:02d}"
        self._as_top_timer.setText(ts)
        self._as_big_timer.setText(ts)
        self._as_gecen_lbl.setText(
            f"{h} sa {m} dk" if h > 0 else f"{m} dk {s} sn"
        )

        sinif = (self._as_arac.sinif or "standart").lower()
        rental_type = getattr(self, "_as_rental_type", "minute")

        if rental_type == "daily":
            # Günlük kiralama: TOPLAM SABİT (gün × günlük tarife)
            gun = max(1, int(getattr(self, "_as_gun_sayisi", 1)))
            gunluk = GUNLUK_TARIFE.get(sinif, 2_500)
            toplam = float(gunluk * gun)
            self._as_total.setText(f"{toplam:,.2f} TL")
            self._as_dk_unit.setText(f"{gunluk:,.0f} TL/gün × {gun} gün")
            # Kalan süre (gün × 24h - elapsed)
            kalan = timedelta(days=gun) - elapsed
            if kalan.total_seconds() > 0:
                kalan_total = int(kalan.total_seconds())
                k_g = kalan_total // 86400
                k_sa = (kalan_total % 86400) // 3600
                k_dk = (kalan_total % 3600) // 60
                if k_g > 0:
                    self._as_km_lbl.setText(f"{k_g} gün {k_sa} sa kaldı")
                else:
                    self._as_km_lbl.setText(f"{k_sa} sa {k_dk} dk kaldı")
            else:
                self._as_km_lbl.setText("Süre doldu")
            return

        # Dakikalık: canlı artan ücret
        saatlik = SINIF_FIYAT.get(sinif, 0)
        sec_fiyat = (saatlik / 3600.0) if saatlik else 0
        toplam = sec_fiyat * secs
        self._as_total.setText(f"{toplam:,.2f} TL")
        dk_fiyat = (saatlik / 60.0) if saatlik else 0
        self._as_dk_unit.setText(f"{dk_fiyat:,.2f} TL/dk")

        # Tahmini km — 30 km/saat ortalama varsayım
        tahmin_km = max(0, secs * 30.0 / 3600.0)
        self._as_km_lbl.setText(f"{tahmin_km:.1f} km")

    def __as_hasar_bildir(self):
        """Aktif sürüşte 'Hasar Bildir' butonu — HasarBildirDialog aç."""
        arac = getattr(self, "_as_arac", None)
        if not arac:
            return
        from ui.hasar import HasarBildirDialog
        dlg = HasarBildirDialog(arac, self.backend, self.hesap, parent=self)
        dlg.exec()
        if dlg.gonderildi_mi():
            self._toast(
                "Hasar bildiriminiz alındı, ekibimiz inceliyor.",
                kind="success", title="Hasar Kaydı"
            )

    def __as_kilit_toggle(self):
        self._as_kilit = not getattr(self, "_as_kilit", False)
        if self._as_kilit:
            self._as_kilit_btn.setText("🔓\nKapıları Aç")
            self._toast("Kapılar kilitlendi", kind="success")
        else:
            self._as_kilit_btn.setText("🔒\nKapıları Kilitle")
            self._toast("Kapılar açıldı", kind="info")

    def __as_haritada_ac(self):
        self.__sayfa_gec("harita")
        if hasattr(self, "_as_arac") and self._as_arac and hasattr(self, "_harita_widget"):
            try:
                self._harita_widget.focus_arac(self._as_arac.arac_id)
            except Exception:
                pass

    def __as_detay_ac(self):
        if hasattr(self, "_as_arac") and self._as_arac:
            self.__arac_detay_ac_dogrudan(self._as_arac)

    def __as_bitir(self):
        # Onay popup
        from PyQt6.QtWidgets import QDialog
        dlg = QDialog(self)
        dlg.setWindowTitle("Kiralamayı Bitir")
        dlg.setFixedWidth(340)
        dlg.setStyleSheet(
            f"QDialog {{ background:{CARD}; color:{TEXT}; }}"
            f"QDialog QLabel {{ background:transparent; border:none; }}"
        )
        dl = QVBoxLayout(dlg)
        dl.setContentsMargins(22, 20, 22, 20)
        dl.setSpacing(12)

        ico = QLabel("🏁")
        ico.setFont(QFont("Segoe UI", 28))
        ico.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ico.setStyleSheet(f"color:{PRIMARY};")
        dl.addWidget(ico)

        b = QLabel("Sürüşü sonlandır?")
        b.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        b.setStyleSheet(f"color:{TEXT};")
        b.setAlignment(Qt.AlignmentFlag.AlignCenter)
        dl.addWidget(b)

        a = QLabel(
            "Aktif sürüşünüzü sonlandıracaksınız.\n"
            "Toplam ücret aşağıda hesaplanacak."
        )
        a.setFont(QFont("Segoe UI", 10))
        a.setStyleSheet(f"color:{TEXT2};")
        a.setAlignment(Qt.AlignmentFlag.AlignCenter)
        a.setWordWrap(True)
        dl.addWidget(a)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        iptal = QPushButton("Vazgeç")
        iptal.setFixedHeight(40)
        iptal.setCursor(Qt.CursorShape.PointingHandCursor)
        iptal.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        iptal.setStyleSheet(
            f"QPushButton {{ background:{GLASS}; color:{TEXT2};"
            f" border:1px solid {BORDER_S}; border-radius:11px; padding:0 16px; }}"
            f"QPushButton:hover {{ background:{CARD2}; color:{TEXT}; }}"
        )
        iptal.clicked.connect(dlg.reject)
        btn_row.addWidget(iptal, 1)

        onay = QPushButton("Sonlandır")
        onay.setFixedHeight(40)
        onay.setCursor(Qt.CursorShape.PointingHandCursor)
        onay.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        onay.setStyleSheet(
            f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
            f" border:none; border-radius:11px; padding:0 16px; }}"
            f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
        )
        onay.clicked.connect(dlg.accept)
        btn_row.addWidget(onay, 1)
        dl.addLayout(btn_row)

        if not dlg.exec():
            return

        # Bitirme
        if hasattr(self, "_as_timer"):
            self._as_timer.stop()
        arac = getattr(self, "_as_arac", None)
        if not arac:
            self.__sayfa_gec("kiralamam")
            return
        ok, bilgi = self.backend.kiralama_bitir(arac.arac_id, ek_km=0)
        if not ok:
            self._toast(str(bilgi), kind="error", title="İşlem Başarısız")
            return

        # Bitirme bilgilerini ödeme dialoguna geçir
        # bilgi backend'den: arac, sinif, dakika, ek_km, toplam_fiyat, rental_type, gun_sayisi, bitis
        # kiralama_id'yi bulmak için son tamamlanan kiralamayı çek (bu kullanıcının)
        kiralama_id = None
        if self.kullanici:
            tum = self.backend.kullanici_kiralamalari(self.kullanici.kullanici_id) \
                if hasattr(self.backend, "kullanici_kiralamalari") else []
            if not tum:
                # Backend wrapper kullanmazsak, geçmişi çek
                ok2, sonuc = self.backend.kullanici_kiralama_gecmisi(self.kullanici.kullanici_id)
                if ok2:
                    tum = sonuc.get("kiralamalar", [])
            for k in tum:
                if k.arac_id == arac.arac_id and not k.aktif_mi:
                    kiralama_id = k.kiralama_id
                    break

        bilgi_full = dict(bilgi)
        bilgi_full["kiralama_id"] = kiralama_id
        bilgi_full["baslangic"] = (
            self._as_baslangic_dt.strftime("%Y-%m-%d %H:%M:%S")
            if hasattr(self, "_as_baslangic_dt") else ""
        )

        # Ödeme dialog'unu aç
        from ui.odeme import OdemeDialog
        odeme = OdemeDialog(bilgi_full, self.backend, parent=self)
        odeme.exec()

        # Ödeme tamamlandı → Kiralamalarım'a yönlendir
        self.__kart_grid_yenile()
        self.__kiralama_tablosu_doldur()
        self._as_arac = None
        if odeme.odeme_tamamlandi_mi():
            self._toast(
                f"{bilgi['arac']} · {bilgi.get('toplam_fiyat', 0):,.2f} TL",
                kind="success", title="Ödeme Alındı",
                duration=4000
            )
        else:
            self._toast(
                "Kiralama tamamlandı. Ödeme sonra yapılabilir.",
                kind="info", title="Bilgi"
            )
        self.__sayfa_gec("kiralamam")

    # ────────────────────────────────────────────────────────
    # TELEFON GÜNCELLE
    # ────────────────────────────────────────────────────────
    def __telefon_guncelle(self):
        if not self.kullanici:
            return
        yeni_tel = self._tel_input.text().strip()
        ok, mesaj = self.backend.kullanici_telefon_guncelle(
            self.kullanici.kullanici_id, yeni_tel
        )
        if ok:
            self.kullanici = next(
                (k for k in self.backend.kullanicilari_getir()
                 if k.kullanici_id == self.hesap.kullanici_id),
                self.kullanici
            )
            self._tel_input.setText(self.kullanici.telefon or "")
            self._toast(mesaj, kind="success", title="Profil Güncellendi")
        else:
            self._toast(mesaj, kind="error", title="Güncelleme Başarısız")

    # ────────────────────────────────────────────────────────
    # TOAST BİLDİRİM
    # ────────────────────────────────────────────────────────
    def _toast(self, message: str, kind: str = "info",
               title: str = None, duration: int = 3500):
        """Sağ üst köşede premium toast bildirimi gösterir."""
        if hasattr(self, "_active_toast") and self._active_toast:
            try:
                self._active_toast._dismiss()
            except RuntimeError:
                pass
        t = ToastNotification(
            message, kind=kind, title=title,
            duration=duration, parent=self
        )
        self._active_toast = t
        t.move(self.width() - ToastNotification.WIDTH - 24, 24)
        t.raise_()
        t.show()

    # ────────────────────────────────────────────────────────
    # ÇIKIŞ
    # ────────────────────────────────────────────────────────
    def __cikis(self):
        if self._mobile:
            # Mobil modda mobil login'e dön — masaüstü login'e değil.
            from mobil import MobilLogin
            self._panel = MobilLogin(self.backend)
        else:
            from ui.login import LoginScreen
            self._panel = LoginScreen(self.backend)
        self._panel.show()
        self.close()
