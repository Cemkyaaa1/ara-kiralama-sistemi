# ============================================================
#   ui/components.py — Paylaşımlı Premium UI Bileşenleri
# ============================================================

import os
import re
import hashlib

from PyQt6.QtCore    import Qt, QTimer, QRectF
from PyQt6.QtWidgets import (
    QWidget, QFrame, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QGraphicsDropShadowEffect,
)
from PyQt6.QtGui import QFont, QColor, QPainter, QPainterPath, QPixmap

_ASSETS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "assets", "araclar"
)
_IMG_EXTS = (".jpg", ".jpeg", ".png", ".webp")

# Sınıf -> görsel prefix eşlemesi (assets/araclar/{prefix}{1..N}.jpg)
_SINIF_PREFIX = {
    "eco":      "E",
    "standart": "S",
    "premium":  "P",
    "vip":      "V",
}
# E#/S#/P#/V# desenli ID'leri ayrıştırmak için.
_ID_DESEN = re.compile(r"^([ESPV])(\d+)$", re.IGNORECASE)
# Her sınıfta 5 kanonik görsel var (E1-E5, S1-S5, ...).
_KANONIK_SAYI = 5


def _kanonik_gorsel_id(arac) -> str | None:
    """
    arac_id (örn. 'E37') → kanonik görsel ID ('E2', çünkü (37-1)%5+1 = 2).
    Eşleşmezse sınıfa göre hash ile rastgele 1..5 seçer.
    """
    aid = str(getattr(arac, "arac_id", ""))
    m = _ID_DESEN.match(aid)
    if m:
        prefix = m.group(1).upper()
        no = int(m.group(2))
        return f"{prefix}{((no - 1) % _KANONIK_SAYI) + 1}"
    sinif = (getattr(arac, "sinif", None) or "standart").lower()
    prefix = _SINIF_PREFIX.get(sinif, "S")
    h = hashlib.md5(aid.encode("utf-8")).digest()
    return f"{prefix}{(h[0] % _KANONIK_SAYI) + 1}"


def _gorsel_dosyasi(gorsel_id: str) -> str | None:
    """E1.jpg / E1.png ... → ilk var olan dosyanın mutlak yolu."""
    for ext in _IMG_EXTS:
        p = os.path.join(_ASSETS_DIR, f"{gorsel_id}{ext}")
        if os.path.exists(p):
            return p
    return None


def gorsel_bul(arac) -> str | None:
    """
    Araç için görsel dosya yolunu döndürür.
    Öncelik:
      1. arac.gorsel alanı (admin'in elle girdiği özel görsel)
      2. assets/araclar/{arac_id}.{ext}  (E1, S2 gibi 1:1 eşleşme)
      3. Kanonik katalog: E#/S#/P#/V# ID'lerinden ((no-1)%5+1) ile
         E1-E5 / S1-S5 / P1-P5 / V1-V5 görsellerine eşleştirme.
      4. Sınıfa göre hash fallback (özel ID'ler için).
    """
    if arac.gorsel:
        if os.path.isabs(arac.gorsel) and os.path.exists(arac.gorsel):
            return arac.gorsel
        p = os.path.join(_ASSETS_DIR, arac.gorsel)
        if os.path.exists(p):
            return p

    # Doğrudan {arac_id}.jpg dosyası varsa (E1-E5 vs.)
    direct = _gorsel_dosyasi(str(arac.arac_id))
    if direct:
        return direct

    # Kanonik 1-5 mod-eşlemesi
    kid = _kanonik_gorsel_id(arac)
    if kid:
        p = _gorsel_dosyasi(kid)
        if p:
            return p
    return None

# ── Premium Black/Gold tema (mavi/kırmızı yok) ──────────────
TEXT  = "#FFFFFF"
MUTED = "#A0A0A0"
CARD  = "#141414"

# ── Toast / Alert tip konfigürasyonu (gold/bronze tonları) ──
_CFG = {
    "success": {
        "bg":          "#1A1A1A",
        "border":      "#3A3A2A",
        "icon_bg":     "#241F12",
        "icon":        "✓",
        "icon_color":  "#D4AF37",
        "title_color": "#E6C766",
        "text_color":  "#C0C0C0",
    },
    "error": {
        "bg":          "#1A1410",
        "border":      "#3A281C",
        "icon_bg":     "#28180E",
        "icon":        "!",
        "icon_color":  "#C97B3A",
        "title_color": "#E69060",
        "text_color":  "#C0A090",
    },
    "warning": {
        "bg":          "#1A1810",
        "border":      "#3A321C",
        "icon_bg":     "#241F12",
        "icon":        "⚠",
        "icon_color":  "#E6C766",
        "title_color": "#E6C766",
        "text_color":  "#C0C0A0",
    },
    "info": {
        "bg":          "#141414",
        "border":      "#2A2A2A",
        "icon_bg":     "#1F1F1F",
        "icon":        "★",
        "icon_color":  "#D4AF37",
        "title_color": "#E6C766",
        "text_color":  "#C0C0C0",
    },
}


