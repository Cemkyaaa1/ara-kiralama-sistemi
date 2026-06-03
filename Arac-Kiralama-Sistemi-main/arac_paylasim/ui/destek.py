# ============================================================
#   ui/destek.py — Destek Chatbotu (Premium Black/Gold)
#
#   Müşteri panelinden açılır:
#     - Üstte "Canlı Destek" başlığı + geri butonu
#     - Kullanıcı sağda baloncukta, bot solda gold avatarla
#     - Hazır hızlı cevap chip'leri
#     - Keyword bazlı bot — yanıt + akıllı araç önerisi mini kartlar
#     - "Destek Talebi Oluştur" → backend.destek_talep_olustur
#
#   Akıllı araç önerisi: kullanıcının yazdığı cümleden anahtar kelime
#   ve sayı (örn. "6 kişi") çıkarıp uygun araçları DB'den seçer ve
#   chat içinde küçük kartlar olarak gösterir.
# ============================================================

import re

from PyQt6.QtCore    import Qt, QTimer, pyqtSignal
from PyQt6.QtGui     import QFont, QColor, QPixmap
from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QLineEdit, QScrollArea, QGraphicsDropShadowEffect,
)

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

SINIF_RENK = {
    "eco":      "#8FA88F",
    "standart": "#A0A0A0",
    "premium":  "#D4AF37",
    "vip":      "#E6C766",
}


# ── Hazır hızlı yanıt butonları ─────────────────────────────
HIZLI_YANIT = [
    "Kalabalık gidiyoruz",
    "Lüks araç istiyorum",
    "En uygun fiyatlı",
    "Uzun yol yapacağım",
    "Şehir içi kısa kullanım",
    "Ödeme sorunu yaşıyorum",
    "Aracı haritada bulamıyorum",
    "Kiralamayı nasıl bitiririm?",
    "Yakıt/batarya bilgisi nerede?",
    "Hesabımı nasıl güncellerim?",
]


# ── Bot yanıt motoru ────────────────────────────────────────
def _kosul_var(metin: str, kelimeler):
    m = (metin or "").lower()
    return any(k in m for k in kelimeler)


def _sayi_yakala(metin: str):
    """Cümleden kişi sayısını yakalar (örn '6 kişi' → 6)."""
    m = re.search(r"(\d+)\s*(kişi|kisi|adet|kişilik|kisilik)", (metin or "").lower())
    if m:
        return int(m.group(1))
    m2 = re.search(r"\b(\d+)\b", (metin or "").lower())
    if m2:
        n = int(m2.group(1))
        if 2 <= n <= 12:
            return n
    return None


