# ============================================================
#   mobil.py — Mobil Müşteri Uygulaması (telefon hissi)
#
#   Bu dosya çalıştırıldığında SADECE müşteri girişi açılır.
#   Admin girişi engellenir, customer paneli mobil görünümde
#   başlar ve pencere fixed 420x820 (telefon ölçüsü) olur.
# ============================================================

import sys
from PyQt6.QtCore import Qt, QCoreApplication

# QtWebEngine için OpenGL context paylaşımı QApplication'dan ÖNCE set edilmeli.
QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
# Kuruluysa QtWebEngine'i eager import et — initialization order'ı garanti eder.
try:
    from PyQt6 import QtWebEngineWidgets  # noqa: F401  # pyright: ignore[reportUnusedImport]
    _ = QtWebEngineWidgets
except ImportError:
    pass

from PyQt6.QtCore    import QTimer
from PyQt6.QtGui     import QFont
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFrame,
)

from backend import Backend


# ── Premium Black/Gold Paleti ───────────────────────────────
BG       = "#0B0B0B"
BG_DEEP  = "#050505"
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
DANGER   = "#C97B3A"

PHONE_W = 420
PHONE_H = 820


def _input(placeholder, echo=False):
    e = QLineEdit()
    e.setPlaceholderText(placeholder)
    e.setMinimumHeight(48)
    e.setFont(QFont("Segoe UI", 12))
    e.setStyleSheet(
        f"QLineEdit {{ background:{CARD}; color:{TEXT};"
        f" border:1.5px solid {BORDER}; border-radius:14px;"
        f" padding:12px 16px; font-size:13px; }}"
        f"QLineEdit:focus {{ border:1.5px solid {PRIMARY}; background:{CARD2}; }}"
    )
    if echo:
        e.setEchoMode(QLineEdit.EchoMode.Password)
    return e


def _btn_gold(text, h=50):
    b = QPushButton(text)
    b.setMinimumHeight(h)
    b.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.setStyleSheet(
        f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
        f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
        f" border:none; border-radius:14px; }}"
        f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
        f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
    )
    return b


def _btn_outline(text, h=46):
    b = QPushButton(text)
    b.setMinimumHeight(h)
    b.setFont(QFont("Segoe UI", 12))
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.setStyleSheet(
        f"QPushButton {{ background:transparent; color:{PRIMARY};"
        f" border:1.5px solid {PRIMARY}; border-radius:14px; }}"
        f"QPushButton:hover {{ background:{CARD}; color:{GOLD_SOFT};"
        f" border-color:{GOLD_SOFT}; }}"
    )
    return b


