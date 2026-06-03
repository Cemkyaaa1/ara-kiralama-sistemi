# ============================================================
#   ui/sartlar.py — Kullanım Şartları Modal'ı (siyah + gold)
#
#   Kiralamaya başla → bu modal açılır → checkbox işaretlenmeden
#   "Kabul Et & Devam" butonu disabled kalır.
# ============================================================

from PyQt6.QtCore    import Qt
from PyQt6.QtGui     import QFont
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QCheckBox, QWidget,
)

BG       = "#0B0B0B"
CARD     = "#141414"
GLASS    = "#1F1F1F"
PRIMARY  = "#D4AF37"
PRIM2    = "#B8941F"
GOLD_SOFT= "#E6C766"
TEXT     = "#FFFFFF"
TEXT2    = "#C0C0C0"
MUTED    = "#A0A0A0"
BORDER   = "#2A2A2A"
BORDER_S = "#1F1F1F"


SARTLAR_METNI = """
1) Genel
Bu sözleşme tik premium ile kullanıcı arasında, kiralanan aracın
kullanım şartlarını düzenler. Kullanıcı kiralamayı başlatarak
aşağıdaki maddeleri kabul ettiğini beyan eder.

2) Sürücü Yükümlülükleri
Kullanıcı, geçerli bir sürücü ehliyetine sahip olduğunu, alkollü ya
da uyuşturucu etkisi altında araç kullanmayacağını, trafik
kurallarına uyacağını taahhüt eder. Aracı yalnızca hesabı
üzerinden kiralayan kullanıcı kullanabilir.

3) Yakıt / Şarj
Aracı teslim alırken belirlenen seviyenin üzerinde teslim ederseniz
size ekstra yakıt iadesi yapılmaz. Belirlenen seviyenin altında
teslim ederseniz fark hesabınızdan tahsil edilebilir.

4) Hasar
Sürüş öncesinde ve sonrasında aracı kontrol etmeniz beklenir.
Hasar bildirimi yapmadan kiralamayı bitirmeniz durumunda hasar
sürüş süresince oluşmuş kabul edilir.

5) Ücretlendirme
Dakikalık planda toplam ücret, dakika ücreti × süre + tahmini km
× kilometre ücreti şeklinde hesaplanır. Günlük planda ise toplam
ücret, gün sayısı × günlük ücret şeklinde sabittir.

6) İptal ve İade
Aktif kiralama bitirildikten sonra ödeme ekranı otomatik açılır.
Ödeme yapılmadan kiralama tamamlanmış sayılır ancak ücret
hesabınıza tahakkuk eder.

7) Gizlilik
Kişisel verileriniz KVKK çerçevesinde korunur. Konum bilgisi
yalnızca aktif sürüş süresince kullanılır ve sonrasında saklanmaz.

8) Sorumluluk
Aracın yasalara aykırı kullanımı, ağır kusurlu hasar veya kayıp
durumlarında ilgili tutar kullanıcıya yansıtılır.

9) Sözleşme Onayı
Aşağıdaki kutuyu işaretleyerek bu sözleşmeyi okuduğunuzu, kabul
ettiğinizi ve aracı bu şartlar dahilinde kiraladığınızı beyan
edersiniz.
""".strip()