def bot_yanit(metin: str, backend):
    """
    Kullanıcı mesajına göre bot yanıtı + opsiyonel araç önerisi listesi.
    Dönen: (yanit_metni, [arac, ...])
    """
    m = (metin or "").lower().strip()
    araclar = backend.araclari_getir() if backend else []
    musait = [a for a in araclar if a.musait_mi]

    # Sayı yakala
    kisi = _sayi_yakala(m)

    # ── Araç önerisi senaryoları ────────────────────────────
    # Kalabalık / 6+ kişi / parti / minibüs
    if (_kosul_var(m, ["kalabalı", "kalabal", "minibüs", "minibus", "vito",
                       "parti", "düğün", "dugun", "taşı", "tasi"])
        or (kisi is not None and kisi >= 6)):
        oneri = [a for a in musait if a.koltuk >= 6]
        if not oneri:
            oneri = sorted(musait, key=lambda a: -a.koltuk)[:3]
        analiz = (
            f"{kisi} kişi olduğunuz için" if kisi else "Kalabalık gittiğiniz için"
        )
        return (
            f"{analiz} geniş ve konforlu araç öneriyorum 👥\n"
            f"En çok koltuk sayısına sahip araçlarımız:",
            oneri[:3],
        )

    # Lüks / VIP / iş toplantısı / düğün
    if _kosul_var(m, ["lüks", "luks", "lux", "vip", "premium", "üst", "ust",
                      "iş toplantı", "is toplant", "toplantı", "toplantis",
                      "şoför", "sofor"]):
        oneri = [a for a in musait if (a.sinif or "").lower() in ("vip", "premium")]
        oneri = sorted(oneri, key=lambda a: -a.puan)
        return (
            "Lüks ve prestijli yolculuk için en iyi seçimler 💎\n"
            "Premium ve VIP sınıfından önerilerim:",
            oneri[:3],
        )

    # Ucuz / uygun / ekonomik / öğrenci
    if _kosul_var(m, ["ucuz", "uygun", "ekonom", "bütçe", "butce",
                      "ucuza", "öğrenci", "ogrenci", "düşük", "dusuk"]):
        oneri = [a for a in musait if (a.sinif or "").lower() == "eco"]
        if not oneri:
            oneri = [a for a in musait if (a.sinif or "").lower() in ("eco", "standart")]
        oneri = sorted(oneri, key=lambda a: a.kilometre)
        return (
            "Bütçenize uygun en ekonomik araçlarımız 💰\n"
            "Eco sınıfından önerilerim:",
            oneri[:3],
        )

    # Uzun yol / tatil / konfor
    if _kosul_var(m, ["uzun yol", "tatil", "şehirler arası", "sehirler arasi",
                      "konfor", "yorulma", "uzun süre", "uzun sure"]):
        oneri = [a for a in musait
                 if (a.sinif or "").lower() in ("premium", "vip", "standart")
                 and (a.vites or "").lower() == "otomatik"]
        oneri = sorted(oneri, key=lambda a: -a.puan)
        if not oneri:
            oneri = sorted(musait, key=lambda a: -a.puan)
        return (
            "Uzun yol için yüksek konforlu, otomatik vitesli araçlar uygun 🛣\n"
            "Önerilerim:",
            oneri[:3],
        )

    # Şehir içi / kısa kullanım / dakika
    if _kosul_var(m, ["şehir içi", "sehir ici", "kısa kullanım", "kisa kullanim",
                      "kısa", "kisa", "dakikalık", "dakikalik", "günlük al",
                      "iş yeri", "is yeri"]):
        oneri = [a for a in musait
                 if (a.sinif or "").lower() in ("eco", "standart")]
        oneri = sorted(oneri, key=lambda a: a.kilometre)
        return (
            "Şehir içi kısa kullanım için ideal seçimler 🏙\n"
            "Eco/Standart sınıfından önerilerim:",
            oneri[:3],
        )

    # Aile / 3-4 kişi
    if _kosul_var(m, ["aile", "ailem", "çocuk", "cocuk", "anne", "baba"]) \
            or (kisi is not None and 3 <= kisi <= 5):
        oneri = [a for a in musait
                 if a.koltuk >= 5
                 and (a.sinif or "").lower() in ("standart", "premium")]
        oneri = sorted(oneri, key=lambda a: -a.puan)
        if not oneri:
            oneri = sorted([a for a in musait if a.koltuk >= 5],
                           key=lambda a: -a.puan)
        return (
            "Aile yolculuğu için güvenli ve geniş araçlar 👨‍👩‍👧\n"
            "Önerilerim:",
            oneri[:3],
        )

    # ── Bilgi senaryoları (öneri yok, sadece yanıt) ─────────
    if _kosul_var(m, ["ödeme", "odeme", "kart", "para", "fatura"]):
        return (
            "💳  Ödeme: Kiralama bittiğinde otomatik olarak ödeme ekranı açılır.\n"
            "Kayıtlı kartınızı seçebilir veya yeni kart ekleyebilirsiniz.\n"
            "Profil → Cüzdanım kısmından bakiye yükleyebilirsiniz.\n\n"
            "Kiralamalarım sayfasında ödenmemiş kiralamalar için "
            "'Ödemeyi Tamamla' butonu görünür.",
            [],
        )

    if _kosul_var(m, ["harita", "konum", "marker", "pin", "yakın", "yakin"]):
        return (
            "📍  Harita sekmesinde tüm araçların konumunu görebilirsiniz.\n"
            "Sınıfa göre filtre chip'leri ve yakındaki araçlar butonu mevcut.\n"
            "Bir pine tıkladığınızda alttan araç kartı çıkar; oradan Detay\n"
            "veya Kirala diyebilirsiniz.",
            [],
        )

    if _kosul_var(m, ["kiralama", "kirala", "başlat", "baslat", "nasıl kira"]):
        return (
            "🚗  Kiralama adımları:\n"
            "1) Ana sayfa veya haritadan bir araç seçin\n"
            "2) Detay ekranında 'Kiralamaya Başla' butonuna basın\n"
            "3) Dakikalık veya Günlük tipi seçin\n"
            "4) Süreyi belirleyip Onaylayın\n"
            "5) Aktif Sürüş ekranı otomatik açılır",
            [],
        )

    if _kosul_var(m, ["bitir", "sonland", "iade", "geri ver", "kapat"]):
        return (
            "🏁  Kiralamayı bitirmek için Aktif Sürüş ekranındaki büyük\n"
            "'Kiralamayı Bitir' butonuna basın. Onay sonrası ödeme ekranı\n"
            "açılır ve Kiralamalarım sayfasına yönlendirilirsiniz.",
            [],
        )

    if _kosul_var(m, ["yakıt", "yakit", "batarya", "şarj", "sarj", "doluluk"]):
        return (
            "⛽  Yakıt/Batarya bilgisi her araç kartında ve araç detay\n"
            "ekranında progress bar olarak gösterilir. Aktif sürüş ekranında\n"
            "da güncel durumu görebilirsiniz.",
            [],
        )

    if _kosul_var(m, ["hesap", "profil", "telefon", "şifre", "sifre",
                      "güncelle", "guncelle", "ayar"]):
        return (
            "👤  Profil sayfasında:\n"
            "• Telefon numaranızı güncelleyebilirsiniz (Ayarlar)\n"
            "• Cüzdan bakiyenizi görebilirsiniz\n"
            "• Sürüş ve favori geçmişinize ulaşabilirsiniz",
            [],
        )

    if _kosul_var(m, ["selam", "merhaba", "hi", "hello", "selamün",
                      "iyi günler", "iyi gunler"]):
        return (
            "Merhaba! 👋  Ben tik premium destek asistanıyım.\n"
            "Size nasıl yardımcı olabilirim? İhtiyacınızı yazın, size en\n"
            "uygun aracı önerebilirim, ya da hızlı yanıt butonlarını\n"
            "kullanabilirsiniz.",
            [],
        )

    # ── Anlaşılamadı ────────────────────────────────────────
    return (
        "Tam olarak anlayamadım 🤔  Bu konuyu sizi destek ekibimize\n"
        "aktarayım. Sağ alttaki 'Destek Talebi Oluştur' butonuna basarak\n"
        "talep oluşturabilir ya da daha açık şekilde tekrar yazabilirsiniz.",
        [],
    )