# ============================================================
#   MOBİL LOGİN
# ============================================================
class MobilLogin(QMainWindow):
    """
    Telefon görünümlü mobil müşteri login.
    Admin girişi BURADAN engellenir — admin denerse uyarı verir,
    yönlendirme yapmaz. Sadece müşteri başarılı girişiyle
    CustomerPanel mobile_mode=True açılır.
    """

    def __init__(self, backend: Backend):
        super().__init__()
        self.backend = backend
        self.setWindowTitle(".tik premium — Mobil")
        self.setFixedSize(PHONE_W, PHONE_H)
        self.setStyleSheet(
            f"QMainWindow, QWidget {{"
            f" background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            f"   stop:0 {BG_DEEP}, stop:1 {BG});"
            f" color:{TEXT}; font-family: 'Segoe UI', Arial; }}"
        )

        kok = QWidget()
        lay = QVBoxLayout(kok)
        lay.setContentsMargins(36, 56, 36, 36)
        lay.setSpacing(0)

        # Logo .tik premium
        logo_row = QHBoxLayout()
        logo_row.setSpacing(8)
        d = QLabel(".tik")
        d.setFont(QFont("Segoe UI", 38, QFont.Weight.Bold))
        d.setStyleSheet(f"color:{PRIMARY}; background:transparent;")
        logo_row.addWidget(d)
        prem = QLabel("  premium  ")
        prem.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        prem.setStyleSheet(
            f"color:{PRIMARY}; background:transparent;"
            f" border:1px solid {PRIMARY}; border-radius:10px;"
            f" padding:2px 8px; letter-spacing:1px;"
        )
        prem.setFixedHeight(22)
        logo_row.addWidget(prem, 0, Qt.AlignmentFlag.AlignBottom)
        logo_row.addStretch()
        lay.addLayout(logo_row)
        lay.addSpacing(14)

        # Selamlama
        merhaba = QLabel("Merhaba 👋")
        merhaba.setFont(QFont("Segoe UI", 14))
        merhaba.setStyleSheet(f"color:{TEXT2}; background:transparent;")
        lay.addWidget(merhaba)

        baslik = QLabel("Yola çıkmaya hazır mısın?")
        baslik.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        baslik.setStyleSheet(f"color:{TEXT}; background:transparent;")
        baslik.setWordWrap(True)
        lay.addWidget(baslik)

        lay.addSpacing(28)

        # E-posta veya kullanıcı adı
        cap1 = QLabel("E-posta veya kullanıcı adı")
        cap1.setFont(QFont("Segoe UI", 10))
        cap1.setStyleSheet(f"color:{MUTED}; background:transparent;")
        lay.addWidget(cap1)
        lay.addSpacing(6)
        self._kuladi = _input("ornek@tik.com")
        self._kuladi.returnPressed.connect(self.__giris_yap)
        lay.addWidget(self._kuladi)
        lay.addSpacing(14)

        # Şifre
        cap2 = QLabel("Şifre")
        cap2.setFont(QFont("Segoe UI", 10))
        cap2.setStyleSheet(f"color:{MUTED}; background:transparent;")
        lay.addWidget(cap2)
        lay.addSpacing(6)
        self._sifre = _input("Şifrenizi girin", echo=True)
        self._sifre.returnPressed.connect(self.__giris_yap)
        lay.addWidget(self._sifre)
        lay.addSpacing(8)

        # Hata satırı
        self._hata = QLabel("")
        self._hata.setFont(QFont("Segoe UI", 10))
        self._hata.setStyleSheet(f"color:{DANGER}; background:transparent;")
        self._hata.setMinimumHeight(20)
        self._hata.setWordWrap(True)
        lay.addWidget(self._hata)
        lay.addSpacing(8)

        # Giriş butonu
        btn_giris = _btn_gold("Giriş Yap")
        btn_giris.clicked.connect(self.__giris_yap)
        lay.addWidget(btn_giris)
        lay.addSpacing(12)

        # Demo müşteri ile giriş
        btn_demo = _btn_outline("⚡  Demo Müşteri ile Giriş")
        btn_demo.clicked.connect(self.__demo_giris)
        lay.addWidget(btn_demo)
        lay.addSpacing(18)

        # Ayraç
        ay = QFrame()
        ay.setFrameShape(QFrame.Shape.HLine)
        ay.setFixedHeight(1)
        ay.setStyleSheet(f"background:{BORDER}; border:none;")
        lay.addWidget(ay)
        lay.addSpacing(12)

        # Kayıt ol — opsiyonel
        kayit_row = QHBoxLayout()
        kayit_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        soru = QLabel("Hesabın yok mu?")
        soru.setFont(QFont("Segoe UI", 10))
        soru.setStyleSheet(f"color:{MUTED}; background:transparent;")
        kayit_row.addWidget(soru)
        link = QPushButton("Kayıt Ol")
        link.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        link.setCursor(Qt.CursorShape.PointingHandCursor)
        link.setStyleSheet(
            f"QPushButton {{ background:transparent; color:{PRIMARY};"
            f" border:none; padding:0 6px; }}"
            f"QPushButton:hover {{ color:{GOLD_SOFT}; }}"
        )
        link.clicked.connect(self.__kayit_ekran)
        kayit_row.addWidget(link)
        lay.addLayout(kayit_row)

        lay.addStretch()

        # Demo kullanıcı ipucu
        ipucu = QLabel("Demo: ata / cem / beyto / denca   şifre: 1234")
        ipucu.setFont(QFont("Segoe UI", 9))
        ipucu.setStyleSheet(f"color:{MUTED}; background:transparent;")
        ipucu.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ipucu.setWordWrap(True)
        lay.addWidget(ipucu)

        self.setCentralWidget(kok)
        self.__ekrani_ortala()

    # ── Kayıt — login.py'deki kayıt sayfasını kullan
    def __kayit_ekran(self):
        from ui.login import LoginScreen
        self._login = LoginScreen(self.backend)
        self._login._stack.setCurrentIndex(1)  # kayıt sayfası
        self._login.show()
        self.close()

    # ── Giriş işlemi (sadece müşteri)
    def __giris_yap(self):
        kuladi = self._kuladi.text().strip()
        sifre  = self._sifre.text()
        if not kuladi or not sifre:
            self._hata.setText("Kullanıcı adı ve şifre boş bırakılamaz.")
            return
        ok, sonuc = self.backend.giris_yap(kuladi, sifre)
        if not ok:
            self._hata.setText("Kullanıcı adı veya şifre hatalı.")
            self._sifre.clear()
            return
        hesap = sonuc
        if hesap.is_admin():
            self._hata.setText("Bu uygulama sadece müşteri girişi içindir.")
            self._sifre.clear()
            return
        self._hata.setText("")
        self.__customer_panel_ac(hesap)

    def __demo_giris(self):
        # ata / 1234 demo müşteri
        self._kuladi.setText("ata")
        self._sifre.setText("1234")
        QTimer.singleShot(120, self.__giris_yap)

    def __customer_panel_ac(self, hesap):
        from ui.customer_panel import CustomerPanel
        self._panel = CustomerPanel(self.backend, hesap, mobile_mode=True)
        self._panel.show()
        self.close()

    def __ekrani_ortala(self):
        fg = self.frameGeometry()
        fg.moveCenter(self.screen().geometry().center())
        self.move(fg.topLeft())


# ============================================================
#   ENTRY POINT
# ============================================================
def main():
    app = QApplication(sys.argv)
    backend = Backend()

    # İlk açılışta onboarding göster
    from ui.onboarding import (
        OnboardingDialog, onboarding_gosterildi_mi,
    )
    if not onboarding_gosterildi_mi():
        ob = OnboardingDialog()
        ob.exec()

    win = MobilLogin(backend)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
