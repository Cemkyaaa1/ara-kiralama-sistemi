# ============================================================
#   ui/hasar.py — Hasar Bildirme Dialog'u (siyah + gold)
#
#   Kiralama sırasında veya sonrasında müşteri açabilir:
#     - Fotoğraf ekle (fake preview slot)
#     - Açıklama
#     - Gönder → backend.hasar_bildir
# ============================================================

from PyQt6.QtCore    import Qt
from PyQt6.QtGui     import QFont
from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QTextEdit,
    QFileDialog, QScrollArea,
)

# Renk paleti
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


class HasarBildirDialog(QDialog):
    """
    Müşteri tarafı hasar bildirimi.
    Parametreler:
      arac:        Arac objesi (id + marka/model için)
      backend:     Backend
      hesap:       Hesap
    """

    def __init__(self, arac, backend, hesap, parent=None):
        super().__init__(parent)
        self.arac    = arac
        self.backend = backend
        self.hesap   = hesap
        self._gonderildi = False

        self.setWindowTitle("Hasar Bildir")
        self.setFixedSize(420, 760)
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
        geri.clicked.connect(self.reject)
        tl.addWidget(geri)
        b = QLabel("Hasar Bildir")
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
        )

        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")
        lay = QVBoxLayout(wrap)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        # Araç bilgi kartı
        ai = QFrame()
        ai.setObjectName("HArac")
        ai.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        ai.setStyleSheet(
            f"QFrame#HArac {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:14px; }}"
            f"QFrame#HArac QLabel {{ background:transparent; border:none; }}"
        )
        ah = QHBoxLayout(ai)
        ah.setContentsMargins(14, 12, 14, 12)
        ah.setSpacing(10)
        ico = QLabel("⚠")
        ico.setFixedSize(40, 40)
        ico.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ico.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        ico.setStyleSheet(
            f"background:rgba(212,175,55,0.14); color:{PRIMARY};"
            f" border-radius:11px;"
        )
        ah.addWidget(ico)
        col = QVBoxLayout()
        col.setSpacing(2)
        ad = QLabel(f"{arac.marka} {arac.model}")
        ad.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        ad.setStyleSheet(f"color:{TEXT};")
        col.addWidget(ad)
        sl = QLabel(f"#{arac.arac_id}  •  {(arac.sinif or 'standart').upper()}")
        sl.setFont(QFont("Segoe UI", 10))
        sl.setStyleSheet(f"color:{MUTED};")
        col.addWidget(sl)
        ah.addLayout(col, 1)
        lay.addWidget(ai)

        # Bilgi notu
        info = QLabel(
            "ℹ  Aracın durumunda fark ettiğin bir hasar varsa lütfen bize bildir.\n"
            "Bildirimin değerlendirilip kullanıcı hesabınla ilişkilendirilecektir."
        )
        info.setFont(QFont("Segoe UI", 10))
        info.setStyleSheet(f"color:{TEXT2}; padding:4px 2px;")
        info.setWordWrap(True)
        lay.addWidget(info)

        # Fotoğraf preview
        self._foto_path = ""
        foto_kart = QFrame()
        foto_kart.setObjectName("FotoKart")
        foto_kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        foto_kart.setMinimumHeight(120)
        foto_kart.setStyleSheet(
            f"QFrame#FotoKart {{ background:{GLASS};"
            f" border:1.5px dashed {BORDER}; border-radius:12px; }}"
            f"QFrame#FotoKart QLabel {{ background:transparent; border:none; }}"
        )
        fl = QVBoxLayout(foto_kart)
        fl.setContentsMargins(14, 14, 14, 14)
        fl.setSpacing(6)
        fl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ic2 = QLabel("📷")
        ic2.setFont(QFont("Segoe UI", 28))
        ic2.setStyleSheet(f"color:{PRIMARY};")
        ic2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        fl.addWidget(ic2)
        self._foto_lbl = QLabel("Fotoğraf eklemek için tıkla")
        self._foto_lbl.setFont(QFont("Segoe UI", 10))
        self._foto_lbl.setStyleSheet(f"color:{MUTED};")
        self._foto_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        fl.addWidget(self._foto_lbl)
        foto_kart.setCursor(Qt.CursorShape.PointingHandCursor)
        foto_kart.mousePressEvent = self.__foto_sec  # type: ignore[assignment]
        lay.addWidget(foto_kart)

        # Açıklama
        lay.addSpacing(2)
        cap = QLabel("Açıklama")
        cap.setFont(QFont("Segoe UI", 10))
        cap.setStyleSheet(f"color:{MUTED};")
        lay.addWidget(cap)
        self._aciklama = QTextEdit()
        self._aciklama.setMinimumHeight(140)
        self._aciklama.setPlaceholderText(
            "Hasarı kısaca anlat... (örn. sol arka kapıda küçük çizik)"
        )
        self._aciklama.setStyleSheet(
            f"QTextEdit {{ background:{CARD}; color:{TEXT};"
            f" border:1px solid {BORDER_S}; border-radius:10px;"
            f" padding:10px 12px; }}"
            f"QTextEdit:focus {{ border-color:{PRIMARY}; background:{CARD2}; }}"
        )
        lay.addWidget(self._aciklama)

        self._err = QLabel("")
        self._err.setFont(QFont("Segoe UI", 9))
        self._err.setStyleSheet(f"color:{PRIMARY};")
        self._err.setMinimumHeight(16)
        lay.addWidget(self._err)

        lay.addStretch()
        scroll.setWidget(wrap)
        ana.addWidget(scroll, 1)

        # Alt: Gönder
        alt = QFrame()
        alt.setStyleSheet(f"background:{BG}; border-top:1px solid {BORDER_S};")
        al = QVBoxLayout(alt)
        al.setContentsMargins(18, 12, 18, 16)
        al.setSpacing(6)

        gnd = QPushButton("Hasarı Gönder")
        gnd.setFixedHeight(56)
        gnd.setCursor(Qt.CursorShape.PointingHandCursor)
        gnd.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        gnd.setStyleSheet(
            f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
            f" border:none; border-radius:14px; padding:0 22px; }}"
            f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
        )
        gnd.clicked.connect(self.__gonder)
        al.addWidget(gnd)
        ana.addWidget(alt)

    def __foto_sec(self, _e):
        path, _ = QFileDialog.getOpenFileName(
            self, "Fotoğraf Seç", "",
            "Görseller (*.png *.jpg *.jpeg *.webp *.bmp)",
        )
        if path:
            self._foto_path = path
            import os
            self._foto_lbl.setText(f"✓  {os.path.basename(path)}")
            self._foto_lbl.setStyleSheet(f"color:{PRIMARY}; font-weight:700;")

    def __gonder(self):
        text = self._aciklama.toPlainText().strip()
        if len(text) < 10:
            self._err.setText("⚠  Lütfen en az 10 karakterlik bir açıklama yazın.")
            return
        ok, sonuc = self.backend.hasar_bildir(
            self.arac.arac_id,
            self.hesap.kullanici_id,
            self.hesap.ad,
            f"{self.arac.marka} {self.arac.model}",
            text,
            self._foto_path,
        )
        if ok:
            self._gonderildi = True
            self.accept()
        else:
            self._err.setText(f"⚠  {sonuc}")

    def gonderildi_mi(self) -> bool:
        return self._gonderildi