# ============================================================
#   CHATBOT DIALOG
# ============================================================
class DestekChatbotDialog(QDialog):
    detay_istendi  = pyqtSignal(object)
    kirala_istendi = pyqtSignal(object)

    def __init__(self, backend, hesap, kullanici=None, parent=None):
        super().__init__(parent)
        self.backend   = backend
        self.hesap     = hesap
        self.kullanici = kullanici

        self.setWindowTitle("Canlı Destek")
        self.setFixedSize(420, 800)
        self.setStyleSheet(
            f"QDialog {{ background:{BG}; color:{TEXT}; }}"
            f"QDialog QLabel {{ background:transparent; border:none; }}"
        )

        ana = QVBoxLayout(self)
        ana.setContentsMargins(0, 0, 0, 0)
        ana.setSpacing(0)

        # ── Üst bar ─────────────────────────────────────────
        top = QFrame()
        top.setFixedHeight(64)
        top.setStyleSheet(
            f"QFrame {{ background:{BG}; border-bottom:1px solid {BORDER_S}; }}"
            f"QFrame QLabel {{ background:transparent; border:none; }}"
        )
        tl = QHBoxLayout(top)
        tl.setContentsMargins(14, 10, 14, 10)
        tl.setSpacing(10)

        geri = QPushButton("←")
        geri.setFixedSize(40, 40)
        geri.setCursor(Qt.CursorShape.PointingHandCursor)
        geri.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        geri.setStyleSheet(
            f"QPushButton {{ background:{CARD}; color:{TEXT};"
            f" border:1px solid {BORDER}; border-radius:20px; }}"
            f"QPushButton:hover {{ border-color:{PRIMARY}; color:{PRIMARY}; }}"
        )
        geri.clicked.connect(self.reject)
        tl.addWidget(geri)

        # Logo bot avatar + isim + canlı dot
        bot_av = QLabel("🤖")
        bot_av.setFixedSize(40, 40)
        bot_av.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bot_av.setFont(QFont("Segoe UI", 18))
        bot_av.setStyleSheet(
            f"background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2});"
            f" color:#0B0B0B; border-radius:20px;"
        )
        tl.addWidget(bot_av)

        baslik_col = QVBoxLayout()
        baslik_col.setSpacing(0)
        bs = QLabel("Canlı Destek")
        bs.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        bs.setStyleSheet(f"color:{TEXT};")
        baslik_col.addWidget(bs)
        canli = QLabel("●  Şimdi aktif")
        canli.setFont(QFont("Segoe UI", 9))
        canli.setStyleSheet(f"color:{PRIMARY};")
        baslik_col.addWidget(canli)
        tl.addLayout(baslik_col, 1)
        ana.addWidget(top)

        # ── Mesaj alanı (scroll) ────────────────────────────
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
        self._scroll = scroll
        wrap = QWidget()
        wrap.setStyleSheet(f"background:{BG};")
        self._chat_lay = QVBoxLayout(wrap)
        self._chat_lay.setContentsMargins(14, 14, 14, 14)
        self._chat_lay.setSpacing(10)
        self._chat_lay.addStretch()
        scroll.setWidget(wrap)
        ana.addWidget(scroll, 1)

        # ── Hızlı cevap chip'leri (yatay scroll) ────────────
        hzl_wrap = QFrame()
        hzl_wrap.setFixedHeight(46)
        hzl_wrap.setStyleSheet(
            f"QFrame {{ background:{BG}; border-top:1px solid {BORDER_S}; }}"
        )
        hzl_outer = QHBoxLayout(hzl_wrap)
        hzl_outer.setContentsMargins(0, 0, 0, 0)
        hzl_outer.setSpacing(0)
        hzl_scroll = QScrollArea()
        hzl_scroll.setWidgetResizable(True)
        hzl_scroll.setFrameShape(QFrame.Shape.NoFrame)
        hzl_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        hzl_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        hzl_scroll.setStyleSheet(
            f"QScrollArea {{ background:{BG}; border:none; }}"
            f"QScrollBar:horizontal {{ background:{BG}; height:4px; border-radius:2px; }}"
            f"QScrollBar::handle:horizontal {{ background:{BORDER}; border-radius:2px; }}"
            f"QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width:0; }}"
        )
        chip_w = QWidget()
        chip_w.setStyleSheet("background:transparent;")
        chip_lay = QHBoxLayout(chip_w)
        chip_lay.setContentsMargins(12, 6, 12, 6)
        chip_lay.setSpacing(8)
        for et in HIZLI_YANIT:
            b = QPushButton(et)
            b.setFixedHeight(32)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            b.setStyleSheet(
                f"QPushButton {{ background:{CARD}; color:{TEXT2};"
                f" border:1px solid {BORDER}; border-radius:11px; padding:0 12px; }}"
                f"QPushButton:hover {{ border-color:{PRIMARY}; color:{PRIMARY}; }}"
            )
            b.clicked.connect(lambda _, t=et: self.__kullanici_gonder(t))
            chip_lay.addWidget(b)
        chip_lay.addStretch()
        hzl_scroll.setWidget(chip_w)
        hzl_outer.addWidget(hzl_scroll)
        ana.addWidget(hzl_wrap)

        # ── Input bar ───────────────────────────────────────
        ib = QFrame()
        ib.setFixedHeight(72)
        ib.setStyleSheet(
            f"QFrame {{ background:{BG}; border-top:1px solid {BORDER_S}; }}"
        )
        il = QHBoxLayout(ib)
        il.setContentsMargins(14, 10, 14, 14)
        il.setSpacing(8)

        self._input = QLineEdit()
        self._input.setPlaceholderText("Bir mesaj yaz...")
        self._input.setMinimumHeight(48)
        self._input.setFont(QFont("Segoe UI", 11))
        self._input.setStyleSheet(
            f"QLineEdit {{ background:{CARD}; color:{TEXT};"
            f" border:1px solid {BORDER_S}; border-radius:24px; padding:0 18px; }}"
            f"QLineEdit:focus {{ border-color:{PRIMARY}; }}"
        )
        self._input.returnPressed.connect(self.__input_gonder)
        il.addWidget(self._input, 1)

        gnd_btn = QPushButton("➤")
        gnd_btn.setFixedSize(48, 48)
        gnd_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        gnd_btn.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        gnd_btn.setStyleSheet(
            f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
            f" border:none; border-radius:24px; }}"
            f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
        )
        gnd_btn.clicked.connect(self.__input_gonder)
        il.addWidget(gnd_btn)

        # Destek talebi mini buton (input bar'ın altına ek frame)
        ana.addWidget(ib)

        ek = QFrame()
        ek.setFixedHeight(46)
        ek.setStyleSheet(
            f"QFrame {{ background:{BG}; border-top:1px solid {BORDER_S}; }}"
        )
        el = QHBoxLayout(ek)
        el.setContentsMargins(14, 6, 14, 8)
        el.setSpacing(0)
        self._talep_btn = QPushButton("✉  Destek Talebi Oluştur")
        self._talep_btn.setFixedHeight(32)
        self._talep_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._talep_btn.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self._talep_btn.setStyleSheet(
            f"QPushButton {{ background:transparent; color:{PRIMARY};"
            f" border:1px solid {PRIMARY}; border-radius:10px; padding:0 14px; }}"
            f"QPushButton:hover {{ background:{CARD2}; }}"
        )
        self._talep_btn.clicked.connect(self.__destek_talep_olustur)
        el.addStretch()
        el.addWidget(self._talep_btn)
        el.addStretch()
        ana.addWidget(ek)

        # ── İlk karşılama ───────────────────────────────────
        QTimer.singleShot(80, lambda: self.__bot_mesaj(
            "Merhaba 👋  Ben tik premium destek asistanıyım.\n"
            "İhtiyacınızı yazarsanız size en uygun aracı önereyim.\n"
            "Aşağıdaki hızlı cevap butonlarını da kullanabilirsiniz."
        ))

    # ════════════════════════════════════════════════════════
    #   Mesaj akışı
    # ════════════════════════════════════════════════════════
    def __input_gonder(self):
        text = self._input.text().strip()
        if not text:
            return
        self._input.clear()
        self.__kullanici_gonder(text)

    def __kullanici_gonder(self, text: str):
        self.__kullanici_mesaj(text)
        # Bot yanıtı (kısa "yazıyor..." gecikmesi sonrası)
        QTimer.singleShot(420, lambda: self.__bot_yanit_uygula(text))

    def __bot_yanit_uygula(self, kullanici_metni: str):
        try:
            yanit, oneriler = bot_yanit(kullanici_metni, self.backend)
        except Exception as e:
            yanit, oneriler = (f"Bir aksaklık oldu: {e}", [])
        self.__bot_mesaj(yanit)
        for arac in oneriler[:3]:
            self.__arac_oneri_karti(arac)

    # ── Mesaj baloncukları ──────────────────────────────────
    def __mesaj_ekle(self, widget):
        # son stretch'i geçici çıkar, widget ekle, stretch'i geri koy
        idx = self._chat_lay.count() - 1
        self._chat_lay.insertWidget(idx, widget)
        QTimer.singleShot(20, self.__scroll_alta)

    def __scroll_alta(self):
        bar = self._scroll.verticalScrollBar()
        bar.setValue(bar.maximum())

    def __kullanici_mesaj(self, text: str):
        wrap = QHBoxLayout()
        wrap.setContentsMargins(0, 0, 0, 0)
        wrap.setSpacing(8)
        wrap.addStretch()

        bub = QFrame()
        bub.setObjectName("UMsg")
        bub.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        bub.setStyleSheet(
            f"QFrame#UMsg {{ background:{PRIMARY}; border:none;"
            f" border-radius:14px; }}"
            f"QFrame#UMsg QLabel {{ background:transparent;"
            f" border:none; color:#0B0B0B; }}"
        )
        bub.setMaximumWidth(300)
        bv = QVBoxLayout(bub)
        bv.setContentsMargins(14, 9, 14, 9)
        bv.setSpacing(0)
        l = QLabel(text)
        l.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        l.setWordWrap(True)
        bv.addWidget(l)
        wrap.addWidget(bub, 0, Qt.AlignmentFlag.AlignTop)

        cont = QWidget()
        cont.setStyleSheet("background:transparent;")
        cont.setLayout(wrap)
        self.__mesaj_ekle(cont)

    def __bot_mesaj(self, text: str):
        wrap = QHBoxLayout()
        wrap.setContentsMargins(0, 0, 0, 0)
        wrap.setSpacing(8)

        # Avatar
        av = QLabel("🤖")
        av.setFixedSize(32, 32)
        av.setAlignment(Qt.AlignmentFlag.AlignCenter)
        av.setFont(QFont("Segoe UI", 14))
        av.setStyleSheet(
            f"background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            f"stop:0 {PRIMARY}, stop:1 {PRIM2});"
            f" color:#0B0B0B; border-radius:16px;"
        )
        wrap.addWidget(av, 0, Qt.AlignmentFlag.AlignTop)

        bub = QFrame()
        bub.setObjectName("BMsg")
        bub.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        bub.setStyleSheet(
            f"QFrame#BMsg {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:14px; }}"
            f"QFrame#BMsg QLabel {{ background:transparent;"
            f" border:none; color:{TEXT}; }}"
        )
        bub.setMaximumWidth(300)
        bv = QVBoxLayout(bub)
        bv.setContentsMargins(14, 10, 14, 10)
        bv.setSpacing(0)
        l = QLabel(text)
        l.setFont(QFont("Segoe UI", 10))
        l.setWordWrap(True)
        bv.addWidget(l)
        wrap.addWidget(bub, 0, Qt.AlignmentFlag.AlignTop)
        wrap.addStretch()

        cont = QWidget()
        cont.setStyleSheet("background:transparent;")
        cont.setLayout(wrap)
        self.__mesaj_ekle(cont)

    # ── Akıllı araç önerisi mini kartı ──────────────────────
    def __arac_oneri_karti(self, arac):
        from pricing import GUNLUK_TARIFE
        sinif = (arac.sinif or "standart").lower()
        gunluk = GUNLUK_TARIFE.get(sinif, 0)

        wrap_lay = QHBoxLayout()
        wrap_lay.setContentsMargins(40, 0, 0, 0)
        wrap_lay.setSpacing(0)

        kart = QFrame()
        kart.setObjectName("OnK")
        kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        kart.setMinimumHeight(86)
        kart.setMaximumWidth(340)
        kart.setStyleSheet(
            f"QFrame#OnK {{ background:{CARD2}; border:1px solid {BORDER};"
            f" border-radius:14px; }}"
            f"QFrame#OnK QLabel {{ background:transparent; border:none; }}"
            f"QFrame#OnK:hover {{ border-color:{PRIMARY}; }}"
        )
        sh = QGraphicsDropShadowEffect(kart)
        sh.setOffset(0, 4); sh.setBlurRadius(14); sh.setColor(QColor(0, 0, 0, 130))
        kart.setGraphicsEffect(sh)

        kh = QHBoxLayout(kart)
        kh.setContentsMargins(10, 10, 10, 10)
        kh.setSpacing(10)

        # Görsel
        g = QLabel()
        g.setFixedSize(72, 60)
        g.setAlignment(Qt.AlignmentFlag.AlignCenter)
        g.setStyleSheet(
            f"background:{GLASS}; border:1px solid {BORDER_S}; border-radius:10px;"
        )
        path = gorsel_bul(arac)
        if path:
            px = QPixmap(path).scaled(
                70, 58,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            g.setPixmap(px)
        else:
            g.setText("🚗")
            g.setFont(QFont("Segoe UI", 22))
            g.setStyleSheet(
                f"background:{GLASS}; border:1px solid {BORDER_S};"
                f" border-radius:10px; color:{PRIMARY};"
            )
        kh.addWidget(g)

        # Bilgi sütunu
        col = QVBoxLayout()
        col.setSpacing(2)

        h_row = QHBoxLayout()
        h_row.setSpacing(6)
        ad = QLabel(f"{arac.marka} {arac.model}")
        ad.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        ad.setStyleSheet(f"color:{TEXT};")
        h_row.addWidget(ad)
        # Sınıf rozeti
        if sinif == "vip":
            sl = QLabel(f"  {sinif.upper()}  ")
            sl.setStyleSheet(
                f"background:#000; color:{PRIMARY};"
                f" border:1px solid {PRIMARY}; border-radius:7px;"
                f" padding:1px 6px; letter-spacing:1px;"
            )
        else:
            sl = QLabel(f"  {sinif.upper()}  ")
            sl.setStyleSheet(
                f"background:{SINIF_RENK[sinif]}; color:#0B0B0B;"
                f" border-radius:7px; padding:1px 6px; letter-spacing:1px;"
            )
        sl.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
        sl.setMinimumHeight(18)
        h_row.addWidget(sl)
        h_row.addStretch()
        col.addLayout(h_row)

        info = QLabel(f"💺 {arac.koltuk} koltuk  •  {arac.vites or 'Manuel'}")
        info.setFont(QFont("Segoe UI", 9))
        info.setStyleSheet(f"color:{MUTED};")
        col.addWidget(info)

        fiyat = QLabel(f"{gunluk:,.0f} TL/gün")
        fiyat.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        fiyat.setStyleSheet(f"color:{PRIMARY};")
        col.addWidget(fiyat)

        kh.addLayout(col, 1)

        # Aksiyon butonları (dikey)
        b_col = QVBoxLayout()
        b_col.setSpacing(4)
        d = QPushButton("Detay")
        d.setFixedSize(72, 26)
        d.setCursor(Qt.CursorShape.PointingHandCursor)
        d.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        d.setStyleSheet(
            f"QPushButton {{ background:transparent; color:{PRIMARY};"
            f" border:1px solid {PRIMARY}; border-radius:8px; }}"
            f"QPushButton:hover {{ background:{CARD2}; }}"
        )
        d.clicked.connect(lambda _, a=arac: self.__detay_emit(a))
        b_col.addWidget(d)
        k = QPushButton("Kirala")
        k.setFixedSize(72, 26)
        k.setCursor(Qt.CursorShape.PointingHandCursor)
        k.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        k.setStyleSheet(
            f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
            f" border:none; border-radius:8px; }}"
            f"QPushButton:hover {{ background:{GOLD_SOFT}; }}"
        )
        k.clicked.connect(lambda _, a=arac: self.__kirala_emit(a))
        b_col.addWidget(k)
        kh.addLayout(b_col)

        wrap_lay.addWidget(kart)
        wrap_lay.addStretch()

        cont = QWidget()
        cont.setStyleSheet("background:transparent;")
        cont.setLayout(wrap_lay)
        self.__mesaj_ekle(cont)

    def __detay_emit(self, arac):
        self.detay_istendi.emit(arac)
        self.accept()

    def __kirala_emit(self, arac):
        self.kirala_istendi.emit(arac)
        self.accept()

    # ════════════════════════════════════════════════════════
    #   Destek talebi oluştur
    # ════════════════════════════════════════════════════════
    def __destek_talep_olustur(self):
        from PyQt6.QtWidgets import QDialog as _QD
        from PyQt6.QtWidgets import QTextEdit
        dlg = _QD(self)
        dlg.setWindowTitle("Destek Talebi Oluştur")
        dlg.setMinimumWidth(360)
        dlg.setStyleSheet(
            f"QDialog {{ background:{CARD}; color:{TEXT}; }}"
            f"QDialog QLabel {{ background:transparent; border:none; color:{TEXT2}; }}"
        )
        v = QVBoxLayout(dlg)
        v.setContentsMargins(20, 18, 20, 18)
        v.setSpacing(10)

        b = QLabel("Destek Talebi Oluştur")
        b.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        b.setStyleSheet(f"color:{TEXT};")
        v.addWidget(b)
        v.addWidget(QLabel("Konu"))
        konu = QLineEdit()
        konu.setMinimumHeight(38)
        konu.setStyleSheet(
            f"QLineEdit {{ background:{GLASS}; color:{TEXT};"
            f" border:1px solid {BORDER_S}; border-radius:10px; padding:0 14px; }}"
            f"QLineEdit:focus {{ border-color:{PRIMARY}; }}"
        )
        v.addWidget(konu)
        v.addWidget(QLabel("Mesaj"))
        msg = QTextEdit()
        msg.setMinimumHeight(120)
        msg.setStyleSheet(
            f"QTextEdit {{ background:{GLASS}; color:{TEXT};"
            f" border:1px solid {BORDER_S}; border-radius:10px; padding:8px 12px; }}"
            f"QTextEdit:focus {{ border-color:{PRIMARY}; }}"
        )
        v.addWidget(msg)

        h = QHBoxLayout()
        h.setSpacing(8); h.addStretch()
        ip = QPushButton("Vazgeç")
        ip.setFixedHeight(36)
        ip.setCursor(Qt.CursorShape.PointingHandCursor)
        ip.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        ip.setStyleSheet(
            f"QPushButton {{ background:{GLASS}; color:{TEXT2};"
            f" border:1px solid {BORDER_S}; border-radius:10px; padding:0 16px; }}"
            f"QPushButton:hover {{ background:{CARD2}; color:{TEXT}; }}"
        )
        ip.clicked.connect(dlg.reject)
        ok = QPushButton("Gönder")
        ok.setFixedHeight(36)
        ok.setCursor(Qt.CursorShape.PointingHandCursor)
        ok.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        ok.setStyleSheet(
            f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
            f" border:none; border-radius:10px; padding:0 16px; }}"
            f"QPushButton:hover {{ background:{GOLD_SOFT}; }}"
        )
        ok.clicked.connect(dlg.accept)
        h.addWidget(ip); h.addWidget(ok)
        v.addLayout(h)

        if dlg.exec() and self.hesap:
            kid = self.hesap.kullanici_id
            kad = self.hesap.ad
            ok2, sonuc = self.backend.destek_talep_olustur(
                kid, kad, konu.text(), msg.toPlainText()
            )
            if ok2:
                self.__bot_mesaj(
                    f"✓  Destek talebiniz oluşturuldu (#{sonuc}).\n"
                    f"En kısa sürede sizinle iletişime geçeceğiz."
                )
            else:
                self.__bot_mesaj(f"⚠  Talep oluşturulamadı: {sonuc}")