# ============================================================
#   TOAST BİLDİRİM
# ============================================================
class ToastNotification(QFrame):
    """
    Premium floating toast. Parent widget'ın üstünde konumlanır.
    duration=0 → otomatik kapanmaz.
    """

    WIDTH = 340

    def __init__(self, message: str, kind: str = "info",
                 title: str = None, duration: int = 3500, parent=None):
        super().__init__(parent)
        cfg = _CFG.get(kind, _CFG["info"])

        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setFixedWidth(self.WIDTH)
        self.setStyleSheet(
            f"QFrame {{ background:{cfg['bg']};"
            f" border:1.5px solid {cfg['border']}; border-radius:14px; }}"
        )

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setOffset(0, 8)
        shadow.setBlurRadius(36)
        shadow.setColor(QColor(0, 0, 0, 160))
        self.setGraphicsEffect(shadow)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 14, 12, 14)
        lay.setSpacing(12)

        # İkon dairesi
        ico = QLabel(cfg["icon"])
        ico.setFixedSize(36, 36)
        ico.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ico.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        ico.setStyleSheet(
            f"background:{cfg['icon_bg']}; color:{cfg['icon_color']};"
            f" border-radius:18px; border:none;"
        )
        lay.addWidget(ico, 0, Qt.AlignmentFlag.AlignTop)

        # Metin sütunu
        col = QVBoxLayout()
        col.setSpacing(3)
        col.setContentsMargins(0, 0, 0, 0)
        if title:
            t_lbl = QLabel(title)
            t_lbl.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            t_lbl.setStyleSheet(
                f"color:{cfg['title_color']}; background:transparent; border:none;"
            )
            col.addWidget(t_lbl)
        m_lbl = QLabel(message)
        m_lbl.setFont(QFont("Segoe UI", 10))
        m_lbl.setWordWrap(True)
        m_lbl.setStyleSheet(
            f"color:{cfg['text_color']}; background:transparent; border:none;"
        )
        col.addWidget(m_lbl)
        lay.addLayout(col, 1)

        # Kapat butonu
        x_btn = QPushButton("×")
        x_btn.setFixedSize(22, 22)
        x_btn.setFont(QFont("Segoe UI", 16))
        x_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        x_btn.setStyleSheet(
            f"QPushButton {{ background:transparent; color:{cfg['icon_color']};"
            f" border:none; border-radius:11px; line-height:1; }}"
            f"QPushButton:hover {{ background:{cfg['icon_bg']}; }}"
        )
        x_btn.clicked.connect(self._dismiss)
        lay.addWidget(x_btn, 0, Qt.AlignmentFlag.AlignTop)

        self.adjustSize()

        if duration > 0:
            QTimer.singleShot(duration, self._dismiss)

    def _dismiss(self):
        try:
            self.hide()
            self.deleteLater()
        except RuntimeError:
            pass


# ============================================================
#   BOŞ DURUM EKRANİ
# ============================================================
class EmptyStateWidget(QFrame):
    """Premium boş durum ekranı (kart/liste boş olduğunda gösterilir)."""

    def __init__(self, icon: str, title: str,
                 subtitle: str = "", parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet("QFrame { background:transparent; border:none; }")

        lay = QVBoxLayout(self)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.setContentsMargins(40, 64, 40, 64)
        lay.setSpacing(14)

        # İkon dairesi
        ico_lbl = QLabel(icon)
        ico_lbl.setFixedSize(76, 76)
        ico_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ico_lbl.setFont(QFont("Segoe UI", 30))
        ico_lbl.setStyleSheet(
            f"background:#1F1F1F; color:#D4AF37; border-radius:38px;"
            f" border:1.5px solid #2A2A2A;"
        )
        lay.addWidget(ico_lbl, 0, Qt.AlignmentFlag.AlignCenter)

        t_lbl = QLabel(title)
        t_lbl.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        t_lbl.setStyleSheet(
            f"color:{TEXT}; background:transparent; border:none;"
        )
        t_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(t_lbl)

        if subtitle:
            s_lbl = QLabel(subtitle)
            s_lbl.setFont(QFont("Segoe UI", 11))
            s_lbl.setStyleSheet(
                f"color:{MUTED}; background:transparent; border:none;"
            )
            s_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            s_lbl.setWordWrap(True)
            lay.addWidget(s_lbl)


# ============================================================
#   YUVARLAK KÖŞELİ GÖRSEL WİDGET
# ============================================================
class RoundedImageWidget(QWidget):
    """
    Verilen pixmap'ı yuvarlak köşelerle, cover (crop-to-fill) modunda çizer.
    Detay diyaloğunda araç fotoğrafı için kullanılır.
    """

    def __init__(self, pixmap: QPixmap, radius: int = 16,
                 fixed_height: int = 220, parent=None):
        super().__init__(parent)
        self._pixmap = pixmap
        self._radius = radius
        self.setFixedHeight(fixed_height)

    def paintEvent(self, event):
        if not self._pixmap or self._pixmap.isNull():
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        w, h, r = self.width(), self.height(), self._radius

        clip = QPainterPath()
        clip.addRoundedRect(QRectF(0, 0, w, h), r, r)
        painter.setClipPath(clip)

        scaled = self._pixmap.scaled(
            w, h,
            Qt.AspectRatioMode.KeepAspectRatioByExpanding,
            Qt.TransformationMode.SmoothTransformation,
        )
        xo = max(0, (scaled.width()  - w) // 2)
        yo = max(0, (scaled.height() - h) // 2)
        painter.drawPixmap(0, 0, scaled.copy(xo, yo, w, h))