class KullanimSartlariDialog(QDialog):
    """Kiralama başlatmadan önce kabul edilmesi gereken sözleşme."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Kullanım Şartları")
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
        geri = QPushButton("✕")
        geri.setFixedSize(38, 38)
        geri.setCursor(Qt.CursorShape.PointingHandCursor)
        geri.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        geri.setStyleSheet(
            f"QPushButton {{ background:{CARD}; color:{TEXT};"
            f" border:1px solid {BORDER}; border-radius:19px; }}"
            f"QPushButton:hover {{ border-color:{PRIMARY}; color:{PRIMARY}; }}"
        )
        geri.clicked.connect(self.reject)
        tl.addWidget(geri)
        b = QLabel("Kullanım Şartları")
        b.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        b.setStyleSheet(f"color:{TEXT};")
        b.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tl.addWidget(b, 1)
        tl.addSpacing(38)
        ana.addWidget(top)

        # Sözleşme metni — scrollable
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(
            f"QScrollArea {{ background:{BG}; border:none; }}"
            f"QScrollBar:vertical {{ background:{BG}; width:6px; border-radius:3px; }}"
            f"QScrollBar::handle:vertical {{ background:{BORDER}; border-radius:3px; }}"
            f"QScrollBar::handle:vertical:hover {{ background:{PRIMARY}; }}"
        )

        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")
        lay = QVBoxLayout(wrap)
        lay.setContentsMargins(20, 18, 20, 12)
        lay.setSpacing(10)

        baslik = QLabel("tik premium — Kiralama Sözleşmesi")
        baslik.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        baslik.setStyleSheet(f"color:{PRIMARY};")
        lay.addWidget(baslik)

        kart = QFrame()
        kart.setObjectName("SrtKart")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        kart.setStyleSheet(
            f"QFrame#SrtKart {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:14px; }}"
            f"QFrame#SrtKart QLabel {{ background:transparent; border:none; }}"
        )
        kl = QVBoxLayout(kart)
        kl.setContentsMargins(16, 14, 16, 14)
        sl = QLabel(SARTLAR_METNI)
        sl.setFont(QFont("Segoe UI", 10))
        sl.setStyleSheet(f"color:{TEXT2}; line-height:1.5;")
        sl.setWordWrap(True)
        kl.addWidget(sl)
        lay.addWidget(kart)

        scroll.setWidget(wrap)
        ana.addWidget(scroll, 1)

        # Alt: checkbox + buton
        alt = QFrame()
        alt.setStyleSheet(f"background:{BG}; border-top:1px solid {BORDER_S};")
        al = QVBoxLayout(alt)
        al.setContentsMargins(20, 14, 20, 16)
        al.setSpacing(12)

        # Checkbox satırı
        cb_row = QHBoxLayout()
        cb_row.setSpacing(10)
        self._cb = QCheckBox()
        self._cb.setCursor(Qt.CursorShape.PointingHandCursor)
        self._cb.setStyleSheet(
            f"QCheckBox {{ color:{TEXT2}; spacing:8px; }}"
            f"QCheckBox::indicator {{ width:22px; height:22px; }}"
            f"QCheckBox::indicator:unchecked {{ background:{CARD};"
            f" border:1.5px solid {BORDER}; border-radius:6px; }}"
            f"QCheckBox::indicator:unchecked:hover {{ border-color:{PRIMARY}; }}"
            f"QCheckBox::indicator:checked {{ background:{PRIMARY};"
            f" border:1.5px solid {PRIMARY}; border-radius:6px;"
            f" image: none; }}"
        )
        self._cb.stateChanged.connect(self.__cb_degisti)
        cb_row.addWidget(self._cb, 0, Qt.AlignmentFlag.AlignTop)

        self._cb_lbl = QLabel(
            "Sözleşmeyi okudum, anladım ve kabul ediyorum."
        )
        self._cb_lbl.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self._cb_lbl.setStyleSheet(f"color:{TEXT};")
        self._cb_lbl.setWordWrap(True)
        cb_row.addWidget(self._cb_lbl, 1)
        al.addLayout(cb_row)

        # Buton
        self._kabul_btn = QPushButton("Kabul Et ve Devam")
        self._kabul_btn.setFixedHeight(56)
        self._kabul_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._kabul_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        self._kabul_btn.setEnabled(False)
        self._kabul_btn.setStyleSheet(
            f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
            f" border:none; border-radius:14px; padding:0 22px; }}"
            f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
            f"QPushButton:disabled {{ background:#1A1A1A; color:{MUTED}; }}"
        )
        self._kabul_btn.clicked.connect(self.accept)
        al.addWidget(self._kabul_btn)

        ana.addWidget(alt)

    def __cb_degisti(self, state):
        checked = (state == Qt.CheckState.Checked.value)
        self._kabul_btn.setEnabled(checked)
