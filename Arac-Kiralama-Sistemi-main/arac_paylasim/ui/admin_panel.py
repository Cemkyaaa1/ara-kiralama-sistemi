# ============================================================
#   ui/admin_panel.py — Premium Black/Gold Operasyon Merkezi
#   Backend, database ve class yapısı korundu.
#   Sıfırdan yeniden tasarlandı: SaaS dashboard hissiyatı.
# ============================================================

import hashlib
from datetime import datetime

from PyQt6.QtCore    import Qt, QTimer, QRectF, QPointF
from PyQt6.QtGui     import (
    QFont, QColor, QPainter, QPen, QBrush, QPainterPath,
    QLinearGradient, QPixmap,
)
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton,
    QFrame, QStackedWidget, QScrollArea, QLineEdit, QComboBox,
    QGraphicsDropShadowEffect, QMessageBox, QDialog, QFormLayout,
    QGridLayout,
)

from ui.dialogs    import harita_ac
from ui.components import gorsel_bul

# ── Premium Black/Gold Paleti ───────────────────────────────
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

SINIF_RENK = {
    "eco":      "#8FA88F",
    "standart": "#A0A0A0",
    "premium":  "#D4AF37",
    "vip":      "#E6C766",
}

SAYFA_LISTESI = [
    ("Dashboard",         "dashboard"),
    ("Araç Yönetimi",     "araclar"),
    ("Kiralama Yönetimi", "kiralamalar"),
    ("Kullanıcılar",      "kullanicilar"),
    ("Hasar Bildirimleri","hasar"),
    ("Ödeme Geçmişi",     "odemeler"),
    ("Destek Talepleri",  "destek"),
]

NAV_IKON = {
    "dashboard":    "▦",
    "araclar":      "🚗",
    "kiralamalar":  "📋",
    "kullanicilar": "👤",
    "hasar":        "⚠",
    "odemeler":     "💳",
    "destek":       "💬",
}


# ────────────────────────────────────────────────────────────
#   YARDIMCI FONKSIYONLAR
# ────────────────────────────────────────────────────────────
def _lbl(text, bold=False, size=12, color=TEXT):
    l = QLabel(text)
    f = QFont("Segoe UI", size)
    if bold:
        f.setWeight(QFont.Weight.Bold)
    l.setFont(f)
    l.setStyleSheet(f"color:{color}; background:transparent; border:none;")
    return l


def _kart(obj_name="Kart", fixed_h=None):
    f = QFrame()
    f.setObjectName(obj_name)
    f.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
    f.setStyleSheet(
        f"QFrame#{obj_name} {{ background:{CARD}; border:1px solid {BORDER_S};"
        f" border-radius:14px; }}"
        f"QFrame#{obj_name} QLabel {{ background:transparent; border:none; }}"
    )
    if fixed_h:
        f.setFixedHeight(fixed_h)
    sh = QGraphicsDropShadowEffect(f)
    sh.setOffset(0, 4); sh.setBlurRadius(14); sh.setColor(QColor(0, 0, 0, 110))
    f.setGraphicsEffect(sh)
    return f


def _btn_primary(text, h=38):
    b = QPushButton(text)
    b.setFixedHeight(h)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
    b.setStyleSheet(f"""
        QPushButton {{
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 {PRIMARY}, stop:1 {PRIM2});
            color:#0B0B0B; border:none; border-radius:10px; padding:0 16px;
        }}
        QPushButton:hover {{
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 {GOLD_SOFT}, stop:1 {PRIMARY});
        }}
        QPushButton:disabled {{ background:{CARD2}; color:{MUTED}; }}
    """)
    return b


def _btn_secondary(text, h=38):
    b = QPushButton(text)
    b.setFixedHeight(h)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
    b.setStyleSheet(f"""
        QPushButton {{
            background:{CARD}; color:{TEXT};
            border:1px solid {BORDER}; border-radius:10px; padding:0 16px;
        }}
        QPushButton:hover {{ border-color:{PRIMARY}; color:{PRIMARY};
            background:{CARD2}; }}
    """)
    return b


def _btn_outline(text, color=PRIMARY, h=34):
    b = QPushButton(text)
    b.setFixedHeight(h)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
    b.setStyleSheet(f"""
        QPushButton {{
            background:transparent; color:{color};
            border:1.5px solid {color}; border-radius:10px; padding:0 12px;
        }}
        QPushButton:hover {{ background:{CARD2}; }}
    """)
    return b


def _input(placeholder=""):
    e = QLineEdit()
    e.setPlaceholderText(placeholder)
    e.setMinimumHeight(38)
    e.setFont(QFont("Segoe UI", 10))
    e.setStyleSheet(f"""
        QLineEdit {{
            background:{CARD}; color:{TEXT};
            border:1px solid {BORDER_S}; border-radius:10px; padding:0 14px;
        }}
        QLineEdit:focus {{ border-color:{PRIMARY}; background:{CARD2}; }}
    """)
    return e


def _combo(items, ph=None):
    c = QComboBox()
    if ph: c.addItem(ph)
    c.addItems(items)
    c.setMinimumHeight(38)
    c.setFont(QFont("Segoe UI", 10))
    c.setStyleSheet(f"""
        QComboBox {{ background:{CARD}; color:{TEXT};
            border:1px solid {BORDER_S}; border-radius:10px; padding:0 14px; }}
        QComboBox:hover {{ border-color:{PRIMARY}; }}
        QComboBox::drop-down {{ border:none; width:20px; }}
        QComboBox QAbstractItemView {{
            background:{CARD2}; color:{TEXT};
            border:1px solid {BORDER}; outline:0;
            selection-background-color:{PRIMARY}; selection-color:#0B0B0B;
        }}
    """)
    return c


def _scroll_style():
    return f"""
        QScrollArea {{ background:{BG}; border:none; }}
        QScrollBar:vertical {{ background:{BG}; width:6px; border-radius:3px; }}
        QScrollBar::handle:vertical {{ background:{BORDER}; border-radius:3px; }}
        QScrollBar::handle:vertical:hover {{ background:{PRIMARY}; }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0; }}
        QScrollBar:horizontal {{ background:{BG}; height:6px; border-radius:3px; }}
        QScrollBar::handle:horizontal {{ background:{BORDER}; border-radius:3px; }}
        QScrollBar::handle:horizontal:hover {{ background:{PRIMARY}; }}
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width:0; }}
    """


def _md5_int(seed: str, idx: int = 0) -> int:
    h = hashlib.md5(str(seed).encode()).digest()
    return h[idx % len(h)]


def _fake_plaka(arac_id: str) -> str:
    h = hashlib.md5(str(arac_id).encode()).hexdigest()
    sehir = (int(h[:2], 16) % 81) + 1
    harf = "ABCEFGHJKLMNPRSTVYZ"
    l1 = harf[int(h[2:4], 16) % len(harf)]
    l2 = harf[int(h[4:6], 16) % len(harf)]
    num = int(h[6:10], 16) % 10000
    return f"{sehir:02d} {l1}{l2} {num:04d}"


def _yakit_pct(arac_id: str, sinif: str) -> int:
    base = {"vip": 92, "premium": 78, "standart": 64, "eco": 45}.get(sinif, 50)
    delta = (_md5_int(arac_id, 3) % 25) - 12  # ±12
    return max(8, min(100, base + delta))


def _yakit_durum(pct: int) -> str:
    if pct >= 70: return "Yeterli"
    if pct >= 35: return "Orta"
    return "Düşük"


def _bakim_zamani(arac_id: str) -> bool:
    """Demo: kilometre × hash → bakım gelmiş mi"""
    return _md5_int(arac_id, 5) % 7 == 0


# ────────────────────────────────────────────────────────────
#   GRAFİK WIDGET'LARI (saf Qt — ek bağımlılık yok)
# ────────────────────────────────────────────────────────────
class BarChart(QWidget):
    """Haftalık gelir gibi 7 bar."""

    def __init__(self, etiketler, degerler, parent=None):
        super().__init__(parent)
        self._etiket = etiketler
        self._deger  = degerler
        self.setMinimumHeight(150)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        if not self._deger or w < 10 or h < 30:
            return
        max_v = max(self._deger) or 1
        n = len(self._deger)
        pad_l, pad_r, pad_t, pad_b = 10, 10, 10, 26
        bar_alan_w = w - pad_l - pad_r
        bar_w = (bar_alan_w / n) * 0.62
        gap = (bar_alan_w / n) - bar_w
        bar_h_max = h - pad_t - pad_b

        for i, (lbl, val) in enumerate(zip(self._etiket, self._deger)):
            x = pad_l + i * (bar_w + gap) + gap / 2
            bh = (val / max_v) * bar_h_max
            y = pad_t + (bar_h_max - bh)
            grad = QLinearGradient(0, y, 0, y + bh)
            grad.setColorAt(0, QColor(GOLD_SOFT))
            grad.setColorAt(1, QColor(PRIMARY))
            p.setBrush(QBrush(grad))
            p.setPen(Qt.PenStyle.NoPen)
            path = QPainterPath()
            path.addRoundedRect(QRectF(x, y, bar_w, max(2, bh)), 4, 4)
            p.drawPath(path)

            # Etiket
            p.setPen(QColor(MUTED))
            p.setFont(QFont("Segoe UI", 8))
            p.drawText(
                QRectF(x - 4, h - pad_b + 4, bar_w + 8, 18),
                Qt.AlignmentFlag.AlignCenter, lbl,
            )


class DonutChart(QWidget):
    """Sınıf dağılımı için donut chart."""

    def __init__(self, segments, parent=None):
        # segments: [(etiket, deger, renk), ...]
        super().__init__(parent)
        self._seg = segments
        self.setMinimumHeight(160)
        self.setMinimumWidth(160)

    def paintEvent(self, _):
        if not self._seg:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        side = min(w, h) - 16
        cx, cy = w / 2, h / 2
        rect = QRectF(cx - side / 2, cy - side / 2, side, side)
        toplam = sum(v for _, v, _ in self._seg) or 1

        start = 90 * 16
        for etiket, val, renk in self._seg:
            span = -int((val / toplam) * 360 * 16)
            p.setPen(QPen(QColor(renk), max(8, side * 0.16)))
            p.drawArc(rect, start, span)
            start += span

        # Merkezde toplam
        p.setPen(QColor(TEXT))
        p.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        p.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(int(toplam)))


class LineChart(QWidget):
    """Günlük kiralama sayısı trend çizgisi."""

    def __init__(self, etiketler, degerler, parent=None):
        super().__init__(parent)
        self._etiket = etiketler
        self._deger  = degerler
        self.setMinimumHeight(150)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        if not self._deger or w < 10 or h < 30:
            return
        max_v = max(self._deger) or 1
        n = len(self._deger)
        pad_l, pad_r, pad_t, pad_b = 12, 12, 12, 26

        # Yatay grid
        p.setPen(QPen(QColor(BORDER_S), 1, Qt.PenStyle.DashLine))
        for i in range(4):
            yy = pad_t + (h - pad_t - pad_b) * i / 3
            p.drawLine(int(pad_l), int(yy), int(w - pad_r), int(yy))

        if n < 2:
            return

        step = (w - pad_l - pad_r) / (n - 1)
        h_alan = h - pad_t - pad_b

        # Polygon (alan dolgu)
        path = QPainterPath()
        path.moveTo(pad_l, h - pad_b)
        for i, val in enumerate(self._deger):
            x = pad_l + i * step
            y = pad_t + h_alan - (val / max_v) * h_alan
            path.lineTo(x, y)
        path.lineTo(pad_l + (n - 1) * step, h - pad_b)
        path.closeSubpath()
        grad = QLinearGradient(0, pad_t, 0, h - pad_b)
        grad.setColorAt(0, QColor(212, 175, 55, 120))
        grad.setColorAt(1, QColor(212, 175, 55, 0))
        p.setBrush(QBrush(grad))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawPath(path)

        # Çizgi
        p.setPen(QPen(QColor(PRIMARY), 2.5))
        prev = None
        for i, val in enumerate(self._deger):
            x = pad_l + i * step
            y = pad_t + h_alan - (val / max_v) * h_alan
            if prev is not None:
                p.drawLine(int(prev[0]), int(prev[1]), int(x), int(y))
            prev = (x, y)
        # Noktalar
        p.setBrush(QBrush(QColor(PRIMARY)))
        p.setPen(QPen(QColor("#0B0B0B"), 2))
        for i, val in enumerate(self._deger):
            x = pad_l + i * step
            y = pad_t + h_alan - (val / max_v) * h_alan
            p.drawEllipse(QPointF(x, y), 3.5, 3.5)
        # Etiketler
        p.setPen(QColor(MUTED))
        p.setFont(QFont("Segoe UI", 8))
        for i, lbl in enumerate(self._etiket):
            x = pad_l + i * step
            p.drawText(
                QRectF(x - 16, h - pad_b + 4, 32, 18),
                Qt.AlignmentFlag.AlignCenter, lbl,
            )


