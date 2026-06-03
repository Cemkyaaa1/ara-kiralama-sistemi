# ============================================================
#   ui/onboarding.py — 3 adımlı onboarding (siyah + gold)
#
#   mobil.py ilk açılışta has_seen_onboarding flag'i yoksa açar.
#   3 ekran:
#     1) Araç seç         (gold ikon + kısa açıklama)
#     2) Kiralamayı başlat
#     3) Sürüşünü tamamla ve öde
#   Butonlar: Atla / Devam / Başla
#   Flag: assets/.has_seen_onboarding
# ============================================================

import os

from PyQt6.QtCore    import Qt
from PyQt6.QtGui     import QFont
from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QStackedWidget,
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

FLAG_DOSYASI = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    ".has_seen_onboarding",
)


def onboarding_gosterildi_mi() -> bool:
    return os.path.exists(FLAG_DOSYASI)


def onboarding_isaretle():
    try:
        with open(FLAG_DOSYASI, "w", encoding="utf-8") as f:
            f.write("1")
    except Exception:
        pass


# ============================================================
#   ONBOARDING DIALOG
# ============================================================
class OnboardingDialog(QDialog):

    ADIMLAR = [
        {
            "ikon":   "🚗",
            "baslik": "Araç Seç",
            "alt":    "Şehrin her köşesinde 80+ premium araç. "
                      "Haritadan veya listeden istediğini seç, "
                      "favorilere ekle.",
        },
        {
            "ikon":   "▶",
            "baslik": "Kiralamayı Başlat",
            "alt":    "Dakikalık veya günlük plan seçeneğiyle "
                      "ihtiyacına en uygun şekilde kirala. "
                      "Hesaplama anında, sürpriz yok.",
        },
        {
            "ikon":   "✓",
            "baslik": "Sürüşünü Tamamla ve Öde",
            "alt":    "Aktif sürüş ekranıyla yolculuğunu yönet, "
                      "bittiğinde kayıtlı kartınla tek tıkla öde. "
                      "Her şey tik premium içinde.",
        },
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Hoş Geldin")
        self.setFixedSize(420, 800)
        self.setStyleSheet(
            f"QDialog {{ background:{BG}; color:{TEXT}; }}"
            f"QDialog QLabel {{ background:transparent; border:none; }}"
        )

        self._idx = 0

        ana = QVBoxLayout(self)
        ana.setContentsMargins(0, 0, 0, 0)
        ana.setSpacing(0)

        # Üst bar: Atla butonu
        top = QFrame()
        top.setFixedHeight(56)
        top.setStyleSheet(
            f"QFrame {{ background:{BG}; border:none; }}"
            f"QFrame QLabel {{ background:transparent; border:none; }}"
        )
        tl = QHBoxLayout(top)
        tl.setContentsMargins(18, 12, 18, 8)
        tl.setSpacing(8)

        # Sol: .tik premium logo
        d = QLabel(".tik")
        d.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        d.setStyleSheet(f"color:{PRIMARY};")
        tl.addWidget(d)
        prem = QLabel("premium")
        prem.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        prem.setStyleSheet(
            f"color:{PRIMARY}; border:1px solid {PRIMARY};"
            f" border-radius:8px; padding:1px 7px; letter-spacing:1px;"
        )
        prem.setMinimumHeight(20)
        tl.addWidget(prem, 0, Qt.AlignmentFlag.AlignBottom)
        tl.addStretch()

        atla = QPushButton("Atla")
        atla.setFixedHeight(34)
        atla.setCursor(Qt.CursorShape.PointingHandCursor)
        atla.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        atla.setStyleSheet(
            f"QPushButton {{ background:transparent; color:{MUTED};"
            f" border:none; padding:0 14px; }}"
            f"QPushButton:hover {{ color:{TEXT}; }}"
        )
        atla.clicked.connect(self.__bitir)
        tl.addWidget(atla)
        ana.addWidget(top)

        # Stack — 3 sayfa
        self._stack = QStackedWidget()
        for ad in self.ADIMLAR:
            self._stack.addWidget(self.__adim_sayfasi(ad))
        ana.addWidget(self._stack, 1)

        # Sayfa noktaları
        dots_w = QFrame()
        dots_w.setFixedHeight(28)
        dots_w.setStyleSheet("background:transparent; border:none;")
        dots_lay = QHBoxLayout(dots_w)
        dots_lay.setContentsMargins(0, 0, 0, 0)
        dots_lay.setSpacing(8)
        dots_lay.addStretch()
        self._dots = []
        for _ in self.ADIMLAR:
            d = QLabel()
            d.setFixedSize(10, 10)
            self._dots.append(d)
            dots_lay.addWidget(d)
        dots_lay.addStretch()
        ana.addWidget(dots_w)

        # Alt: Devam / Başla butonu
        alt = QFrame()
        alt.setStyleSheet(f"background:{BG}; border:none;")
        al = QVBoxLayout(alt)
        al.setContentsMargins(28, 12, 28, 28)
        al.setSpacing(0)

        self._devam_btn = QPushButton("Devam")
        self._devam_btn.setFixedHeight(58)
        self._devam_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._devam_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        self._devam_btn.setStyleSheet(
            f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
            f" border:none; border-radius:14px; padding:0 22px; }}"
            f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
        )
        self._devam_btn.clicked.connect(self.__ileri)
        al.addWidget(self._devam_btn)
        ana.addWidget(alt)

        self.__nokta_stilleri()

    def __adim_sayfasi(self, ad: dict):
        page = QWidget()
        page.setStyleSheet(f"background:{BG};")
        v = QVBoxLayout(page)
        v.setContentsMargins(36, 30, 36, 24)
        v.setSpacing(0)

        v.addStretch()

        # İkon — büyük gold daire
        ic = QLabel(ad["ikon"])
        ic.setFixedSize(160, 160)
        ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ic.setFont(QFont("Segoe UI", 64, QFont.Weight.Bold))
        ic.setStyleSheet(
            f"background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            f"stop:0 #1F1810, stop:1 #2A2010);"
            f" color:{PRIMARY}; border:2px solid {PRIMARY};"
            f" border-radius:80px;"
        )
        v.addWidget(ic, 0, Qt.AlignmentFlag.AlignCenter)
        v.addSpacing(36)

        # Başlık
        b = QLabel(ad["baslik"])
        b.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        b.setStyleSheet(f"color:{TEXT};")
        b.setAlignment(Qt.AlignmentFlag.AlignCenter)
        b.setWordWrap(True)
        v.addWidget(b)
        v.addSpacing(14)

        # Alt açıklama
        a = QLabel(ad["alt"])
        a.setFont(QFont("Segoe UI", 12))
        a.setStyleSheet(f"color:{TEXT2}; line-height:1.5;")
        a.setAlignment(Qt.AlignmentFlag.AlignCenter)
        a.setWordWrap(True)
        v.addWidget(a)

        v.addStretch()
        v.addStretch()
        return page

    def __nokta_stilleri(self):
        for i, d in enumerate(self._dots):
            if i == self._idx:
                d.setStyleSheet(
                    f"background:{PRIMARY}; border-radius:5px;"
                )
                d.setFixedSize(24, 10)
            else:
                d.setStyleSheet(
                    f"background:{BORDER}; border-radius:5px;"
                )
                d.setFixedSize(10, 10)

    def __ileri(self):
        if self._idx < len(self.ADIMLAR) - 1:
            self._idx += 1
            self._stack.setCurrentIndex(self._idx)
            self.__nokta_stilleri()
            if self._idx == len(self.ADIMLAR) - 1:
                self._devam_btn.setText("Başla  →")
        else:
            self.__bitir()

    def __bitir(self):
        onboarding_isaretle()
        self.accept()