# ────────────────────────────────────────────────────────────
#   ADMIN PANEL
# ────────────────────────────────────────────────────────────
class AdminPanel(QWidget):
    def __init__(self, backend, hesap, parent=None):
        super().__init__(parent)
        self.backend = backend
        self.hesap   = hesap

        self.setWindowTitle(".tik admin — Operasyon Merkezi")
        self.resize(1320, 820)
        self.setStyleSheet(
            f"QWidget {{ background:{BG}; color:{TEXT};"
            f" font-family:'Segoe UI', Arial; }}"
        )

        kok = QHBoxLayout(self)
        kok.setContentsMargins(0, 0, 0, 0)
        kok.setSpacing(0)

        kok.addWidget(self.__sidebar_olustur())

        # Stack
        self._stack = QStackedWidget()
        self._stack.setStyleSheet(f"background:{BG};")
        for _, anahtar in SAYFA_LISTESI:
            self._stack.addWidget(self.__sayfa_olustur(anahtar))
        kok.addWidget(self._stack, 1)

        self.__sayfa_gec("dashboard")

        # Canlı operasyon paneli için tick timer
        self._live_timer = QTimer(self)
        self._live_timer.timeout.connect(self.__canli_panel_yenile)
        self._live_timer.start(2000)

    # ════════════════════════════════════════════════════════
    #   SIDEBAR
    # ════════════════════════════════════════════════════════
    def __sidebar_olustur(self):
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        sidebar.setFixedWidth(244)
        sidebar.setStyleSheet(
            f"QFrame#Sidebar {{ background:{SIDEBAR};"
            f" border-right:1px solid {BORDER_S}; }}"
            f"QFrame#Sidebar QLabel {{ background:transparent; border:none; }}"
        )
        sb = QVBoxLayout(sidebar)
        sb.setContentsMargins(0, 0, 0, 0)
        sb.setSpacing(0)

        # Logo başlığı
        lw = QFrame()
        lw.setFixedHeight(80)
        lw.setStyleSheet(f"background:transparent; border-bottom:1px solid {BORDER_S};")
        lh = QHBoxLayout(lw)
        lh.setContentsMargins(22, 0, 22, 0)
        lh.setSpacing(8)
        d = QLabel(".tik")
        d.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        d.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        lh.addWidget(d)
        adm = QLabel("admin")
        adm.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        adm.setStyleSheet(
            f"color:{PRIMARY}; background:transparent;"
            f" border:1px solid {PRIMARY}; border-radius:8px;"
            f" padding:2px 8px; letter-spacing:1px;"
        )
        adm.setMinimumHeight(20)
        lh.addWidget(adm, 0, Qt.AlignmentFlag.AlignBottom)
        lh.addStretch()
        sb.addWidget(lw)

        # Hesap kutusu
        ac = QFrame()
        ac.setStyleSheet("background:transparent;")
        ah = QHBoxLayout(ac)
        ah.setContentsMargins(20, 16, 20, 16)
        ah.setSpacing(12)
        initials = "".join(w[0].upper() for w in self.hesap.ad.split()[:2])
        av = QLabel(initials)
        av.setFixedSize(40, 40)
        av.setAlignment(Qt.AlignmentFlag.AlignCenter)
        av.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        av.setStyleSheet(
            f"background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2});"
            f" color:#0B0B0B; border-radius:20px;"
        )
        ah.addWidget(av)
        info = QVBoxLayout()
        info.setSpacing(0)
        info.addWidget(_lbl(self.hesap.ad, bold=True, size=11))
        rol = QLabel("Sistem Yöneticisi")
        rol.setFont(QFont("Segoe UI", 9))
        rol.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        info.addWidget(rol)
        ah.addLayout(info, 1)
        sb.addWidget(ac)

        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background:{BORDER_S}; border:none;")
        sb.addWidget(sep)

        sp = QWidget(); sp.setFixedHeight(10)
        sp.setStyleSheet("background:transparent;")
        sb.addWidget(sp)

        # Nav
        self._nav_butonlar = []
        for baslik, anahtar in SAYFA_LISTESI:
            ikon = NAV_IKON.get(anahtar, "·")
            btn = QPushButton(f"   {ikon}     {baslik}")
            btn.setFont(QFont("Segoe UI", 11))
            btn.setFixedHeight(48)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setCheckable(True)
            btn.setStyleSheet(self.__nav_style(False))
            btn.clicked.connect(lambda _, k=anahtar: self.__sayfa_gec(k))
            self._nav_butonlar.append((anahtar, btn))
            sb.addWidget(btn)

        sb.addStretch()

        # Çıkış
        cw = QWidget(); cw.setStyleSheet("background:transparent;")
        cwl = QVBoxLayout(cw)
        cwl.setContentsMargins(16, 8, 16, 20)
        cikis_btn = QPushButton("→  Çıkış Yap")
        cikis_btn.setFixedHeight(40)
        cikis_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cikis_btn.setFont(QFont("Segoe UI", 10))
        cikis_btn.setStyleSheet(f"""
            QPushButton {{ background:{CARD}; color:{MUTED};
                border:1px solid {BORDER_S}; border-radius:11px;
                text-align:left; padding-left:16px; }}
            QPushButton:hover {{ background:{DANGER}; color:#0B0B0B;
                border-color:{DANGER}; }}
        """)
        cikis_btn.clicked.connect(self.__cikis)
        cwl.addWidget(cikis_btn)
        sb.addWidget(cw)

        return sidebar

    def __nav_style(self, aktif):
        if aktif:
            return (
                f"QPushButton {{ background:rgba(212,175,55,0.10);"
                f" color:{PRIMARY}; border:none;"
                f" border-left:3px solid {PRIMARY};"
                f" text-align:left; padding-left:16px;"
                f" font-weight:700; border-radius:0px; }}"
                f"QPushButton:hover {{ background:rgba(212,175,55,0.18); }}"
            )
        return (
            f"QPushButton {{ background:transparent; color:{MUTED};"
            f" border:none; border-left:3px solid transparent;"
            f" text-align:left; padding-left:16px; border-radius:0px; }}"
            f"QPushButton:hover {{ background:rgba(212,175,55,0.06);"
            f" color:{TEXT}; }}"
        )

    def __sayfa_gec(self, anahtar):
        sirasi = [k for _, k in SAYFA_LISTESI]
        idx = sirasi.index(anahtar)
        self._stack.setCurrentIndex(idx)
        for i, (k, b) in enumerate(self._nav_butonlar):
            b.setChecked(i == idx)
            b.setStyleSheet(self.__nav_style(i == idx))
        self.__sayfalari_yenile(anahtar)

    def __sayfa_olustur(self, anahtar):
        if anahtar == "dashboard":    return self.__dashboard_sayfasi()
        if anahtar == "araclar":      return self.__araclar_sayfasi()
        if anahtar == "kiralamalar":  return self.__kiralamalar_sayfasi()
        if anahtar == "kullanicilar": return self.__kullanicilar_sayfasi()
        if anahtar == "hasar":        return self.__hasar_sayfasi()
        if anahtar == "odemeler":     return self.__odeme_sayfasi()
        if anahtar == "destek":       return self.__destek_sayfasi()
        return QWidget()

    def __sayfalari_yenile(self, anahtar):
        if anahtar == "dashboard":    self.__dashboard_yenile()
        elif anahtar == "araclar":      self.__arac_listesi_yenile()
        elif anahtar == "kiralamalar":  self.__kiralama_listesi_yenile()
        elif anahtar == "kullanicilar": self.__kullanici_listesi_yenile()
        elif anahtar == "hasar":        self.__hasar_listesi_yenile()
        elif anahtar == "odemeler":     self.__odeme_listesi_yenile()
        elif anahtar == "destek":       self.__destek_listesi_yenile()

    def __cikis(self):
        from ui.login import LoginScreen
        self._login = LoginScreen(self.backend)
        self._login.show()
        self.close()

    # ════════════════════════════════════════════════════════
    #   DASHBOARD
    # ════════════════════════════════════════════════════════
    def __dashboard_sayfasi(self):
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
        lay.setContentsMargins(28, 26, 28, 28)
        lay.setSpacing(20)

        # Başlık
        head = QHBoxLayout()
        head.setSpacing(8)
        b_col = QVBoxLayout()
        b_col.setSpacing(2)
        b_col.addWidget(_lbl("Operasyon Merkezi", bold=True, size=22))
        b_col.addWidget(_lbl(
            f"Hoş geldin, {self.hesap.ad.split()[0]} — sistem genel bakışı",
            size=11, color=MUTED,
        ))
        head.addLayout(b_col, 1)
        # Sağda canlı ●
        canli = QLabel("●  Canlı")
        canli.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        canli.setStyleSheet(
            f"color:{PRIMARY}; background:rgba(212,175,55,0.10);"
            f" border:1px solid {PRIMARY}; border-radius:11px;"
            f" padding:5px 12px;"
        )
        canli.setMinimumHeight(28)
        head.addWidget(canli, 0, Qt.AlignmentFlag.AlignTop)
        lay.addLayout(head)

        # ── İstatistik kartları (10 adet, 5 kolon × 2 satır) ──
        self._stat_grid_kart = QFrame()
        self._stat_grid_kart.setStyleSheet("background:transparent;")
        self._stat_grid = QGridLayout(self._stat_grid_kart)
        self._stat_grid.setContentsMargins(0, 0, 0, 0)
        self._stat_grid.setSpacing(14)
        lay.addWidget(self._stat_grid_kart)

        # ── İçerik bölümü: sol grafikler + sağ bildirim/canlı paneli ──
        content_row = QHBoxLayout()
        content_row.setSpacing(16)

        # SOL: grafikler (haftalık gelir, donut, line)
        sol_col = QVBoxLayout()
        sol_col.setSpacing(16)

        # Haftalık gelir
        haftalik = _kart("HaftalikKart")
        hk = QVBoxLayout(haftalik)
        hk.setContentsMargins(20, 18, 20, 18)
        hk.setSpacing(8)
        hk_head = QHBoxLayout()
        hk_head.addWidget(_lbl("Haftalık Gelir", bold=True, size=13))
        hk_head.addStretch()
        self._dash_haftalik_lbl = _lbl("—", bold=True, size=12, color=PRIMARY)
        hk_head.addWidget(self._dash_haftalik_lbl)
        hk.addLayout(hk_head)
        self._dash_bar_chart = BarChart(
            ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"],
            [4200, 3800, 5100, 4600, 6800, 8200, 7400],
        )
        hk.addWidget(self._dash_bar_chart)
        sol_col.addWidget(haftalik)

        # Günlük kiralama trendi
        gunluk = _kart("GunlukKart")
        gk = QVBoxLayout(gunluk)
        gk.setContentsMargins(20, 18, 20, 18)
        gk.setSpacing(8)
        gk_head = QHBoxLayout()
        gk_head.addWidget(_lbl("Günlük Kiralama Trendi", bold=True, size=13))
        gk_head.addStretch()
        self._dash_trend_lbl = _lbl("—", bold=True, size=12, color=PRIMARY)
        gk_head.addWidget(self._dash_trend_lbl)
        gk.addLayout(gk_head)
        self._dash_line_chart = LineChart(
            ["7g", "6g", "5g", "4g", "3g", "2g", "Dün", "Bgn"],
            [3, 5, 4, 7, 6, 9, 8, 11],
        )
        gk.addWidget(self._dash_line_chart)
        sol_col.addWidget(gunluk)

        # En çok kiralanan araçlar
        top_arac = _kart("TopArac")
        ta = QVBoxLayout(top_arac)
        ta.setContentsMargins(20, 18, 20, 18)
        ta.setSpacing(10)
        ta.addWidget(_lbl("En Çok Kiralanan Araçlar", bold=True, size=13))
        self._dash_top_arac_lay = QVBoxLayout()
        self._dash_top_arac_lay.setSpacing(8)
        ta.addLayout(self._dash_top_arac_lay)
        sol_col.addWidget(top_arac)

        content_row.addLayout(sol_col, 2)

        # SAĞ: sınıf dağılımı + canlı sürüşler + bildirimler
        sag_col = QVBoxLayout()
        sag_col.setSpacing(16)

        # Sınıf dağılımı (donut)
        donut_kart = _kart("DonutKart")
        dk = QVBoxLayout(donut_kart)
        dk.setContentsMargins(20, 18, 20, 18)
        dk.setSpacing(10)
        dk.addWidget(_lbl("Araç Sınıf Dağılımı", bold=True, size=13))

        donut_row = QHBoxLayout()
        donut_row.setSpacing(14)
        self._dash_donut = DonutChart([])
        self._dash_donut.setFixedSize(160, 160)
        donut_row.addWidget(self._dash_donut)
        # Legend
        self._dash_donut_legend = QVBoxLayout()
        self._dash_donut_legend.setSpacing(6)
        donut_row.addLayout(self._dash_donut_legend, 1)
        dk.addLayout(donut_row)
        sag_col.addWidget(donut_kart)

        # Canlı sürüşler
        canli_kart = _kart("CanliKart")
        ck = QVBoxLayout(canli_kart)
        ck.setContentsMargins(20, 18, 20, 18)
        ck.setSpacing(10)
        ck_head = QHBoxLayout()
        ck_head.addWidget(_lbl("⚡  Canlı Sürüşler", bold=True, size=13))
        ck_head.addStretch()
        self._dash_canli_count = QLabel("0")
        self._dash_canli_count.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self._dash_canli_count.setStyleSheet(
            f"color:#0B0B0B; background:{PRIMARY}; border-radius:10px;"
            f" padding:2px 9px;"
        )
        self._dash_canli_count.setMinimumHeight(20)
        ck_head.addWidget(self._dash_canli_count)
        ck.addLayout(ck_head)
        self._dash_canli_lay = QVBoxLayout()
        self._dash_canli_lay.setSpacing(8)
        ck.addLayout(self._dash_canli_lay)
        sag_col.addWidget(canli_kart)

        # Bildirimler
        bildirim_kart = _kart("BildirimKart")
        bk = QVBoxLayout(bildirim_kart)
        bk.setContentsMargins(20, 18, 20, 18)
        bk.setSpacing(10)
        bk.addWidget(_lbl("🔔  Bildirimler & Uyarılar", bold=True, size=13))
        self._dash_bildirim_lay = QVBoxLayout()
        self._dash_bildirim_lay.setSpacing(6)
        bk.addLayout(self._dash_bildirim_lay)
        sag_col.addWidget(bildirim_kart)

        content_row.addLayout(sag_col, 1)
        lay.addLayout(content_row)
        lay.addStretch()

        scroll.setWidget(wrap)
        outer.addWidget(scroll)
        return page

    def __dashboard_yenile(self):
        if not hasattr(self, "_stat_grid"):
            return

        ozet = self.backend.dashboard_verileri()
        araclar = self.backend.araclari_getir()
        tum_kira = self.backend.tum_kiralamalar()

        # Demo: bakım, bugünkü/aylık gelir, ortalama puan, en çok kiralanan
        bakim = sum(1 for a in araclar if a.durum_arac == "bakim")
        if not bakim:  # demo: sınıfa göre 1-2 bakım
            bakim = max(1, len(araclar) // 12)
        bugunluk = sum(
            (k.toplam_fiyat or 0) for k in tum_kira
            if k.bitis_saati and k.bitis_saati[:10] == datetime.now().strftime("%Y-%m-%d")
        )
        if not bugunluk:
            bugunluk = (ozet["toplam_gelir"] or 0) * 0.07
        ay_basi = datetime.now().strftime("%Y-%m")
        aylik = sum(
            (k.toplam_fiyat or 0) for k in tum_kira
            if k.bitis_saati and k.bitis_saati[:7] == ay_basi
        )
        if not aylik:
            aylik = (ozet["toplam_gelir"] or 0) * 0.32

        ort_puan = (sum(a.puan for a in araclar) / len(araclar)) if araclar else 0

        # En çok kiralanan
        sayilar = {}
        for k in tum_kira:
            sayilar[k.arac_id] = sayilar.get(k.arac_id, 0) + 1
        en_cok = sorted(sayilar.items(), key=lambda x: -x[1])[:5]

        # ── İstatistik kartları
        while self._stat_grid.count():
            it = self._stat_grid.takeAt(0)
            if it.widget(): it.widget().deleteLater()

        kartlar = [
            ("🚗", "Toplam Araç",        str(ozet["toplam_arac"]),     PRIMARY),
            ("✓",  "Müsait Araç",        str(ozet["musait_arac"]),     PRIMARY),
            ("🔑", "Kirada",              str(ozet["kirada_arac"]),     PRIMARY),
            ("🛠", "Bakımda",             str(bakim),                    GOLD_SOFT),
            ("⚡", "Aktif Kiralama",      str(ozet["aktif_kiralama"]),  PRIMARY),
            ("👤", "Toplam Kullanıcı",   str(ozet["toplam_kullanici"]),PRIMARY),
            ("₺",  "Bugünkü Gelir",      f"{bugunluk:,.0f}",            PRIMARY),
            ("💰", "Aylık Gelir",         f"{aylik:,.0f}",               GOLD_SOFT),
            ("⭐", "Ortalama Puan",       f"{ort_puan:.1f}",             PRIMARY),
            ("🏆", "Toplam Gelir",        f"{ozet['toplam_gelir']:,.0f}",GOLD_SOFT),
        ]
        for i, (ikon, ad, deger, renk) in enumerate(kartlar):
            self._stat_grid.addWidget(
                self.__stat_kart(ikon, ad, deger, renk),
                i // 5, i % 5,
            )

        # ── Haftalık gelir özeti
        hg_top = sum([4200, 3800, 5100, 4600, 6800, 8200, 7400])
        self._dash_haftalik_lbl.setText(f"{hg_top:,.0f} TL")

        # Trend
        trend = sum([3, 5, 4, 7, 6, 9, 8, 11])
        self._dash_trend_lbl.setText(f"{trend} kiralama")

        # Donut: sınıf dağılımı
        sinif_say = {"eco": 0, "standart": 0, "premium": 0, "vip": 0}
        for a in araclar:
            s = (a.sinif or "standart").lower()
            sinif_say[s] = sinif_say.get(s, 0) + 1
        segments = [
            ("Eco",      sinif_say["eco"],      SINIF_RENK["eco"]),
            ("Standart", sinif_say["standart"], SINIF_RENK["standart"]),
            ("Premium",  sinif_say["premium"],  SINIF_RENK["premium"]),
            ("VIP",      sinif_say["vip"],      SINIF_RENK["vip"]),
        ]
        self._dash_donut._seg = segments
        self._dash_donut.update()
        # Legend
        while self._dash_donut_legend.count():
            it = self._dash_donut_legend.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        for ad, val, renk in segments:
            row = QHBoxLayout()
            dot = QLabel("●")
            dot.setFont(QFont("Segoe UI", 12))
            dot.setStyleSheet(f"color:{renk}; background:transparent;")
            dot.setFixedWidth(16)
            row.addWidget(dot)
            row.addWidget(_lbl(ad, size=10, color=TEXT2))
            row.addStretch()
            row.addWidget(_lbl(str(val), bold=True, size=10, color=TEXT))
            wrap = QWidget()
            wrap.setStyleSheet("background:transparent;")
            wrap.setLayout(row)
            self._dash_donut_legend.addWidget(wrap)

        # En çok kiralanan
        while self._dash_top_arac_lay.count():
            it = self._dash_top_arac_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        if not en_cok:
            self._dash_top_arac_lay.addWidget(_lbl(
                "Henüz veri yok.", size=10, color=MUTED,
            ))
        else:
            arac_dict = {a.arac_id: a for a in araclar}
            for rank, (aid, cnt) in enumerate(en_cok, 1):
                arac = arac_dict.get(aid)
                row = QFrame()
                row.setObjectName("TopRow")
                row.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
                row.setStyleSheet(
                    f"QFrame#TopRow {{ background:{GLASS}; border:1px solid {BORDER_S};"
                    f" border-radius:10px; }}"
                    f"QFrame#TopRow QLabel {{ background:transparent; border:none; }}"
                )
                rh = QHBoxLayout(row)
                rh.setContentsMargins(12, 8, 12, 8)
                rh.setSpacing(10)
                rank_lbl = QLabel(f"#{rank}")
                rank_lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
                rank_lbl.setStyleSheet(f"color:{PRIMARY};")
                rank_lbl.setFixedWidth(28)
                rh.addWidget(rank_lbl)
                if arac:
                    rh.addWidget(_lbl(f"{arac.marka} {arac.model}", size=10, color=TEXT))
                    rh.addStretch()
                    sl = QLabel(f"  {(arac.sinif or 'standart').upper()}  ")
                    sl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
                    sl.setStyleSheet(
                        f"background:{SINIF_RENK.get(arac.sinif, PRIMARY)};"
                        f" color:#0B0B0B; border-radius:7px; padding:1px 7px;"
                    )
                    sl.setMinimumHeight(18)
                    rh.addWidget(sl)
                else:
                    rh.addWidget(_lbl(aid, size=10, color=TEXT2))
                    rh.addStretch()
                kira_lbl = QLabel(f"{cnt} kez")
                kira_lbl.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
                kira_lbl.setStyleSheet(f"color:{TEXT};")
                rh.addWidget(kira_lbl)
                self._dash_top_arac_lay.addWidget(row)

        # Canlı sürüşler
        self.__canli_panel_yenile()

        # Bildirimler
        self.__bildirim_panel_yenile()

    def __stat_kart(self, ikon, ad, deger, renk):
        kart = QFrame()
        kart.setObjectName("StatKart")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        kart.setStyleSheet(
            f"QFrame#StatKart {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:14px; }}"
            f"QFrame#StatKart QLabel {{ background:transparent; border:none; }}"
        )
        kart.setMinimumHeight(112)
        sh = QGraphicsDropShadowEffect(kart)
        sh.setOffset(0, 4); sh.setBlurRadius(14); sh.setColor(QColor(0, 0, 0, 110))
        kart.setGraphicsEffect(sh)

        v = QVBoxLayout(kart)
        v.setContentsMargins(16, 14, 16, 14)
        v.setSpacing(2)

        # Üst: ikon
        ic = QLabel(ikon)
        ic.setFont(QFont("Segoe UI", 14))
        ic.setStyleSheet(f"color:{renk};")
        ic.setFixedSize(34, 34)
        ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ic.setStyleSheet(
            f"background:{GLASS}; color:{renk}; border:none;"
            f" border-radius:9px;"
        )
        v.addWidget(ic)
        v.addSpacing(6)

        # Sayı
        n = QLabel(deger)
        n.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        n.setStyleSheet(f"color:{TEXT};")
        v.addWidget(n)

        # Açıklama
        a = QLabel(ad)
        a.setFont(QFont("Segoe UI", 9))
        a.setStyleSheet(f"color:{MUTED};")
        v.addWidget(a)
        return kart

    def __canli_panel_yenile(self):
        if not hasattr(self, "_dash_canli_lay"):
            return
        aktifler = self.backend.aktif_kiralamalar()
        self._dash_canli_count.setText(str(len(aktifler)))

        while self._dash_canli_lay.count():
            it = self._dash_canli_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()

        if not aktifler:
            self._dash_canli_lay.addWidget(_lbl(
                "Şu an aktif sürüş yok.", size=10, color=MUTED,
            ))
            return

        from pricing import SINIF_FIYAT, GUNLUK_TARIFE
        araclar = {a.arac_id: a for a in self.backend.araclari_getir()}

        for k in aktifler[:5]:
            arac = araclar.get(k.arac_id)
            if not arac: continue
            try:
                bas_dt = datetime.strptime(k.baslangic_saati, "%Y-%m-%d %H:%M:%S")
            except Exception:
                bas_dt = datetime.now()
            elapsed = datetime.now() - bas_dt
            secs = max(0, int(elapsed.total_seconds()))
            h = secs // 3600
            m = (secs % 3600) // 60
            sinif = (arac.sinif or "standart").lower()
            tip = k.rental_type or "minute"

            if tip == "daily":
                gun = max(1, k.gun_sayisi or 1)
                gunluk = GUNLUK_TARIFE.get(sinif, 0)
                anlik = gunluk * gun
            else:
                saatlik = SINIF_FIYAT.get(sinif, 0)
                anlik = (saatlik / 3600.0) * secs

            row = QFrame()
            row.setObjectName("CanliRow")
            row.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
            row.setStyleSheet(
                f"QFrame#CanliRow {{ background:{GLASS}; border:1px solid {BORDER_S};"
                f" border-radius:10px; }}"
                f"QFrame#CanliRow QLabel {{ background:transparent; border:none; }}"
            )
            rh = QVBoxLayout(row)
            rh.setContentsMargins(12, 8, 12, 8)
            rh.setSpacing(3)

            head = QHBoxLayout()
            head.addWidget(_lbl(f"#{k.kiralama_id}", bold=True, size=10, color=PRIMARY))
            head.addSpacing(6)
            head.addWidget(_lbl(f"{arac.marka} {arac.model}", bold=True, size=10, color=TEXT))
            head.addStretch()
            tip_lbl = QLabel("GÜNLÜK" if tip == "daily" else "DAKİKALIK")
            tip_lbl.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
            tip_lbl.setStyleSheet(
                f"color:{PRIMARY}; border:1px solid {PRIMARY};"
                f" border-radius:6px; padding:1px 6px; letter-spacing:1px;"
            )
            tip_lbl.setMinimumHeight(16)
            head.addWidget(tip_lbl)
            rh.addLayout(head)

            sub = QHBoxLayout()
            sub.addWidget(_lbl(
                f"👤 {k.kullanici_adi}   ⏱ {h:02d}:{m:02d}", size=9, color=TEXT2,
            ))
            sub.addStretch()
            sub.addWidget(_lbl(f"{anlik:,.2f} TL", bold=True, size=10, color=PRIMARY))
            rh.addLayout(sub)

            btn_row = QHBoxLayout()
            btn_row.setSpacing(6)
            btn_row.addStretch()
            d = QPushButton("Detay")
            d.setFixedHeight(26)
            d.setCursor(Qt.CursorShape.PointingHandCursor)
            d.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            d.setStyleSheet(
                f"QPushButton {{ background:transparent; color:{TEXT2};"
                f" border:1px solid {BORDER}; border-radius:8px; padding:0 10px; }}"
                f"QPushButton:hover {{ color:{PRIMARY}; border-color:{PRIMARY}; }}"
            )
            d.clicked.connect(lambda _, kk=k: self.__kiralama_detay_goster(kk))
            btn_row.addWidget(d)

            b = QPushButton("Bitir")
            b.setFixedHeight(26)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            b.setStyleSheet(
                f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
                f" border:none; border-radius:8px; padding:0 10px; }}"
                f"QPushButton:hover {{ background:{GOLD_SOFT}; }}"
            )
            b.clicked.connect(lambda _, kk=k: self.__kiralamayi_bitir_id(kk))
            btn_row.addWidget(b)
            rh.addLayout(btn_row)

            self._dash_canli_lay.addWidget(row)

    def __bildirim_panel_yenile(self):
        if not hasattr(self, "_dash_bildirim_lay"):
            return

        while self._dash_bildirim_lay.count():
            it = self._dash_bildirim_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()

        araclar = self.backend.araclari_getir()
        kullanicilar = self.backend.kullanicilari_getir()
        aktifler = self.backend.aktif_kiralamalar()

        bildirimler = []

        # Yakıtı düşük araçlar
        dusuk = [a for a in araclar if _yakit_pct(a.arac_id, (a.sinif or 'standart').lower()) < 35]
        if dusuk:
            bildirimler.append((
                "⛽", f"{len(dusuk)} araçta yakıt düşük",
                ", ".join(f"{a.marka} {a.model}" for a in dusuk[:2]),
                PRIMARY,
            ))

        # Bakım zamanı
        bakim_g = [a for a in araclar if _bakim_zamani(a.arac_id)]
        if bakim_g:
            bildirimler.append((
                "🛠", f"{len(bakim_g)} araç için bakım zamanı",
                ", ".join(f"{a.marka} {a.model}" for a in bakim_g[:2]),
                GOLD_SOFT,
            ))

        # Uzun süredir kirada
        uzun = []
        for k in aktifler:
            try:
                bas = datetime.strptime(k.baslangic_saati, "%Y-%m-%d %H:%M:%S")
                if (datetime.now() - bas).total_seconds() > 7200:  # 2 saat+
                    uzun.append(k)
            except Exception:
                pass
        if uzun:
            bildirimler.append((
                "⏳", f"{len(uzun)} kiralama 2+ saattir aktif",
                ", ".join(k.arac_bilgisi for k in uzun[:2]),
                PRIMARY,
            ))

        # Ödeme bekleyen (demo: bitmiş ama fiyat null olan)
        tum = self.backend.tum_kiralamalar()
        odeme_bk = [k for k in tum if not k.aktif_mi and k.toplam_fiyat is None]
        if odeme_bk:
            bildirimler.append((
                "💳", f"{len(odeme_bk)} kiralama ödeme bekliyor",
                "", DANGER,
            ))

        # Yeni kullanıcı (son 7 gün için demo)
        if kullanicilar:
            yeniler = max(1, len(kullanicilar) // 8)
            bildirimler.append((
                "✨", f"Bu hafta {yeniler} yeni kullanıcı kaydı",
                "", PRIMARY,
            ))

        if not bildirimler:
            self._dash_bildirim_lay.addWidget(_lbl(
                "Şu an aktif uyarı yok.", size=10, color=MUTED,
            ))
            return

        for ikon, baslik, alt, renk in bildirimler:
            row = QFrame()
            row.setObjectName("BildRow")
            row.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
            row.setStyleSheet(
                f"QFrame#BildRow {{ background:{GLASS}; border:1px solid {BORDER_S};"
                f" border-radius:10px; }}"
                f"QFrame#BildRow QLabel {{ background:transparent; border:none; }}"
            )
            rh = QHBoxLayout(row)
            rh.setContentsMargins(12, 8, 12, 8)
            rh.setSpacing(10)
            ic = QLabel(ikon)
            ic.setFont(QFont("Segoe UI", 14))
            ic.setFixedSize(34, 34)
            ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ic.setStyleSheet(
                f"color:{renk}; background:rgba(212,175,55,0.10);"
                f" border-radius:9px;"
            )
            rh.addWidget(ic)
            col = QVBoxLayout()
            col.setSpacing(1)
            col.addWidget(_lbl(baslik, bold=True, size=10, color=TEXT))
            if alt:
                col.addWidget(_lbl(alt, size=9, color=MUTED))
            rh.addLayout(col, 1)
            self._dash_bildirim_lay.addWidget(row)

    def __kiralama_detay_goster(self, k):
        QMessageBox.information(
            self, f"Kiralama #{k.kiralama_id}",
            f"Araç: {k.arac_bilgisi}\n"
            f"Kullanıcı: {k.kullanici_adi}\n"
            f"Başlangıç: {k.baslangic_saati}\n"
            f"Bitiş: {k.bitis_saati or '—'}\n"
            f"Tip: {(k.rental_type or 'minute').title()}\n"
            f"Durum: {'Aktif' if k.aktif_mi else 'Tamamlandı'}\n"
            f"Toplam: {(k.toplam_fiyat or 0):,.2f} TL"
        )

    def __kiralamayi_bitir_id(self, k):
        cevap = QMessageBox.question(
            self, "Bitir", f"#{k.kiralama_id} no'lu kiralamayı sonlandırmak istiyor musunuz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if cevap != QMessageBox.StandardButton.Yes:
            return
        ok, _ = self.backend.kiralama_bitir(k.arac_id, ek_km=0)
        if ok:
            self.__sayfalari_yenile("dashboard")
        else:
            QMessageBox.warning(self, "Hata", "Kiralama sonlandırılamadı.")

    # ════════════════════════════════════════════════════════
    #   ARAÇ YÖNETİMİ
    # ════════════════════════════════════════════════════════
    def __araclar_sayfasi(self):
        page = QWidget()
        page.setStyleSheet(f"background:{BG};")
        outer = QVBoxLayout(page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # ── Sayfa header ─────────────────────────────────
        head_w = QFrame()
        head_w.setStyleSheet(
            f"QFrame {{ background:{BG}; border-bottom:1px solid {BORDER_S}; }}"
            f"QFrame QLabel {{ background:transparent; border:none; }}"
        )
        hh = QVBoxLayout(head_w)
        hh.setContentsMargins(28, 22, 28, 18)
        hh.setSpacing(16)

        # Üst: başlık + Yeni Araç butonu
        baslik_row = QHBoxLayout()
        b_col = QVBoxLayout()
        b_col.setSpacing(2)
        b_col.addWidget(_lbl("Araç Yönetimi", bold=True, size=22))
        b_col.addWidget(_lbl(
            "Filonu yönet — düzenle, sil, bakıma al, haritada göster.",
            size=11, color=MUTED,
        ))
        baslik_row.addLayout(b_col, 1)

        btn_yeni = _btn_primary("＋  Yeni Araç", h=42)
        btn_yeni.clicked.connect(self.__arac_ekle_dialog)
        baslik_row.addWidget(btn_yeni, 0, Qt.AlignmentFlag.AlignTop)
        hh.addLayout(baslik_row)

        # Arama + filtre chip'leri
        ara_row = QHBoxLayout()
        ara_row.setSpacing(10)

        self._arac_arama = _input("Marka, model veya plaka ara...")
        self._arac_arama.textChanged.connect(self.__arac_listesi_yenile)
        ara_row.addWidget(self._arac_arama, 1)
        hh.addLayout(ara_row)

        # Filtre chip'leri
        chip_row = QHBoxLayout()
        chip_row.setSpacing(6)
        self._arac_filtre = "Tümü"
        self._arac_chip_btn = {}
        for et in ["Tümü", "Eco", "Standart", "Premium", "VIP",
                   "Müsait", "Kirada", "Bakımda"]:
            b = QPushButton(et)
            b.setFixedHeight(32)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            b.setCheckable(True)
            b.clicked.connect(lambda _, e=et: self.__arac_chip_set(e))
            self._arac_chip_btn[et] = b
            chip_row.addWidget(b)
        chip_row.addStretch()
        hh.addLayout(chip_row)
        self.__arac_chip_stilleri()

        outer.addWidget(head_w)

        # ── Liste alanı ──────────────────────────────────
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(_scroll_style())

        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")
        body = QVBoxLayout(wrap)
        body.setContentsMargins(28, 18, 28, 28)
        body.setSpacing(10)

        self._arac_kart_lay = body
        body.addStretch()

        scroll.setWidget(wrap)
        outer.addWidget(scroll, 1)
        return page

    def __arac_chip_set(self, et):
        self._arac_filtre = et
        self.__arac_chip_stilleri()
        self.__arac_listesi_yenile()

    def __arac_chip_stilleri(self):
        for et, b in self._arac_chip_btn.items():
            aktif = (et == self._arac_filtre)
            b.setChecked(aktif)
            if aktif:
                b.setStyleSheet(
                    f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
                    f" border:none; border-radius:11px; padding:0 14px; }}"
                )
            else:
                b.setStyleSheet(
                    f"QPushButton {{ background:{CARD}; color:{TEXT2};"
                    f" border:1px solid {BORDER}; border-radius:11px; padding:0 14px; }}"
                    f"QPushButton:hover {{ border-color:{PRIMARY}; color:{PRIMARY}; }}"
                )

    def __arac_listesi_yenile(self):
        if not hasattr(self, "_arac_kart_lay"):
            return

        # Eski içeriği temizle (stretch hariç)
        while self._arac_kart_lay.count():
            it = self._arac_kart_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()

        araclar = self.backend.araclari_getir()
        # Filtre uygula
        et = self._arac_filtre
        sinif_map = {"Eco": "eco", "Standart": "standart",
                     "Premium": "premium", "VIP": "vip"}
        durum_map = {"Müsait": "musait", "Kirada": "kirada", "Bakımda": "bakim"}
        if et in sinif_map:
            araclar = [a for a in araclar if (a.sinif or "").lower() == sinif_map[et]]
        elif et in durum_map:
            araclar = [a for a in araclar if a.durum_arac == durum_map[et]]

        # Arama
        q = (self._arac_arama.text() or "").strip().lower()
        if q:
            def m(a):
                return (q in (a.marka or "").lower()
                        or q in (a.model or "").lower()
                        or q in _fake_plaka(a.arac_id).lower())
            araclar = [a for a in araclar if m(a)]

        if not araclar:
            empty = QLabel("Seçilen filtreye uygun araç bulunamadı.")
            empty.setFont(QFont("Segoe UI", 11))
            empty.setStyleSheet(f"color:{MUTED}; padding:32px; background:transparent;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._arac_kart_lay.addWidget(empty)
            self._arac_kart_lay.addStretch()
            return

        for a in araclar:
            self._arac_kart_lay.addWidget(self.__arac_kart(a))
        self._arac_kart_lay.addStretch()

    def __arac_kart(self, arac):
        from pricing import SINIF_FIYAT, KM_TARIFE, GUNLUK_TARIFE
        sinif = (arac.sinif or "standart").lower()
        is_elektrik = (arac.yakit or "").lower() in ("elektrik", "hibrit")
        durum = arac.durum_arac
        plaka = _fake_plaka(arac.arac_id)
        yakit_pct = _yakit_pct(arac.arac_id, sinif)
        yakit_d = _yakit_durum(yakit_pct)

        kart = QFrame()
        kart.setObjectName("ArKart")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        kart.setMinimumHeight(140)
        kart.setStyleSheet(
            f"QFrame#ArKart {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:14px; }}"
            f"QFrame#ArKart QLabel {{ background:transparent; border:none; }}"
            f"QFrame#ArKart:hover {{ border-color:{PRIMARY}; }}"
        )
        sh = QGraphicsDropShadowEffect(kart)
        sh.setOffset(0, 4); sh.setBlurRadius(14); sh.setColor(QColor(0, 0, 0, 110))
        kart.setGraphicsEffect(sh)

        kh = QHBoxLayout(kart)
        kh.setContentsMargins(16, 14, 16, 14)
        kh.setSpacing(16)

        # Görsel
        gor = QLabel()
        gor.setFixedSize(140, 100)
        gor.setAlignment(Qt.AlignmentFlag.AlignCenter)
        gor.setStyleSheet(
            f"background:{GLASS}; border:1px solid {BORDER_S}; border-radius:11px;"
        )
        path = gorsel_bul(arac)
        if path:
            px = QPixmap(path).scaled(
                138, 98,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            gor.setPixmap(px)
        else:
            gor.setText("🚗")
            gor.setFont(QFont("Segoe UI", 30))
            gor.setStyleSheet(
                f"background:{GLASS}; border:1px solid {BORDER_S};"
                f" border-radius:11px; color:{PRIMARY};"
            )
        kh.addWidget(gor)

        # Orta: bilgiler
        info = QVBoxLayout()
        info.setSpacing(4)

        # Üst: marka/model + plaka + sınıf + durum
        h1 = QHBoxLayout()
        h1.setSpacing(10)
        h1.addWidget(_lbl(f"{arac.marka} {arac.model}", bold=True, size=14))
        # Sınıf
        if sinif == "vip":
            sl = QLabel(f"  {sinif.upper()}  ")
            sl.setStyleSheet(
                f"background:#000; color:{PRIMARY};"
                f" border:1px solid {PRIMARY}; border-radius:8px;"
                f" padding:2px 8px; letter-spacing:1px;"
            )
        else:
            sl = QLabel(f"  {sinif.upper()}  ")
            sl.setStyleSheet(
                f"background:{SINIF_RENK[sinif]}; color:#0B0B0B;"
                f" border-radius:8px; padding:2px 8px; letter-spacing:1px;"
            )
        sl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        sl.setMinimumHeight(20)
        h1.addWidget(sl)

        # Durum chip
        durum_text = {"musait": "Müsait", "kirada": "Kirada", "bakim": "Bakımda"}.get(durum, durum)
        if durum == "musait":
            dl = QLabel(durum_text)
            dl.setStyleSheet(
                f"background:{PRIMARY}; color:#0B0B0B; border-radius:8px;"
                f" padding:2px 8px;"
            )
        elif durum == "bakim":
            dl = QLabel(durum_text)
            dl.setStyleSheet(
                f"background:transparent; color:{GOLD_SOFT};"
                f" border:1px solid {GOLD_SOFT}; border-radius:8px;"
                f" padding:2px 8px;"
            )
        else:
            dl = QLabel(durum_text)
            dl.setStyleSheet(
                f"background:{GLASS}; color:{MUTED};"
                f" border:1px solid {BORDER_S}; border-radius:8px;"
                f" padding:2px 8px;"
            )
        dl.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        dl.setMinimumHeight(20)
        h1.addWidget(dl)
        h1.addStretch()
        info.addLayout(h1)

        # Alt info: ID/plaka + km
        h2 = QHBoxLayout()
        h2.addWidget(_lbl(f"#{arac.arac_id}  •  🪪 {plaka}  •  {arac.kilometre:,} km",
                          size=10, color=TEXT2))
        h2.addStretch()
        info.addLayout(h2)

        # Yakıt satırı
        yakit_row = QHBoxLayout()
        yakit_row.setSpacing(8)
        y_ic = QLabel("🔋" if is_elektrik else "⛽")
        y_ic.setFont(QFont("Segoe UI", 11))
        y_ic.setStyleSheet(f"color:{PRIMARY};")
        yakit_row.addWidget(y_ic)
        yakit_row.addWidget(_lbl(f"%{yakit_pct}", bold=True, size=10))
        # Mini progress
        prog_back = QFrame()
        prog_back.setFixedSize(120, 5)
        prog_back.setStyleSheet(
            f"QFrame {{ background:{GLASS}; border:none; border-radius:3px; }}"
        )
        prog_fill = QFrame(prog_back)
        prog_fill.setStyleSheet(
            f"QFrame {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {GOLD_SOFT});"
            f" border:none; border-radius:3px; }}"
        )
        prog_fill.setGeometry(0, 0, int(120 * yakit_pct / 100), 5)
        yakit_row.addWidget(prog_back, 0, Qt.AlignmentFlag.AlignVCenter)
        yakit_row.addSpacing(4)
        yakit_row.addWidget(_lbl(yakit_d, size=9, color=MUTED))
        yakit_row.addStretch()
        info.addLayout(yakit_row)

        # Fiyat satırı
        saatlik = SINIF_FIYAT.get(sinif, 0)
        dk_f    = round(saatlik / 60, 2) if saatlik else 0
        km_f    = KM_TARIFE.get(sinif, 26.99)
        gunluk  = GUNLUK_TARIFE.get(sinif, 0)
        h3 = QHBoxLayout()
        h3.setSpacing(14)
        h3.addWidget(_lbl(f"{dk_f:,.2f} TL/dk", bold=True, size=10, color=PRIMARY))
        h3.addWidget(_lbl(f"+{km_f:,.2f} TL/km", size=10, color=TEXT2))
        h3.addWidget(_lbl(f"Günlük {gunluk:,.0f} TL", size=10, color=GOLD_SOFT))
        h3.addStretch()
        info.addLayout(h3)

        kh.addLayout(info, 1)

        # Sağ aksiyonlar
        btn_col = QVBoxLayout()
        btn_col.setSpacing(6)
        btn_duzen = QPushButton("✎  Düzenle")
        btn_duzen.setFixedHeight(32)
        btn_duzen.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_duzen.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        btn_duzen.setStyleSheet(
            f"QPushButton {{ background:transparent; color:{PRIMARY};"
            f" border:1.5px solid {PRIMARY}; border-radius:9px; padding:0 12px; }}"
            f"QPushButton:hover {{ background:{CARD2}; }}"
        )
        btn_duzen.clicked.connect(lambda _, a=arac: self.__arac_durum_dialog(a))
        btn_col.addWidget(btn_duzen)

        btn_bak = QPushButton("🛠  Bakım")
        btn_bak.setFixedHeight(32)
        btn_bak.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_bak.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        btn_bak.setStyleSheet(
            f"QPushButton {{ background:transparent; color:{GOLD_SOFT};"
            f" border:1.5px solid {GOLD_SOFT}; border-radius:9px; padding:0 12px; }}"
            f"QPushButton:hover {{ background:{CARD2}; }}"
        )
        btn_bak.clicked.connect(lambda _, a=arac: self.__arac_bakim_topla(a))
        btn_col.addWidget(btn_bak)

        btn_har = QPushButton("📍  Harita")
        btn_har.setFixedHeight(32)
        btn_har.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_har.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        btn_har.setStyleSheet(
            f"QPushButton {{ background:{GLASS}; color:{TEXT};"
            f" border:1px solid {BORDER}; border-radius:9px; padding:0 12px; }}"
            f"QPushButton:hover {{ border-color:{PRIMARY}; color:{PRIMARY}; }}"
        )
        btn_har.clicked.connect(lambda _, a=arac: self.__arac_haritada_goster(a))
        btn_col.addWidget(btn_har)

        btn_sil = QPushButton("✕  Sil")
        btn_sil.setFixedHeight(32)
        btn_sil.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_sil.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        btn_sil.setStyleSheet(
            f"QPushButton {{ background:transparent; color:{DANGER};"
            f" border:1.5px solid {DANGER}; border-radius:9px; padding:0 12px; }}"
            f"QPushButton:hover {{ background:{DANGER}; color:#0B0B0B; }}"
        )
        btn_sil.clicked.connect(lambda _, a=arac: self.__arac_sil_dialog(a))
        btn_col.addWidget(btn_sil)

        kh.addLayout(btn_col)
        return kart

    def __arac_haritada_goster(self, arac):
        if arac.enlem and arac.boylam:
            harita_ac(arac)
        else:
            QMessageBox.information(self, "Harita", "Bu araç için konum bilgisi yok.")

    def __arac_durum_dialog(self, arac):
        dlg = QDialog(self)
        dlg.setWindowTitle(f"{arac.arac_id} — Durum Değiştir")
        dlg.setMinimumWidth(320)
        dlg.setStyleSheet(
            f"QDialog {{ background:{CARD}; color:{TEXT}; }}"
            f"QDialog QLabel {{ background:transparent; border:none; }}"
        )
        v = QVBoxLayout(dlg)
        v.setContentsMargins(22, 20, 22, 20)
        v.setSpacing(12)
        v.addWidget(_lbl(f"{arac.marka} {arac.model}", bold=True, size=13))
        c = _combo(["musait", "kirada", "bakim"])
        # mevcut durum default
        idx = c.findText(arac.durum_arac)
        if idx >= 0: c.setCurrentIndex(idx)
        v.addWidget(c)
        h = QHBoxLayout()
        h.setSpacing(8); h.addStretch()
        ip = _btn_secondary("Vazgeç")
        ip.clicked.connect(dlg.reject)
        ok = _btn_primary("Uygula")
        ok.clicked.connect(dlg.accept)
        h.addWidget(ip); h.addWidget(ok)
        v.addLayout(h)
        if dlg.exec():
            self.backend.arac_durum_degistir(arac.arac_id, c.currentText())
            self.__arac_listesi_yenile()

    def __arac_bakim_topla(self, arac):
        cevap = QMessageBox.question(
            self, "Bakım",
            f"'{arac.marka} {arac.model}' aracını bakım moduna almak istiyor musunuz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if cevap == QMessageBox.StandardButton.Yes:
            self.backend.arac_durum_degistir(arac.arac_id, "bakim")
            self.__arac_listesi_yenile()

    def __arac_sil_dialog(self, arac):
        cevap = QMessageBox.question(
            self, "Sil",
            f"'{arac.arac_id}' aracını silmek istediğinizden emin misiniz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if cevap == QMessageBox.StandardButton.Yes:
            ok, msg = self.backend.arac_sil(arac.arac_id)
            QMessageBox.information(self, "Sonuç", msg)
            if ok:
                self.__arac_listesi_yenile()

    def __arac_ekle_dialog(self):
        from pricing import SINIF_LISTESI
        dlg = QDialog(self)
        dlg.setWindowTitle("Yeni Araç Ekle")
        dlg.setMinimumWidth(440)
        dlg.setStyleSheet(
            f"QDialog {{ background:{CARD}; color:{TEXT}; }}"
            f"QDialog QLabel {{ background:transparent; border:none; }}"
            f"QFormLayout QLabel {{ color:{TEXT2}; }}"
        )
        lay = QFormLayout(dlg)
        lay.setContentsMargins(24, 22, 24, 22)
        lay.setVerticalSpacing(10)

        f_id     = _input("A99")
        f_tur    = _combo(["Otomobil", "SUV"])
        f_marka  = _input("Toyota")
        f_model  = _input("Corolla")
        f_km     = _input("0")
        f_sinif  = _combo(SINIF_LISTESI)
        f_vites  = _combo(["Manuel", "Otomatik"])
        f_yakit  = _combo(["Benzin", "Dizel", "Hibrit", "Elektrik"])
        f_koltuk = _combo(["2", "4", "5", "7", "8"])
        f_enlem  = _input("41.0082")
        f_boylam = _input("28.9784")
        f_gorsel = _input("A1.jpg  (assets/araclar/ altındaki dosya adı)")

        for ad, w in [("Araç ID:", f_id), ("Tür:", f_tur),
                      ("Marka:", f_marka), ("Model:", f_model),
                      ("Km:", f_km), ("Sınıf:", f_sinif),
                      ("Vites:", f_vites), ("Yakıt:", f_yakit),
                      ("Koltuk:", f_koltuk), ("Enlem:", f_enlem),
                      ("Boylam:", f_boylam), ("Görsel:", f_gorsel)]:
            lay.addRow(ad, w)

        h = QHBoxLayout()
        h.setSpacing(8); h.addStretch()
        ip = _btn_secondary("Vazgeç")
        ip.clicked.connect(dlg.reject)
        ok = _btn_primary("Ekle")
        ok.clicked.connect(dlg.accept)
        h.addWidget(ip); h.addWidget(ok)
        lay.addRow(h)

        if dlg.exec():
            try: km = int(f_km.text() or 0)
            except: km = 0
            try: enlem = float(f_enlem.text()) if f_enlem.text().strip() else None
            except: enlem = None
            try: boylam = float(f_boylam.text()) if f_boylam.text().strip() else None
            except: boylam = None

            ok2, msg = self.backend.arac_ekle(
                f_id.text().strip(), f_tur.currentText(),
                f_marka.text().strip(), f_model.text().strip(),
                km, f_sinif.currentText(),
                vites=f_vites.currentText(), yakit=f_yakit.currentText(),
                koltuk=int(f_koltuk.currentText()),
                enlem=enlem, boylam=boylam,
                gorsel=f_gorsel.text().strip(),
            )
            if ok2:
                self.__arac_listesi_yenile()
            QMessageBox.information(self, "Sonuç", msg)

    # ════════════════════════════════════════════════════════
    #   KİRALAMA YÖNETİMİ
    # ════════════════════════════════════════════════════════
    def __kiralamalar_sayfasi(self):
        page = QWidget()
        page.setStyleSheet(f"background:{BG};")
        outer = QVBoxLayout(page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        head_w = QFrame()
        head_w.setStyleSheet(
            f"QFrame {{ background:{BG}; border-bottom:1px solid {BORDER_S}; }}"
            f"QFrame QLabel {{ background:transparent; border:none; }}"
        )
        hh = QVBoxLayout(head_w)
        hh.setContentsMargins(28, 22, 28, 18)
        hh.setSpacing(16)

        b_col = QVBoxLayout()
        b_col.setSpacing(2)
        b_col.addWidget(_lbl("Kiralama Yönetimi", bold=True, size=22))
        b_col.addWidget(_lbl(
            "Tüm kiralamaları izle ve aksiyon al.",
            size=11, color=MUTED,
        ))
        hh.addLayout(b_col)

        # Filtre chip'leri
        chip_row = QHBoxLayout()
        chip_row.setSpacing(6)
        self._kira_filtre = "Tümü"
        self._kira_chip_btn = {}
        for et in ["Tümü", "Aktif", "Tamamlandı", "Dakikalık", "Günlük"]:
            b = QPushButton(et)
            b.setFixedHeight(32)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            b.setCheckable(True)
            b.clicked.connect(lambda _, e=et: self.__kira_chip_set(e))
            self._kira_chip_btn[et] = b
            chip_row.addWidget(b)
        chip_row.addStretch()
        hh.addLayout(chip_row)
        self.__kira_chip_stilleri()
        outer.addWidget(head_w)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(_scroll_style())

        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")
        body = QVBoxLayout(wrap)
        body.setContentsMargins(28, 18, 28, 28)
        body.setSpacing(10)
        self._kira_kart_lay = body
        body.addStretch()
        scroll.setWidget(wrap)
        outer.addWidget(scroll, 1)
        return page

    def __kira_chip_set(self, et):
        self._kira_filtre = et
        self.__kira_chip_stilleri()
        self.__kiralama_listesi_yenile()

    def __kira_chip_stilleri(self):
        for et, b in self._kira_chip_btn.items():
            aktif = (et == self._kira_filtre)
            b.setChecked(aktif)
            if aktif:
                b.setStyleSheet(
                    f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
                    f" border:none; border-radius:11px; padding:0 14px; }}"
                )
            else:
                b.setStyleSheet(
                    f"QPushButton {{ background:{CARD}; color:{TEXT2};"
                    f" border:1px solid {BORDER}; border-radius:11px; padding:0 14px; }}"
                    f"QPushButton:hover {{ border-color:{PRIMARY}; color:{PRIMARY}; }}"
                )

    def __kiralama_listesi_yenile(self):
        if not hasattr(self, "_kira_kart_lay"):
            return

        while self._kira_kart_lay.count():
            it = self._kira_kart_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()

        kiralamalar = self.backend.tum_kiralamalar()
        et = self._kira_filtre
        if et == "Aktif":
            kiralamalar = [k for k in kiralamalar if k.aktif_mi]
        elif et == "Tamamlandı":
            kiralamalar = [k for k in kiralamalar if not k.aktif_mi]
        elif et == "Dakikalık":
            kiralamalar = [k for k in kiralamalar if (k.rental_type or "minute") == "minute"]
        elif et == "Günlük":
            kiralamalar = [k for k in kiralamalar if (k.rental_type or "minute") == "daily"]

        if not kiralamalar:
            empty = QLabel("Filtreye uygun kiralama yok.")
            empty.setFont(QFont("Segoe UI", 11))
            empty.setStyleSheet(f"color:{MUTED}; padding:32px; background:transparent;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._kira_kart_lay.addWidget(empty)
            self._kira_kart_lay.addStretch()
            return

        araclar = {a.arac_id: a for a in self.backend.araclari_getir()}
        for k in kiralamalar[:80]:
            arac = araclar.get(k.arac_id)
            self._kira_kart_lay.addWidget(self.__kiralama_kart(k, arac))
        self._kira_kart_lay.addStretch()

    def __kiralama_kart(self, k, arac):
        aktif = k.aktif_mi
        tip = (k.rental_type or "minute")

        # Süre hesabı
        sure_text = "—"
        try:
            bas = datetime.strptime(k.baslangic_saati, "%Y-%m-%d %H:%M:%S")
            bit = (datetime.strptime(k.bitis_saati, "%Y-%m-%d %H:%M:%S")
                   if k.bitis_saati else datetime.now())
            tot = max(0, int((bit - bas).total_seconds() // 60))
            saat = tot // 60; dk = tot % 60
            sure_text = f"{saat} sa {dk} dk" if saat else f"{dk} dk"
        except Exception:
            pass

        # Tahmini km
        if tip == "daily":
            tahmin_km = (k.gun_sayisi or 1) * 50
        else:
            try:
                bas = datetime.strptime(k.baslangic_saati, "%Y-%m-%d %H:%M:%S")
                bit = (datetime.strptime(k.bitis_saati, "%Y-%m-%d %H:%M:%S")
                       if k.bitis_saati else datetime.now())
                dks = (bit - bas).total_seconds() / 60.0
                tahmin_km = round(dks * 0.5, 1)
            except Exception:
                tahmin_km = 0

        plaka = _fake_plaka(k.arac_id)

        kart = QFrame()
        kart.setObjectName("KiKart")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        bcol = PRIMARY if aktif else BORDER_S
        bw = 1.5 if aktif else 1
        kart.setStyleSheet(
            f"QFrame#KiKart {{ background:{CARD};"
            f" border:{bw}px solid {bcol}; border-radius:14px; }}"
            f"QFrame#KiKart QLabel {{ background:transparent; border:none; }}"
        )
        sh = QGraphicsDropShadowEffect(kart)
        sh.setOffset(0, 4); sh.setBlurRadius(14); sh.setColor(QColor(0, 0, 0, 110))
        kart.setGraphicsEffect(sh)

        v = QVBoxLayout(kart)
        v.setContentsMargins(16, 14, 16, 14)
        v.setSpacing(8)

        # Üst satır
        h1 = QHBoxLayout()
        h1.setSpacing(10)
        h1.addWidget(_lbl(f"#{k.kiralama_id}", bold=True, size=11, color=PRIMARY))
        h1.addWidget(_lbl(f"{k.arac_bilgisi or '-'}", bold=True, size=12))
        h1.addWidget(_lbl(f"🪪 {plaka}", size=10, color=TEXT2))
        h1.addStretch()
        # Tip rozeti
        tip_lbl = QLabel("GÜNLÜK" if tip == "daily" else "DAKİKALIK")
        tip_lbl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        tip_lbl.setStyleSheet(
            f"background:transparent; color:{PRIMARY};"
            f" border:1px solid {PRIMARY}; border-radius:8px;"
            f" padding:2px 8px; letter-spacing:1px;"
        )
        tip_lbl.setMinimumHeight(20)
        h1.addWidget(tip_lbl)
        # Durum rozeti
        if aktif:
            dl = QLabel("AKTİF")
            dl.setStyleSheet(
                f"background:{PRIMARY}; color:#0B0B0B; border-radius:8px;"
                f" padding:2px 9px; letter-spacing:1px;"
            )
        else:
            dl = QLabel("TAMAMLANDI")
            dl.setStyleSheet(
                f"background:{GLASS}; color:{MUTED};"
                f" border:1px solid {BORDER_S}; border-radius:8px;"
                f" padding:2px 9px; letter-spacing:1px;"
            )
        dl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        dl.setMinimumHeight(20)
        h1.addWidget(dl)
        v.addLayout(h1)

        # Alt info satırları (3'lü grid)
        h2 = QGridLayout()
        h2.setHorizontalSpacing(20)
        h2.setVerticalSpacing(2)

        def kv(row, col, k_str, v_str, v_color=TEXT):
            kl = QLabel(k_str)
            kl.setFont(QFont("Segoe UI", 9))
            kl.setStyleSheet(f"color:{MUTED}; background:transparent;")
            vl = QLabel(v_str)
            vl.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            vl.setStyleSheet(f"color:{v_color}; background:transparent;")
            h2.addWidget(kl, row * 2, col)
            h2.addWidget(vl, row * 2 + 1, col)

        kv(0, 0, "Kullanıcı",  k.kullanici_adi or "-")
        kv(0, 1, "Başlangıç",  k.baslangic_saati or "-")
        kv(0, 2, "Bitiş",      k.bitis_saati or "—")
        kv(1, 0, "Süre",       sure_text)
        kv(1, 1, "Tahmini Km", f"{tahmin_km:.1f} km")

        ucret = (k.toplam_fiyat or 0)
        kv(1, 2, "Toplam Ücret", f"{ucret:,.2f} TL", PRIMARY)
        v.addLayout(h2)

        # Ödeme durumu + aksiyonlar
        h3 = QHBoxLayout()
        h3.setSpacing(8)
        if aktif:
            odeme_text = "Beklemede"
            odeme_color = MUTED
        elif (k.toplam_fiyat or 0) > 0:
            odeme_text = "Ödendi ✓"
            odeme_color = PRIMARY
        else:
            odeme_text = "Bekliyor"
            odeme_color = GOLD_SOFT
        ode_lbl = QLabel(f"💳  {odeme_text}")
        ode_lbl.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        ode_lbl.setStyleSheet(f"color:{odeme_color}; background:transparent;")
        h3.addWidget(ode_lbl)
        h3.addStretch()

        if aktif:
            b_bit = QPushButton("✓  Bitir")
            b_bit.setFixedHeight(30)
            b_bit.setCursor(Qt.CursorShape.PointingHandCursor)
            b_bit.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            b_bit.setStyleSheet(
                f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
                f" border:none; border-radius:9px; padding:0 14px; }}"
                f"QPushButton:hover {{ background:{GOLD_SOFT}; }}"
            )
            b_bit.clicked.connect(lambda _, kk=k: self.__kiralama_bitir(kk))
            h3.addWidget(b_bit)

            b_ip = QPushButton("✕  İptal")
            b_ip.setFixedHeight(30)
            b_ip.setCursor(Qt.CursorShape.PointingHandCursor)
            b_ip.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            b_ip.setStyleSheet(
                f"QPushButton {{ background:transparent; color:{DANGER};"
                f" border:1.5px solid {DANGER}; border-radius:9px; padding:0 14px; }}"
                f"QPushButton:hover {{ background:{DANGER}; color:#0B0B0B; }}"
            )
            b_ip.clicked.connect(lambda _, kk=k: self.__kiralama_iptal(kk))
            h3.addWidget(b_ip)
        else:
            b_det = QPushButton("Detay")
            b_det.setFixedHeight(30)
            b_det.setCursor(Qt.CursorShape.PointingHandCursor)
            b_det.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            b_det.setStyleSheet(
                f"QPushButton {{ background:transparent; color:{TEXT2};"
                f" border:1px solid {BORDER}; border-radius:9px; padding:0 14px; }}"
                f"QPushButton:hover {{ color:{PRIMARY}; border-color:{PRIMARY}; }}"
            )
            b_det.clicked.connect(lambda _, kk=k: self.__kiralama_detay_goster(kk))
            h3.addWidget(b_det)

        v.addLayout(h3)
        return kart

    def __kiralama_bitir(self, k):
        cevap = QMessageBox.question(
            self, "Bitir",
            f"#{k.kiralama_id} no'lu kiralamayı bitirmek istiyor musunuz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if cevap != QMessageBox.StandardButton.Yes: return
        ok, _ = self.backend.kiralama_bitir(k.arac_id, ek_km=0)
        if ok:
            QMessageBox.information(self, "Tamamlandı", "Kiralama sonlandırıldı.")
            self.__kiralama_listesi_yenile()

    def __kiralama_iptal(self, k):
        cevap = QMessageBox.question(
            self, "İptal",
            f"#{k.kiralama_id} no'lu kiralamayı iptal etmek istiyor musunuz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if cevap != QMessageBox.StandardButton.Yes: return
        ok, msg = self.backend.kiralama_iptal(k.kiralama_id)
        QMessageBox.information(self, "Sonuç", msg)
        if ok: self.__kiralama_listesi_yenile()

    # ════════════════════════════════════════════════════════
    #   KULLANICILAR
    # ════════════════════════════════════════════════════════
    def __kullanicilar_sayfasi(self):
        page = QWidget()
        page.setStyleSheet(f"background:{BG};")
        outer = QVBoxLayout(page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        head_w = QFrame()
        head_w.setStyleSheet(
            f"QFrame {{ background:{BG}; border-bottom:1px solid {BORDER_S}; }}"
            f"QFrame QLabel {{ background:transparent; border:none; }}"
        )
        hh = QVBoxLayout(head_w)
        hh.setContentsMargins(28, 22, 28, 18)
        hh.setSpacing(16)

        b_col = QVBoxLayout()
        b_col.setSpacing(2)
        b_col.addWidget(_lbl("Kullanıcılar", bold=True, size=22))
        b_col.addWidget(_lbl(
            "Müşteri tabanını yönet — harcama, kiralama ve durum.",
            size=11, color=MUTED,
        ))
        hh.addLayout(b_col)

        # Yeni kullanıcı kartı
        eklem_kart = _kart("EklemKart")
        e = QVBoxLayout(eklem_kart)
        e.setContentsMargins(20, 18, 20, 18)
        e.setSpacing(10)
        e.addWidget(_lbl("Yeni Kullanıcı Ekle", bold=True, size=13))

        f_row = QHBoxLayout()
        f_row.setSpacing(10)
        self._kull_inp_id    = _input("ID  (örn. K5)")
        self._kull_inp_ad    = _input("Ad Soyad")
        self._kull_inp_ehl   = _input("Ehliyet No")
        self._kull_inp_kulad = _input("Kullanıcı Adı")
        self._kull_inp_sifre = _input("Şifre")
        self._kull_inp_sifre.setEchoMode(QLineEdit.EchoMode.Password)
        for w, st in [(self._kull_inp_id, 1), (self._kull_inp_ad, 2),
                      (self._kull_inp_ehl, 1), (self._kull_inp_kulad, 1),
                      (self._kull_inp_sifre, 1)]:
            f_row.addWidget(w, st)
        b_ekle = _btn_primary("＋  Ekle")
        b_ekle.clicked.connect(self.__kullanici_ekle)
        f_row.addWidget(b_ekle)
        e.addLayout(f_row)

        self._kull_mesaj = QLabel("")
        self._kull_mesaj.setFont(QFont("Segoe UI", 9))
        self._kull_mesaj.setStyleSheet("background:transparent;")
        e.addWidget(self._kull_mesaj)
        hh.addWidget(eklem_kart)

        outer.addWidget(head_w)

        # Liste
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(_scroll_style())

        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")
        body = QVBoxLayout(wrap)
        body.setContentsMargins(28, 18, 28, 28)
        body.setSpacing(10)
        self._kull_kart_lay = body
        body.addStretch()
        scroll.setWidget(wrap)
        outer.addWidget(scroll, 1)
        return page

    def __kullanici_listesi_yenile(self):
        if not hasattr(self, "_kull_kart_lay"):
            return
        while self._kull_kart_lay.count():
            it = self._kull_kart_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()

        kullanicilar = self.backend.kullanicilari_getir()
        harcama = self.backend.kullanici_harcama_toplamlari() or {}
        tum_kira = self.backend.tum_kiralamalar()

        # her kullanıcı için kiralama sayısı + son tarihi
        kira_say = {}
        son_tarih = {}
        for k in tum_kira:
            uid = k.kullanici_id
            kira_say[uid] = kira_say.get(uid, 0) + 1
            if uid not in son_tarih or (k.baslangic_saati and k.baslangic_saati > son_tarih[uid]):
                son_tarih[uid] = k.baslangic_saati

        if not kullanicilar:
            empty = QLabel("Kayıtlı kullanıcı yok.")
            empty.setFont(QFont("Segoe UI", 11))
            empty.setStyleSheet(f"color:{MUTED}; padding:32px; background:transparent;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._kull_kart_lay.addWidget(empty)
            self._kull_kart_lay.addStretch()
            return

        for u in kullanicilar:
            self._kull_kart_lay.addWidget(self.__kullanici_kart(
                u, harcama.get(u.kullanici_id, 0),
                kira_say.get(u.kullanici_id, 0),
                son_tarih.get(u.kullanici_id),
            ))
        self._kull_kart_lay.addStretch()

    def __kullanici_kart(self, u, harcama_total, kira_count, son_tarih):
        # Üyelik tipi
        is_premium = harcama_total >= 5000 or kira_count >= 5
        # Aktiflik (demo: hash-based)
        aktif = (_md5_int(u.kullanici_id, 7) % 5) != 0

        kart = QFrame()
        kart.setObjectName("KuKart")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        kart.setStyleSheet(
            f"QFrame#KuKart {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:14px; }}"
            f"QFrame#KuKart QLabel {{ background:transparent; border:none; }}"
            f"QFrame#KuKart:hover {{ border-color:{PRIMARY}; }}"
        )
        sh = QGraphicsDropShadowEffect(kart)
        sh.setOffset(0, 4); sh.setBlurRadius(14); sh.setColor(QColor(0, 0, 0, 110))
        kart.setGraphicsEffect(sh)

        h = QHBoxLayout(kart)
        h.setContentsMargins(16, 14, 16, 14)
        h.setSpacing(14)

        # Avatar
        initials = "".join(w[0].upper() for w in (u.ad or "K").split()[:2]) or "K"
        av = QLabel(initials)
        av.setFixedSize(54, 54)
        av.setAlignment(Qt.AlignmentFlag.AlignCenter)
        av.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        if is_premium:
            av.setStyleSheet(
                f"background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
                f"stop:0 {PRIMARY}, stop:1 {PRIM2});"
                f" color:#0B0B0B; border-radius:27px;"
            )
        else:
            av.setStyleSheet(
                f"background:{GLASS}; color:{TEXT}; border:1px solid {BORDER};"
                f" border-radius:27px;"
            )
        h.addWidget(av)

        # Bilgi sütunu
        info = QVBoxLayout()
        info.setSpacing(3)
        # Üst: ad + üyelik + durum
        nm_row = QHBoxLayout()
        nm_row.setSpacing(8)
        nm_row.addWidget(_lbl(u.ad or "-", bold=True, size=13))
        if is_premium:
            up = QLabel("Premium")
            up.setStyleSheet(
                f"background:{PRIMARY}; color:#0B0B0B; border-radius:8px;"
                f" padding:1px 8px;"
            )
        else:
            up = QLabel("Standart")
            up.setStyleSheet(
                f"background:{GLASS}; color:{TEXT2}; border:1px solid {BORDER};"
                f" border-radius:8px; padding:1px 8px;"
            )
        up.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        up.setMinimumHeight(18)
        nm_row.addWidget(up)
        if aktif:
            ad_lbl = QLabel("● Aktif")
            ad_lbl.setStyleSheet(
                f"color:{PRIMARY}; background:transparent;"
            )
        else:
            ad_lbl = QLabel("● Pasif")
            ad_lbl.setStyleSheet(
                f"color:{MUTED}; background:transparent;"
            )
        ad_lbl.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        nm_row.addWidget(ad_lbl)
        nm_row.addStretch()
        info.addLayout(nm_row)

        # ID + telefon + ehliyet
        info.addWidget(_lbl(
            f"#{u.kullanici_id}  •  📞 {u.telefon or '—'}  •  🪪 {u.ehliyet_no}",
            size=10, color=TEXT2,
        ))

        # İstatistikler
        stat_row = QHBoxLayout()
        stat_row.setSpacing(20)

        def stat(et, v):
            cl = QVBoxLayout()
            cl.setSpacing(0)
            cl.addWidget(_lbl(et, size=9, color=MUTED))
            cl.addWidget(_lbl(v, bold=True, size=11, color=TEXT))
            return cl

        stat_row.addLayout(stat("Toplam Harcama", f"{harcama_total:,.2f} TL"))
        stat_row.addLayout(stat("Kiralama",       f"{kira_count}"))
        stat_row.addLayout(stat("Son Kiralama",   son_tarih or "—"))
        stat_row.addStretch()
        info.addLayout(stat_row)

        h.addLayout(info, 1)

        # Aksiyonlar
        btn_col = QVBoxLayout()
        btn_col.setSpacing(6)
        b_det = QPushButton("Detay")
        b_det.setFixedHeight(30)
        b_det.setCursor(Qt.CursorShape.PointingHandCursor)
        b_det.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        b_det.setStyleSheet(
            f"QPushButton {{ background:transparent; color:{PRIMARY};"
            f" border:1.5px solid {PRIMARY}; border-radius:9px; padding:0 14px; }}"
            f"QPushButton:hover {{ background:{CARD2}; }}"
        )
        b_det.clicked.connect(lambda _, uu=u: self.__kullanici_detay_goster(uu))
        btn_col.addWidget(b_det)

        b_eng = QPushButton("Engelle" if aktif else "Aktif Et")
        b_eng.setFixedHeight(30)
        b_eng.setCursor(Qt.CursorShape.PointingHandCursor)
        b_eng.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        if aktif:
            b_eng.setStyleSheet(
                f"QPushButton {{ background:transparent; color:{DANGER};"
                f" border:1.5px solid {DANGER}; border-radius:9px; padding:0 14px; }}"
                f"QPushButton:hover {{ background:{DANGER}; color:#0B0B0B; }}"
            )
        else:
            b_eng.setStyleSheet(
                f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
                f" border:none; border-radius:9px; padding:0 14px; }}"
                f"QPushButton:hover {{ background:{GOLD_SOFT}; }}"
            )
        b_eng.clicked.connect(
            lambda _, uu=u, ak=aktif: self.__kullanici_engelle(uu, ak)
        )
        btn_col.addWidget(b_eng)
        h.addLayout(btn_col)
        return kart

    def __kullanici_detay_goster(self, u):
        QMessageBox.information(
            self, f"Kullanıcı: {u.ad}",
            f"ID: {u.kullanici_id}\n"
            f"Ad: {u.ad}\n"
            f"Ehliyet No: {u.ehliyet_no}\n"
            f"Telefon: {u.telefon or '—'}",
        )

    def __kullanici_engelle(self, u, aktif):
        QMessageBox.information(
            self, "Bilgi",
            f"'{u.ad}' " + ("engellendi (demo)." if aktif else "tekrar aktif edildi (demo).")
        )

    # ════════════════════════════════════════════════════════
    #   HASAR BİLDİRİMLERİ
    # ════════════════════════════════════════════════════════
    def __hasar_sayfasi(self):
        page = QWidget()
        page.setStyleSheet(f"background:{BG};")
        outer = QVBoxLayout(page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        head_w = QFrame()
        head_w.setStyleSheet(
            f"QFrame {{ background:{BG}; border-bottom:1px solid {BORDER_S}; }}"
            f"QFrame QLabel {{ background:transparent; border:none; }}"
        )
        hh = QVBoxLayout(head_w)
        hh.setContentsMargins(28, 22, 28, 18)
        hh.setSpacing(16)

        b_col = QVBoxLayout()
        b_col.setSpacing(2)
        b_col.addWidget(_lbl("Hasar Bildirimleri", bold=True, size=22))
        b_col.addWidget(_lbl(
            "Müşterilerden gelen hasar kayıtlarını yönet — incele, çöz, takip et.",
            size=11, color=MUTED,
        ))
        hh.addLayout(b_col)

        # Filtre chip'leri
        chip_row = QHBoxLayout()
        chip_row.setSpacing(6)
        self._hasar_filtre = "Tümü"
        self._hasar_chip_btn = {}
        for et in ["Tümü", "Açık", "İnceleniyor", "Çözüldü"]:
            b = QPushButton(et)
            b.setFixedHeight(32)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            b.setCheckable(True)
            b.clicked.connect(lambda _, e=et: self.__hasar_chip_set(e))
            self._hasar_chip_btn[et] = b
            chip_row.addWidget(b)
        chip_row.addStretch()
        hh.addLayout(chip_row)
        self.__hasar_chip_stilleri()
        outer.addWidget(head_w)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(_scroll_style())

        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")
        body = QVBoxLayout(wrap)
        body.setContentsMargins(28, 18, 28, 28)
        body.setSpacing(10)
        self._hasar_kart_lay = body
        body.addStretch()
        scroll.setWidget(wrap)
        outer.addWidget(scroll, 1)
        return page

    def __hasar_chip_set(self, et):
        self._hasar_filtre = et
        self.__hasar_chip_stilleri()
        self.__hasar_listesi_yenile()

    def __hasar_chip_stilleri(self):
        for et, b in self._hasar_chip_btn.items():
            aktif = (et == self._hasar_filtre)
            b.setChecked(aktif)
            if aktif:
                b.setStyleSheet(
                    f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
                    f" border:none; border-radius:11px; padding:0 14px; }}"
                )
            else:
                b.setStyleSheet(
                    f"QPushButton {{ background:{CARD}; color:{TEXT2};"
                    f" border:1px solid {BORDER}; border-radius:11px; padding:0 14px; }}"
                    f"QPushButton:hover {{ border-color:{PRIMARY}; color:{PRIMARY}; }}"
                )

    def __hasar_listesi_yenile(self):
        if not hasattr(self, "_hasar_kart_lay"):
            return
        while self._hasar_kart_lay.count():
            it = self._hasar_kart_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()

        et = self._hasar_filtre
        durum_map = {"Açık": "acik", "İnceleniyor": "inceleniyor",
                     "Çözüldü": "cozuldu"}
        durum = durum_map.get(et)
        hasarlar = self.backend.hasarlar(durum=durum)

        if not hasarlar:
            empty = QLabel("Filtreye uygun hasar kaydı yok.")
            empty.setFont(QFont("Segoe UI", 11))
            empty.setStyleSheet(f"color:{MUTED}; padding:32px; background:transparent;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._hasar_kart_lay.addWidget(empty)
            self._hasar_kart_lay.addStretch()
            return

        for h in hasarlar:
            self._hasar_kart_lay.addWidget(self.__hasar_kart(h))
        self._hasar_kart_lay.addStretch()

    def __hasar_kart(self, h):
        durum = h.durum
        kart = QFrame()
        kart.setObjectName("HasKart")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        if durum == "acik":
            bcol, bw = PRIMARY, 1.5
        elif durum == "inceleniyor":
            bcol, bw = GOLD_SOFT, 1
        else:
            bcol, bw = BORDER_S, 1
        kart.setStyleSheet(
            f"QFrame#HasKart {{ background:{CARD};"
            f" border:{bw}px solid {bcol}; border-radius:14px; }}"
            f"QFrame#HasKart QLabel {{ background:transparent; border:none; }}"
        )
        sh = QGraphicsDropShadowEffect(kart)
        sh.setOffset(0, 4); sh.setBlurRadius(14); sh.setColor(QColor(0, 0, 0, 110))
        kart.setGraphicsEffect(sh)

        v = QVBoxLayout(kart)
        v.setContentsMargins(16, 14, 16, 14)
        v.setSpacing(8)

        # Üst satır
        h1 = QHBoxLayout()
        h1.setSpacing(10)
        h1.addWidget(_lbl(f"#{h.id}", bold=True, size=11, color=PRIMARY))
        h1.addWidget(_lbl(h.arac_bilgisi or h.arac_id, bold=True, size=12))
        h1.addStretch()

        durum_text = {"acik": "AÇIK", "inceleniyor": "İNCELENİYOR",
                     "cozuldu": "ÇÖZÜLDÜ"}.get(durum, durum.upper())
        if durum == "acik":
            dl = QLabel(durum_text)
            dl.setStyleSheet(
                f"background:{PRIMARY}; color:#0B0B0B; border-radius:8px;"
                f" padding:2px 9px; letter-spacing:1px;"
            )
        elif durum == "inceleniyor":
            dl = QLabel(durum_text)
            dl.setStyleSheet(
                f"background:transparent; color:{GOLD_SOFT};"
                f" border:1px solid {GOLD_SOFT}; border-radius:8px;"
                f" padding:2px 9px; letter-spacing:1px;"
            )
        else:
            dl = QLabel(durum_text)
            dl.setStyleSheet(
                f"background:{GLASS}; color:{MUTED};"
                f" border:1px solid {BORDER_S}; border-radius:8px;"
                f" padding:2px 9px; letter-spacing:1px;"
            )
        dl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        dl.setMinimumHeight(20)
        h1.addWidget(dl)
        v.addLayout(h1)

        # Kullanıcı + tarih
        v.addWidget(_lbl(
            f"👤  {h.kullanici_adi or h.kullanici_id}   •   📅 {h.tarih}",
            size=10, color=TEXT2,
        ))

        # Açıklama
        ac = QLabel(h.aciklama)
        ac.setFont(QFont("Segoe UI", 11))
        ac.setStyleSheet(f"color:{TEXT};")
        ac.setWordWrap(True)
        v.addWidget(ac)

        if h.gorsel:
            ek = QLabel(f"📎  {h.gorsel.split('/')[-1].split(chr(92))[-1]}")
            ek.setFont(QFont("Segoe UI", 9))
            ek.setStyleSheet(f"color:{MUTED};")
            v.addWidget(ek)

        # Aksiyonlar (cozuldu değilse)
        if durum != "cozuldu":
            btn_row = QHBoxLayout()
            btn_row.setSpacing(8)
            btn_row.addStretch()
            if durum == "acik":
                inc = QPushButton("İncelemeye Al")
                inc.setFixedHeight(32)
                inc.setCursor(Qt.CursorShape.PointingHandCursor)
                inc.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                inc.setStyleSheet(
                    f"QPushButton {{ background:transparent; color:{GOLD_SOFT};"
                    f" border:1.5px solid {GOLD_SOFT}; border-radius:9px;"
                    f" padding:0 14px; }}"
                    f"QPushButton:hover {{ background:{CARD2}; }}"
                )
                inc.clicked.connect(lambda _, hh=h: self.__hasar_durum(hh.id, "inceleniyor"))
                btn_row.addWidget(inc)

            cz = QPushButton("✓  Çözüldü")
            cz.setFixedHeight(32)
            cz.setCursor(Qt.CursorShape.PointingHandCursor)
            cz.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            cz.setStyleSheet(
                f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
                f" border:none; border-radius:9px; padding:0 14px; }}"
                f"QPushButton:hover {{ background:{GOLD_SOFT}; }}"
            )
            cz.clicked.connect(lambda _, hh=h: self.__hasar_durum(hh.id, "cozuldu"))
            btn_row.addWidget(cz)
            v.addLayout(btn_row)
        return kart

    def __hasar_durum(self, hasar_id, yeni_durum):
        self.backend.hasar_durum_degistir(hasar_id, yeni_durum)
        self.__hasar_listesi_yenile()

    # ════════════════════════════════════════════════════════
    #   ÖDEME GEÇMİŞİ
    # ════════════════════════════════════════════════════════
    def __odeme_sayfasi(self):
        page = QWidget()
        page.setStyleSheet(f"background:{BG};")
        outer = QVBoxLayout(page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        head_w = QFrame()
        head_w.setStyleSheet(
            f"QFrame {{ background:{BG}; border-bottom:1px solid {BORDER_S}; }}"
            f"QFrame QLabel {{ background:transparent; border:none; }}"
        )
        hh = QVBoxLayout(head_w)
        hh.setContentsMargins(28, 22, 28, 18)
        hh.setSpacing(16)

        b_col = QVBoxLayout()
        b_col.setSpacing(2)
        b_col.addWidget(_lbl("Ödeme Geçmişi", bold=True, size=22))
        b_col.addWidget(_lbl(
            "Tüm ödeme kayıtları — durum, kart ve fatura takibi.",
            size=11, color=MUTED,
        ))
        hh.addLayout(b_col)

        # Üst özet kartları
        ozet_row = QHBoxLayout()
        ozet_row.setSpacing(12)
        self._od_ozet_lay = ozet_row
        hh.addLayout(ozet_row)

        # Filtre chip'leri
        chip_row = QHBoxLayout()
        chip_row.setSpacing(6)
        self._odeme_filtre = "Tümü"
        self._odeme_chip_btn = {}
        for et in ["Tümü", "Ödendi", "Bekleyen"]:
            b = QPushButton(et)
            b.setFixedHeight(32)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            b.setCheckable(True)
            b.clicked.connect(lambda _, e=et: self.__odeme_chip_set(e))
            self._odeme_chip_btn[et] = b
            chip_row.addWidget(b)
        chip_row.addStretch()
        hh.addLayout(chip_row)
        self.__odeme_chip_stilleri()
        outer.addWidget(head_w)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(_scroll_style())

        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")
        body = QVBoxLayout(wrap)
        body.setContentsMargins(28, 18, 28, 28)
        body.setSpacing(10)
        self._odeme_kart_lay = body
        body.addStretch()
        scroll.setWidget(wrap)
        outer.addWidget(scroll, 1)
        return page

    def __odeme_chip_set(self, et):
        self._odeme_filtre = et
        self.__odeme_chip_stilleri()
        self.__odeme_listesi_yenile()

    def __odeme_chip_stilleri(self):
        for et, b in self._odeme_chip_btn.items():
            aktif = (et == self._odeme_filtre)
            b.setChecked(aktif)
            if aktif:
                b.setStyleSheet(
                    f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
                    f" border:none; border-radius:11px; padding:0 14px; }}"
                )
            else:
                b.setStyleSheet(
                    f"QPushButton {{ background:{CARD}; color:{TEXT2};"
                    f" border:1px solid {BORDER}; border-radius:11px; padding:0 14px; }}"
                    f"QPushButton:hover {{ border-color:{PRIMARY}; color:{PRIMARY}; }}"
                )

    def __odeme_listesi_yenile(self):
        if not hasattr(self, "_odeme_kart_lay"):
            return
        # Liste temizle
        while self._odeme_kart_lay.count():
            it = self._odeme_kart_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()

        # Tüm tamamlanmış kiralamalardan ödeme kaydı çıkar
        kira = [k for k in self.backend.tum_kiralamalar() if not k.aktif_mi]

        # Üst özet kartları yenile
        if hasattr(self, "_od_ozet_lay"):
            while self._od_ozet_lay.count():
                it = self._od_ozet_lay.takeAt(0)
                if it.widget(): it.widget().deleteLater()
            odenen = sum(1 for k in kira if k.payment_status == "paid")
            bekleyen = sum(1 for k in kira if k.payment_status != "paid")
            top_paid = sum((k.toplam_fiyat or 0) for k in kira
                           if k.payment_status == "paid")
            top_pend = sum((k.toplam_fiyat or 0) for k in kira
                           if k.payment_status != "paid")
            for ad, deger, renk in [
                ("Toplam Ödeme",  f"{len(kira)}",        PRIMARY),
                ("Ödendi",         f"{odenen}",           PRIMARY),
                ("Bekleyen",       f"{bekleyen}",         GOLD_SOFT),
                ("Tahsilat",       f"{top_paid:,.0f} TL", PRIMARY),
                ("Bekleyen Tutar", f"{top_pend:,.0f} TL", GOLD_SOFT),
            ]:
                k = QFrame()
                k.setStyleSheet(
                    f"QFrame {{ background:{CARD}; border:1px solid {BORDER_S};"
                    f" border-radius:11px; }}"
                    f"QFrame QLabel {{ background:transparent; border:none; }}"
                )
                k.setMinimumHeight(72)
                kv = QVBoxLayout(k)
                kv.setContentsMargins(14, 10, 14, 10)
                kv.setSpacing(2)
                v_lbl = QLabel(deger)
                v_lbl.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
                v_lbl.setStyleSheet(f"color:{renk};")
                kv.addWidget(v_lbl)
                kv.addWidget(_lbl(ad, size=9, color=MUTED))
                self._od_ozet_lay.addWidget(k, 1)

        # Filtre uygula
        et = self._odeme_filtre
        if et == "Ödendi":
            kira = [k for k in kira if k.payment_status == "paid"]
        elif et == "Bekleyen":
            kira = [k for k in kira if k.payment_status != "paid"]

        if not kira:
            empty = QLabel("Filtreye uygun ödeme kaydı yok.")
            empty.setFont(QFont("Segoe UI", 11))
            empty.setStyleSheet(f"color:{MUTED}; padding:32px; background:transparent;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._odeme_kart_lay.addWidget(empty)
            self._odeme_kart_lay.addStretch()
            return

        for k in kira[:80]:
            self._odeme_kart_lay.addWidget(self.__odeme_kart(k))
        self._odeme_kart_lay.addStretch()

    def __odeme_kart(self, k):
        odendi = (k.payment_status == "paid")
        kart = QFrame()
        kart.setObjectName("OdKart")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        kart.setStyleSheet(
            f"QFrame#OdKart {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:14px; }}"
            f"QFrame#OdKart QLabel {{ background:transparent; border:none; }}"
        )
        sh = QGraphicsDropShadowEffect(kart)
        sh.setOffset(0, 4); sh.setBlurRadius(14); sh.setColor(QColor(0, 0, 0, 110))
        kart.setGraphicsEffect(sh)

        h = QHBoxLayout(kart)
        h.setContentsMargins(16, 14, 16, 14)
        h.setSpacing(14)

        ic = QLabel("💳" if odendi else "⏳")
        ic.setFixedSize(40, 40)
        ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ic.setFont(QFont("Segoe UI", 14))
        ic.setStyleSheet(
            f"background:{GLASS}; color:{PRIMARY}; border-radius:11px;"
        )
        h.addWidget(ic)

        col = QVBoxLayout()
        col.setSpacing(2)
        h_row = QHBoxLayout()
        h_row.setSpacing(8)
        h_row.addWidget(_lbl(f"#{k.kiralama_id}", bold=True, size=11, color=PRIMARY))
        h_row.addWidget(_lbl(k.arac_bilgisi or k.arac_id, bold=True, size=12))
        h_row.addStretch()
        col.addLayout(h_row)

        col.addWidget(_lbl(
            f"👤 {k.kullanici_adi}  •  📅 {k.bitis_saati or k.baslangic_saati}",
            size=10, color=MUTED,
        ))

        tip_text = ("Günlük" if (k.rental_type or "minute") == "daily"
                    else "Dakikalık")
        col.addWidget(_lbl(f"💼 {tip_text} kiralama  •  💳 {k.payment_method or '—'}",
                           size=10, color=TEXT2))
        h.addLayout(col, 1)

        # Sağ: tutar + durum
        right_col = QVBoxLayout()
        right_col.setSpacing(4)
        right_col.setAlignment(Qt.AlignmentFlag.AlignRight)
        tutar = QLabel(f"{(k.toplam_fiyat or 0):,.2f} TL")
        tutar.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        tutar.setStyleSheet(f"color:{PRIMARY};")
        right_col.addWidget(tutar, 0, Qt.AlignmentFlag.AlignRight)

        if odendi:
            dl = QLabel("✓ Ödendi")
            dl.setStyleSheet(
                f"background:{PRIMARY}; color:#0B0B0B;"
                f" border-radius:8px; padding:2px 9px;"
            )
        else:
            dl = QLabel("⏳ Bekliyor")
            dl.setStyleSheet(
                f"background:transparent; color:{PRIMARY};"
                f" border:1px solid {PRIMARY}; border-radius:8px;"
                f" padding:2px 9px;"
            )
        dl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        dl.setMinimumHeight(20)
        right_col.addWidget(dl, 0, Qt.AlignmentFlag.AlignRight)
        h.addLayout(right_col)
        return kart

    # ════════════════════════════════════════════════════════
    #   DESTEK TALEPLERİ
    # ════════════════════════════════════════════════════════
    def __destek_sayfasi(self):
        page = QWidget()
        page.setStyleSheet(f"background:{BG};")
        outer = QVBoxLayout(page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        head_w = QFrame()
        head_w.setStyleSheet(
            f"QFrame {{ background:{BG}; border-bottom:1px solid {BORDER_S}; }}"
            f"QFrame QLabel {{ background:transparent; border:none; }}"
        )
        hh = QVBoxLayout(head_w)
        hh.setContentsMargins(28, 22, 28, 18)
        hh.setSpacing(16)

        b_col = QVBoxLayout()
        b_col.setSpacing(2)
        b_col.addWidget(_lbl("Destek Talepleri", bold=True, size=22))
        b_col.addWidget(_lbl(
            "Müşteri taleplerini yönetin — yanıtla, çöz, takip et.",
            size=11, color=MUTED,
        ))
        hh.addLayout(b_col)

        # Filtre chip'leri
        chip_row = QHBoxLayout()
        chip_row.setSpacing(6)
        self._destek_filtre = "Tümü"
        self._destek_chip_btn = {}
        for et in ["Tümü", "Açık", "Çözüldü"]:
            b = QPushButton(et)
            b.setFixedHeight(32)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            b.setCheckable(True)
            b.clicked.connect(lambda _, e=et: self.__destek_chip_set(e))
            self._destek_chip_btn[et] = b
            chip_row.addWidget(b)
        chip_row.addStretch()
        hh.addLayout(chip_row)
        self.__destek_chip_stilleri()

        outer.addWidget(head_w)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(_scroll_style())

        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")
        body = QVBoxLayout(wrap)
        body.setContentsMargins(28, 18, 28, 28)
        body.setSpacing(10)
        self._destek_kart_lay = body
        body.addStretch()
        scroll.setWidget(wrap)
        outer.addWidget(scroll, 1)
        return page

    def __destek_chip_set(self, et):
        self._destek_filtre = et
        self.__destek_chip_stilleri()
        self.__destek_listesi_yenile()

    def __destek_chip_stilleri(self):
        for et, b in self._destek_chip_btn.items():
            aktif = (et == self._destek_filtre)
            b.setChecked(aktif)
            if aktif:
                b.setStyleSheet(
                    f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
                    f" border:none; border-radius:11px; padding:0 14px; }}"
                )
            else:
                b.setStyleSheet(
                    f"QPushButton {{ background:{CARD}; color:{TEXT2};"
                    f" border:1px solid {BORDER}; border-radius:11px; padding:0 14px; }}"
                    f"QPushButton:hover {{ border-color:{PRIMARY}; color:{PRIMARY}; }}"
                )

    def __destek_listesi_yenile(self):
        if not hasattr(self, "_destek_kart_lay"):
            return
        while self._destek_kart_lay.count():
            it = self._destek_kart_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()

        et = self._destek_filtre
        durum = None
        if et == "Açık":     durum = "acik"
        elif et == "Çözüldü": durum = "cozuldu"
        talepler = self.backend.destek_talepleri(durum=durum)

        if not talepler:
            empty = QLabel("Filtreye uygun destek talebi yok.")
            empty.setFont(QFont("Segoe UI", 11))
            empty.setStyleSheet(f"color:{MUTED}; padding:32px; background:transparent;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._destek_kart_lay.addWidget(empty)
            self._destek_kart_lay.addStretch()
            return

        for t in talepler:
            self._destek_kart_lay.addWidget(self.__destek_kart(t))
        self._destek_kart_lay.addStretch()

    def __destek_kart(self, t):
        acik = (t.durum == "acik")
        kart = QFrame()
        kart.setObjectName("DesKart")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        bcol = PRIMARY if acik else BORDER_S
        bw = 1.5 if acik else 1
        kart.setStyleSheet(
            f"QFrame#DesKart {{ background:{CARD};"
            f" border:{bw}px solid {bcol}; border-radius:14px; }}"
            f"QFrame#DesKart QLabel {{ background:transparent; border:none; }}"
        )
        sh = QGraphicsDropShadowEffect(kart)
        sh.setOffset(0, 4); sh.setBlurRadius(14); sh.setColor(QColor(0, 0, 0, 110))
        kart.setGraphicsEffect(sh)

        v = QVBoxLayout(kart)
        v.setContentsMargins(16, 14, 16, 14)
        v.setSpacing(8)

        # Üst satır: #ID + kullanıcı + durum
        h1 = QHBoxLayout()
        h1.setSpacing(10)
        h1.addWidget(_lbl(f"#{t.id}", bold=True, size=11, color=PRIMARY))
        h1.addWidget(_lbl(t.kullanici_adi or t.kullanici_id, bold=True, size=12))
        h1.addWidget(_lbl(f"  •  {t.tarih}", size=10, color=MUTED))
        h1.addStretch()
        if acik:
            dl = QLabel("AÇIK")
            dl.setStyleSheet(
                f"background:{PRIMARY}; color:#0B0B0B; border-radius:8px;"
                f" padding:2px 9px; letter-spacing:1px;"
            )
        else:
            dl = QLabel("ÇÖZÜLDÜ")
            dl.setStyleSheet(
                f"background:{GLASS}; color:{MUTED};"
                f" border:1px solid {BORDER_S}; border-radius:8px;"
                f" padding:2px 9px; letter-spacing:1px;"
            )
        dl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        dl.setMinimumHeight(20)
        h1.addWidget(dl)
        v.addLayout(h1)

        # Konu
        konu = QLabel(t.konu)
        konu.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        konu.setStyleSheet(f"color:{TEXT};")
        konu.setWordWrap(True)
        v.addWidget(konu)

        # Mesaj
        mesaj = QLabel(t.mesaj)
        mesaj.setFont(QFont("Segoe UI", 10))
        mesaj.setStyleSheet(f"color:{TEXT2};")
        mesaj.setWordWrap(True)
        v.addWidget(mesaj)

        # Yanıt (varsa)
        if t.yanit:
            yanit_kart = QFrame()
            yanit_kart.setStyleSheet(
                f"QFrame {{ background:{GLASS}; border-left:3px solid {PRIMARY};"
                f" border-radius:8px; }}"
                f"QFrame QLabel {{ background:transparent; border:none; }}"
            )
            ykl = QVBoxLayout(yanit_kart)
            ykl.setContentsMargins(12, 8, 12, 8)
            ykl.setSpacing(2)
            yh = QLabel("YANIT")
            yh.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            yh.setStyleSheet(f"color:{PRIMARY}; letter-spacing:1px;")
            ykl.addWidget(yh)
            yt = QLabel(t.yanit)
            yt.setFont(QFont("Segoe UI", 10))
            yt.setStyleSheet(f"color:{TEXT};")
            yt.setWordWrap(True)
            ykl.addWidget(yt)
            v.addWidget(yanit_kart)

        # Aksiyonlar
        if acik:
            btn_row = QHBoxLayout()
            btn_row.setSpacing(8)
            btn_row.addStretch()
            yan = QPushButton("✉  Yanıtla")
            yan.setFixedHeight(32)
            yan.setCursor(Qt.CursorShape.PointingHandCursor)
            yan.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            yan.setStyleSheet(
                f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
                f" border:none; border-radius:9px; padding:0 14px; }}"
                f"QPushButton:hover {{ background:{GOLD_SOFT}; }}"
            )
            yan.clicked.connect(lambda _, tt=t: self.__destek_yanitla(tt))
            btn_row.addWidget(yan)

            cz = QPushButton("✓  Çözüldü")
            cz.setFixedHeight(32)
            cz.setCursor(Qt.CursorShape.PointingHandCursor)
            cz.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            cz.setStyleSheet(
                f"QPushButton {{ background:transparent; color:{PRIMARY};"
                f" border:1.5px solid {PRIMARY}; border-radius:9px; padding:0 14px; }}"
                f"QPushButton:hover {{ background:{CARD2}; color:{GOLD_SOFT}; }}"
            )
            cz.clicked.connect(lambda _, tt=t: self.__destek_cozuldu(tt))
            btn_row.addWidget(cz)
            v.addLayout(btn_row)
        return kart

    def __destek_yanitla(self, t):
        from PyQt6.QtWidgets import QDialog, QTextEdit
        dlg = QDialog(self)
        dlg.setWindowTitle(f"Talep #{t.id} — Yanıtla")
        dlg.setMinimumWidth(440)
        dlg.setStyleSheet(
            f"QDialog {{ background:{CARD}; color:{TEXT}; }}"
            f"QDialog QLabel {{ background:transparent; border:none; color:{TEXT2}; }}"
        )
        v = QVBoxLayout(dlg)
        v.setContentsMargins(22, 20, 22, 20)
        v.setSpacing(10)
        v.addWidget(_lbl(f"#{t.id} — {t.konu}", bold=True, size=13))
        v.addWidget(_lbl(t.mesaj, size=10, color=MUTED))
        v.addWidget(QLabel("Yanıt"))
        msg = QTextEdit()
        msg.setMinimumHeight(140)
        msg.setStyleSheet(
            f"QTextEdit {{ background:{GLASS}; color:{TEXT};"
            f" border:1px solid {BORDER_S}; border-radius:10px; padding:8px 12px; }}"
            f"QTextEdit:focus {{ border-color:{PRIMARY}; }}"
        )
        v.addWidget(msg)

        h = QHBoxLayout()
        h.setSpacing(8); h.addStretch()
        ip = _btn_secondary("Vazgeç")
        ip.clicked.connect(dlg.reject)
        ok = _btn_primary("Yanıtla & Çöz")
        ok.clicked.connect(dlg.accept)
        h.addWidget(ip); h.addWidget(ok)
        v.addLayout(h)

        if dlg.exec():
            self.backend.destek_talep_yanitla(t.id, msg.toPlainText())
            self.__destek_listesi_yenile()

    def __destek_cozuldu(self, t):
        cevap = QMessageBox.question(
            self, "Çözüldü",
            f"#{t.id} no'lu talebi çözüldü olarak işaretlemek istiyor musunuz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if cevap == QMessageBox.StandardButton.Yes:
            self.backend.destek_talep_cozuldu(t.id)
            self.__destek_listesi_yenile()

    def __kullanici_ekle(self):
        kid    = self._kull_inp_id.text().strip()
        ad     = self._kull_inp_ad.text().strip()
        ehl    = self._kull_inp_ehl.text().strip()
        kulad  = self._kull_inp_kulad.text().strip()
        sifre  = self._kull_inp_sifre.text()

        if not all([kid, ad, ehl, kulad, sifre]):
            self._kull_mesaj.setStyleSheet(
                f"color:{DANGER}; background:transparent;"
            )
            self._kull_mesaj.setText("✕  Tüm alanlar doldurulmalıdır.")
            return

        ok, mesaj = self.backend.kullanici_ekle(kid, ad, ehl, kulad, sifre)
        if ok:
            self._kull_mesaj.setStyleSheet(
                f"color:{PRIMARY}; background:transparent;"
            )
            self._kull_mesaj.setText(f"✓  {mesaj}")
            for inp in (self._kull_inp_id, self._kull_inp_ad,
                        self._kull_inp_ehl, self._kull_inp_kulad,
                        self._kull_inp_sifre):
                inp.clear()
            self.__kullanici_listesi_yenile()
        else:
            self._kull_mesaj.setStyleSheet(
                f"color:{DANGER}; background:transparent;"
            )
            self._kull_mesaj.setText(f"✕  {mesaj}")
