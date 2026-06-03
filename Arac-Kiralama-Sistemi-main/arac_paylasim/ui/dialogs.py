# ============================================================
#   ui/dialogs.py — Paylaşımlı Diyaloglar (Premium UI)
# ============================================================

import os
import tempfile
import webbrowser

from PyQt6.QtCore    import Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QWidget,
)
from PyQt6.QtGui import QFont, QPixmap

from pricing           import SINIF_FIYAT
from ui.components     import RoundedImageWidget, gorsel_bul

# ── Premium Black/Gold Paleti (customer_panel ile uyumlu) ───
CARD     = "#141414"
CARD2    = "#1A1A1A"
GLASS    = "#1F1F1F"
BG       = "#0B0B0B"
PRIMARY  = "#D4AF37"
PRIM2    = "#B8941F"
GOLD_SOFT= "#E6C766"
TEXT     = "#FFFFFF"
TEXT2    = "#C0C0C0"
MUTED    = "#A0A0A0"
BORDER   = "#2A2A2A"
BORDER_S = "#1F1F1F"
ACCENT   = "#2A2A2A"
SUCCESS  = "#A8843A"
DANGER   = "#C97B3A"

_SINIF_RENK = {
    "eco":      "#8FA88F",
    "standart": "#A0A0A0",
    "premium":  "#D4AF37",
    "vip":      "#E6C766",
}


# ── Yardımcılar ──────────────────────────────────────────────
def _lbl(text, bold=False, size=13, color=TEXT):
    lbl = QLabel(text)
    f   = QFont("Segoe UI", size)
    if bold:
        f.setWeight(QFont.Weight.Bold)
    lbl.setFont(f)
    lbl.setStyleSheet(f"color:{color}; background:transparent;")
    return lbl


def _sep():
    line = QFrame()
    line.setFrameShape(QFrame.Shape.HLine)
    line.setFixedHeight(1)
    line.setStyleSheet(f"background:{BORDER}; border:none;")
    return line



# ============================================================
#   ARAÇ DETAY DİYALOGU
# ============================================================
class AracDetayDiyalogu(QDialog):
    """
    Araç detay ekranı — premium mobil app görünümü (sıfırdan tasarlandı).

    Sayfa düzeni:
      1. Üst görsel (full width) + geri/share/favori overlay'leri + alt gradient
      2. Araç bilgi alanı (marka/model + müsait rozeti, sınıf rozeti, ★ puan)
      3. Temel özellik satırı (Vites/Yakıt/Kapı/Koltuk)
      4. Yakıt/batarya kartı (progress + yüzde + durum etiketi)
      5. Özellikler grid (Bluetooth, Geri Görüş, Hız Sab., Park Sens., Klima, Navigasyon)
      6. Fiyatlandırma kartı (Dakika/Km/Günlük + KDV notu)
      7. Alt aksiyon butonları: Haritada Gör + Kiralamaya Başla
    """

    KIRALA_CODE = 10
    HARITA_CODE = 11

    def __init__(self, arac, backend, hesap, parent=None):
        super().__init__(parent)
        self.arac    = arac
        self.backend = backend
        self.hesap   = hesap

        sinif      = (arac.sinif or "standart").lower()
        sinif_renk = _SINIF_RENK.get(sinif, PRIMARY)
        durum_ok   = arac.musait_mi
        is_elektrik = (arac.yakit or "").lower() in ("elektrik", "hibrit")

        self.setWindowTitle(f"{arac.marka} {arac.model}")
        self.setFixedSize(420, 800)
        self.setStyleSheet(
            f"QDialog {{ background:{BG}; color:{TEXT}; }}"
            f"QDialog QLabel {{ background:transparent; border:none; }}"
        )

        ana = QVBoxLayout(self)
        ana.setContentsMargins(0, 0, 0, 0)
        ana.setSpacing(0)

        # ════════════════════════════════════════════════════
        # 1. ÜST GÖRSEL (full width + overlay butonlar + alt gradient)
        # ════════════════════════════════════════════════════
        self._gorsel_w = QFrame()
        self._gorsel_w.setFixedHeight(260)
        self._gorsel_w.setStyleSheet(f"background:{CARD}; border:none;")

        path = gorsel_bul(arac)
        px   = QPixmap(path) if path else None
        if px and not px.isNull():
            self._img_widget = RoundedImageWidget(
                px, radius=0, fixed_height=260, parent=self._gorsel_w
            )
            self._img_widget.setGeometry(0, 0, 420, 260)
        else:
            fb = QFrame(self._gorsel_w)
            fb.setStyleSheet(
                f"background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
                f"stop:0 {GLASS}, stop:1 #1F1810); border:none;"
            )
            fb.setGeometry(0, 0, 420, 260)
            fb.setObjectName("ImgFb")
            ic = QLabel("🚗", fb)
            ic.setFont(QFont("Segoe UI", 64))
            ic.setStyleSheet("background:transparent; color:rgba(212,175,55,0.4);")
            ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ic.setGeometry(0, 0, 420, 260)
            self._img_widget = fb

        # Alt gradient overlay (görselden sayfa zeminine geçiş)
        self._grad_overlay = QFrame(self._gorsel_w)
        self._grad_overlay.setStyleSheet(
            f"QFrame {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            f"stop:0 rgba(11,11,11,0), stop:0.55 rgba(11,11,11,0),"
            f"stop:1 rgba(11,11,11,255)); border:none; }}"
        )
        self._grad_overlay.setGeometry(0, 130, 420, 130)

        # Geri (sol üst)
        self._back_btn = QPushButton("←", self._gorsel_w)
        self._back_btn.setFixedSize(40, 40)
        self._back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._back_btn.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self._back_btn.setStyleSheet(
            f"QPushButton {{ background:rgba(11,11,11,0.7); color:{TEXT};"
            f" border:1px solid {BORDER}; border-radius:20px; }}"
            f"QPushButton:hover {{ background:rgba(0,0,0,0.9); color:{PRIMARY};"
            f" border-color:{PRIMARY}; }}"
        )
        self._back_btn.move(14, 14)
        self._back_btn.clicked.connect(self.reject)

        # Paylaş (sağ üstün solu)
        self._share_btn = QPushButton("↗", self._gorsel_w)
        self._share_btn.setFixedSize(40, 40)
        self._share_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._share_btn.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self._share_btn.setStyleSheet(
            f"QPushButton {{ background:rgba(11,11,11,0.7); color:{TEXT};"
            f" border:1px solid {BORDER}; border-radius:20px; }}"
            f"QPushButton:hover {{ background:rgba(0,0,0,0.9); color:{PRIMARY};"
            f" border-color:{PRIMARY}; }}"
        )

        # Favori (sağ üst)
        self._fav_overlay = None
        if hesap and not hesap.is_admin():
            self._fav_var = backend.favori_var_mi(hesap.kullanici_id, arac.arac_id)
            self._fav_overlay = QPushButton(
                "♥" if self._fav_var else "♡", self._gorsel_w
            )
            self._fav_overlay.setFixedSize(40, 40)
            self._fav_overlay.setCursor(Qt.CursorShape.PointingHandCursor)
            self._fav_overlay.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
            self.__fav_overlay_stil()
            self._fav_overlay.clicked.connect(self.__favori_toggle)

        ana.addWidget(self._gorsel_w)

        # ════════════════════════════════════════════════════
        # SCROLL — alt buton bar dışı tüm içerik
        # ════════════════════════════════════════════════════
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
        ic = QVBoxLayout(wrap)
        ic.setContentsMargins(18, 18, 18, 18)
        ic.setSpacing(14)

        # ════════════════════════════════════════════════════
        # 2. ARAÇ BİLGİ ALANI
        # ════════════════════════════════════════════════════
        # Marka/Model + Müsait/Kirada rozeti
        head_row = QHBoxLayout()
        head_row.setSpacing(8)
        ad_lbl = QLabel(f"{arac.marka} {arac.model}")
        ad_lbl.setFont(QFont("Segoe UI", 19, QFont.Weight.Bold))
        ad_lbl.setStyleSheet(f"color:{TEXT};")
        ad_lbl.setWordWrap(True)
        head_row.addWidget(ad_lbl, 1)

        if durum_ok:
            durum_lbl = QLabel("Müsait")
            durum_lbl.setStyleSheet(
                f"background:{PRIMARY}; color:#0B0B0B;"
                f" border-radius:9px; padding:4px 10px;"
            )
        else:
            durum_lbl = QLabel("Kirada")
            durum_lbl.setStyleSheet(
                f"background:{GLASS}; color:{MUTED};"
                f" border:1px solid {BORDER}; border-radius:9px;"
                f" padding:4px 10px;"
            )
        durum_lbl.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        durum_lbl.setMinimumHeight(24)
        head_row.addWidget(durum_lbl, 0, Qt.AlignmentFlag.AlignTop)
        ic.addLayout(head_row)

        # Sınıf rozeti + ★ rating
        meta_row = QHBoxLayout()
        meta_row.setSpacing(10)
        if sinif == "vip":
            sinif_badge = QLabel(f"  {sinif.upper()}  ")
            sinif_badge.setStyleSheet(
                f"background:#000000; color:{PRIMARY};"
                f" border:1px solid {PRIMARY}; border-radius:9px;"
                f" padding:3px 10px; letter-spacing:1px;"
            )
        else:
            sinif_badge = QLabel(f"  {sinif.upper()}  ")
            sinif_badge.setStyleSheet(
                f"background:{sinif_renk}; color:#0B0B0B;"
                f" border-radius:9px; padding:3px 10px; letter-spacing:1px;"
            )
        sinif_badge.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        sinif_badge.setMinimumHeight(24)
        meta_row.addWidget(sinif_badge, 0, Qt.AlignmentFlag.AlignVCenter)

        # Yıldız + puan
        star_lbl = QLabel(f"★  {arac.puan:.1f}")
        star_lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        star_lbl.setStyleSheet(f"color:{PRIMARY};")
        meta_row.addWidget(star_lbl, 0, Qt.AlignmentFlag.AlignVCenter)
        meta_row.addStretch()

        # KM bilgisi (sağda küçük)
        km_lbl = QLabel(f"{arac.kilometre:,} km")
        km_lbl.setFont(QFont("Segoe UI", 10))
        km_lbl.setStyleSheet(f"color:{MUTED};")
        meta_row.addWidget(km_lbl, 0, Qt.AlignmentFlag.AlignVCenter)
        ic.addLayout(meta_row)

        # ════════════════════════════════════════════════════
        # 3. TEMEL ÖZELLİK SATIRI (Vites/Yakıt/Kapı/Koltuk)
        # ════════════════════════════════════════════════════
        ozet_kart = QFrame()
        ozet_kart.setObjectName("OzetKart")
        ozet_kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        ozet_kart.setStyleSheet(
            f"QFrame#OzetKart {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:14px; }}"
            f"QFrame#OzetKart QLabel {{ background:transparent; border:none; }}"
        )
        oz = QHBoxLayout(ozet_kart)
        oz.setContentsMargins(14, 14, 14, 14)
        oz.setSpacing(0)

        kapi_sayisi = getattr(arac, "kapi", None) or 5
        for ikon, deger in [
            ("⚙", arac.vites or "Manuel"),
            ("⛽" if not is_elektrik else "🔌", arac.yakit or "Benzin"),
            ("🚪", f"{kapi_sayisi} Kapı"),
            ("💺", f"{arac.koltuk} Koltuk"),
        ]:
            col = QVBoxLayout()
            col.setSpacing(3)
            i = QLabel(ikon)
            i.setFont(QFont("Segoe UI", 16))
            i.setStyleSheet(f"color:{PRIMARY};")
            i.setAlignment(Qt.AlignmentFlag.AlignCenter)
            v = QLabel(str(deger))
            v.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            v.setStyleSheet(f"color:{TEXT2};")
            v.setAlignment(Qt.AlignmentFlag.AlignCenter)
            v.setWordWrap(True)
            col.addWidget(i)
            col.addWidget(v)
            oz.addLayout(col, 1)
        ic.addWidget(ozet_kart)

        # ════════════════════════════════════════════════════
        # 4. YAKIT / BATARYA DURUMU
        # ════════════════════════════════════════════════════
        # Sınıfa göre demo yüzde
        if sinif == "vip":
            pct, durum = 92, "Tam dolu"
        elif sinif == "premium":
            pct, durum = 78, "Yeterli"
        elif sinif == "standart":
            pct, durum = 64, "Yeterli"
        else:
            pct, durum = 45, "Düşük"

        yakit_kart = QFrame()
        yakit_kart.setObjectName("YakitKart")
        yakit_kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        yakit_kart.setStyleSheet(
            f"QFrame#YakitKart {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:14px; }}"
            f"QFrame#YakitKart QLabel {{ background:transparent; border:none; }}"
        )
        yk = QVBoxLayout(yakit_kart)
        yk.setContentsMargins(16, 14, 16, 14)
        yk.setSpacing(8)

        y_head = QHBoxLayout()
        y_baslik = QLabel(("🔋  Batarya Durumu" if is_elektrik else "⛽  Yakıt Durumu"))
        y_baslik.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        y_baslik.setStyleSheet(f"color:{TEXT};")
        y_head.addWidget(y_baslik)
        y_head.addStretch()
        y_pct = QLabel(f"%{pct}")
        y_pct.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        y_pct.setStyleSheet(f"color:{PRIMARY};")
        y_head.addWidget(y_pct)
        yk.addLayout(y_head)

        # Progress
        self._yk_back = QFrame()
        self._yk_back.setFixedHeight(8)
        self._yk_back.setStyleSheet(
            f"QFrame {{ background:{GLASS}; border:none; border-radius:4px; }}"
        )
        self._yk_fill = QFrame(self._yk_back)
        self._yk_fill.setStyleSheet(
            f"QFrame {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {PRIMARY}, stop:1 {GOLD_SOFT});"
            f" border:none; border-radius:4px; }}"
        )
        self._yk_pct_value = pct
        self._yk_fill.setGeometry(0, 0, 200, 8)
        yk.addWidget(self._yk_back)

        y_durum = QLabel(durum)
        y_durum.setFont(QFont("Segoe UI", 9))
        y_durum.setStyleSheet(f"color:{MUTED};")
        yk.addWidget(y_durum)
        ic.addWidget(yakit_kart)

        # ════════════════════════════════════════════════════
        # 5. ÖZELLİKLER GRID (6 mini kart)
        # ════════════════════════════════════════════════════
        ozk_kart = QFrame()
        ozk_kart.setObjectName("FeatKart")
        ozk_kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        ozk_kart.setStyleSheet(
            f"QFrame#FeatKart {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:14px; }}"
            f"QFrame#FeatKart QLabel {{ background:transparent; border:none; }}"
        )
        oz = QVBoxLayout(ozk_kart)
        oz.setContentsMargins(14, 14, 14, 14)
        oz.setSpacing(10)

        ozk_baslik = QLabel("Özellikler")
        ozk_baslik.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        ozk_baslik.setStyleSheet(f"color:{TEXT};")
        oz.addWidget(ozk_baslik)

        from PyQt6.QtWidgets import QGridLayout
        feat_grid = QGridLayout()
        feat_grid.setSpacing(8)

        def feat_chip(ikon, baslik):
            f = QFrame()
            f.setObjectName("FeatChip")
            f.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
            f.setStyleSheet(
                f"QFrame#FeatChip {{ background:{GLASS}; border:1px solid {BORDER_S};"
                f" border-radius:11px; }}"
                f"QFrame#FeatChip QLabel {{ background:transparent; border:none; }}"
            )
            f.setMinimumHeight(58)
            fl = QHBoxLayout(f)
            fl.setContentsMargins(10, 8, 10, 8)
            fl.setSpacing(8)
            ic_lbl = QLabel(ikon)
            ic_lbl.setFont(QFont("Segoe UI", 14))
            ic_lbl.setStyleSheet(f"color:{PRIMARY};")
            ic_lbl.setFixedWidth(22)
            fl.addWidget(ic_lbl)
            t_lbl = QLabel(baslik)
            t_lbl.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            t_lbl.setStyleSheet(f"color:{TEXT2};")
            t_lbl.setWordWrap(True)
            fl.addWidget(t_lbl, 1)
            return f

        # 3x2 grid
        feats = [
            ("📶", "Bluetooth"),
            ("📷", "Geri Görüş"),
            ("🎚", "Hız Sabitleyici"),
            ("🅿", "Park Sensörü"),
            ("❄", "Klima"),
            ("🧭", "Navigasyon"),
        ]
        for idx, (ikon, baslik) in enumerate(feats):
            r, c = divmod(idx, 2)
            feat_grid.addWidget(feat_chip(ikon, baslik), r, c)
        oz.addLayout(feat_grid)
        ic.addWidget(ozk_kart)

        # ════════════════════════════════════════════════════
        # 6. FİYATLANDIRMA KARTI
        # ════════════════════════════════════════════════════
        try:
            from ui.harita import KM_TARIFE
            km_fiyat = KM_TARIFE.get(sinif, 26.99)
        except Exception:
            km_fiyat = 26.99
        saatlik = SINIF_FIYAT.get(sinif, 0)
        dk_fiyat = round(saatlik / 60, 2) if saatlik else 0
        gunluk_fiyat = saatlik * 24

        fiyat_kart = QFrame()
        fiyat_kart.setObjectName("FiyatKart")
        fiyat_kart.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        fiyat_kart.setStyleSheet(
            f"QFrame#FiyatKart {{ background:{CARD}; border:1px solid {BORDER_S};"
            f" border-radius:14px; }}"
            f"QFrame#FiyatKart QLabel {{ background:transparent; border:none; }}"
        )
        fk = QVBoxLayout(fiyat_kart)
        fk.setContentsMargins(16, 14, 16, 14)
        fk.setSpacing(10)

        fk_head = QLabel("Fiyatlandırma")
        fk_head.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        fk_head.setStyleSheet(f"color:{TEXT};")
        fk.addWidget(fk_head)

        def fiyat_satir(label, value, value_color=TEXT):
            r = QHBoxLayout()
            l = QLabel(label)
            l.setFont(QFont("Segoe UI", 11))
            l.setStyleSheet(f"color:{MUTED};")
            v = QLabel(value)
            v.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
            v.setStyleSheet(f"color:{value_color};")
            r.addWidget(l); r.addStretch(); r.addWidget(v)
            return r

        fk.addLayout(fiyat_satir("Dakika Ücreti",   f"{dk_fiyat:,.2f} TL/dk", PRIMARY))
        fk.addLayout(fiyat_satir("Kilometre Ücreti", f"+{km_fiyat:,.2f} TL/km"))
        if gunluk_fiyat:
            fk.addLayout(fiyat_satir("Günlük Ücret",  f"{gunluk_fiyat:,.0f} TL"))

        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background:{BORDER_S}; border:none;")
        fk.addWidget(sep)

        kdv = QLabel("Fiyatlara KDV dahildir.")
        kdv.setFont(QFont("Segoe UI", 9))
        kdv.setStyleSheet(f"color:{MUTED};")
        fk.addWidget(kdv)
        ic.addWidget(fiyat_kart)

        # Açıklama (varsa, opsiyonel)
        if arac.aciklama and arac.aciklama.strip():
            ac_lbl = QLabel(arac.aciklama)
            ac_lbl.setFont(QFont("Segoe UI", 10))
            ac_lbl.setWordWrap(True)
            ac_lbl.setStyleSheet(f"color:{TEXT2}; padding:4px 2px;")
            ic.addWidget(ac_lbl)

        ic.addStretch()
        scroll.setWidget(wrap)
        ana.addWidget(scroll, 1)

        # ════════════════════════════════════════════════════
        # 7. ALT AKSİYON BUTONLARI
        # ════════════════════════════════════════════════════
        btn_bar = QFrame()
        btn_bar.setStyleSheet(f"background:{BG}; border-top:1px solid {BORDER_S};")
        bb = QHBoxLayout(btn_bar)
        bb.setContentsMargins(16, 12, 16, 14)
        bb.setSpacing(10)

        # Haritada Gör
        btn_harita = QPushButton("📍  Haritada Gör")
        btn_harita.setFixedHeight(54)
        btn_harita.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_harita.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        btn_harita.setStyleSheet(
            f"QPushButton {{ background:{CARD}; color:{TEXT};"
            f" border:1px solid {BORDER}; border-radius:14px; padding:0 14px; }}"
            f"QPushButton:hover {{ background:{CARD2}; border-color:{PRIMARY};"
            f" color:{PRIMARY}; }}"
        )
        btn_harita.clicked.connect(lambda: self.done(AracDetayDiyalogu.HARITA_CODE))
        bb.addWidget(btn_harita, 1)

        # Kiralamaya Başla
        if hesap and not hesap.is_admin() and durum_ok:
            btn_kirala = QPushButton("Kiralamaya Başla")
            btn_kirala.setFixedHeight(54)
            btn_kirala.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_kirala.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            btn_kirala.setStyleSheet(
                f"QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
                f"stop:0 {PRIMARY}, stop:1 {PRIM2}); color:#0B0B0B;"
                f" border:none; border-radius:14px; padding:0 14px; }}"
                f"QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
                f"stop:0 {GOLD_SOFT}, stop:1 {PRIMARY}); }}"
            )
            btn_kirala.clicked.connect(
                lambda: self.done(AracDetayDiyalogu.KIRALA_CODE)
            )
            bb.addWidget(btn_kirala, 1)
        else:
            kirada_lbl = QLabel("Şu an kirada")
            kirada_lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            kirada_lbl.setStyleSheet(
                f"color:{MUTED}; background:{GLASS}; border:1px solid {BORDER_S};"
                f" border-radius:14px; padding:0 14px;"
            )
            kirada_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            kirada_lbl.setMinimumHeight(54)
            bb.addWidget(kirada_lbl, 1)

        ana.addWidget(btn_bar)

    # ── Üst overlay buton stilleri / olaylar ────────────────
    def __fav_overlay_stil(self):
        if not self._fav_overlay:
            return
        if self._fav_var:
            self._fav_overlay.setStyleSheet(
                f"QPushButton {{ background:{PRIMARY}; color:#0B0B0B;"
                f" border:none; border-radius:20px; }}"
                f"QPushButton:hover {{ background:{GOLD_SOFT}; }}"
            )
        else:
            self._fav_overlay.setStyleSheet(
                f"QPushButton {{ background:rgba(11,11,11,0.7); color:{TEXT};"
                f" border:1px solid {BORDER}; border-radius:20px; }}"
                f"QPushButton:hover {{ background:rgba(0,0,0,0.9);"
                f" color:{PRIMARY}; border-color:{PRIMARY}; }}"
            )

    def __favori_toggle(self):
        self.backend.favori_toggle(self.hesap.kullanici_id, self.arac.arac_id)
        self._fav_var = self.backend.favori_var_mi(
            self.hesap.kullanici_id, self.arac.arac_id
        )
        if self._fav_overlay:
            self._fav_overlay.setText("♥" if self._fav_var else "♡")
            self.__fav_overlay_stil()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._relayout_overlays()

    def _relayout_overlays(self):
        if hasattr(self, "_gorsel_w") and self._gorsel_w:
            w = self._gorsel_w.width()
            h = self._gorsel_w.height()
            if hasattr(self, "_img_widget") and self._img_widget:
                self._img_widget.setGeometry(0, 0, w, h)
            if hasattr(self, "_grad_overlay") and self._grad_overlay:
                self._grad_overlay.setGeometry(0, h - 130, w, 130)
                self._grad_overlay.raise_()
            self._back_btn.move(14, 14)
            self._back_btn.raise_()
            # Sağ üst: paylaş + favori (varsa) yan yana
            x = w - 40 - 14
            if self._fav_overlay:
                self._fav_overlay.move(x, 14)
                self._fav_overlay.raise_()
                x -= (40 + 8)
            self._share_btn.move(x, 14)
            self._share_btn.raise_()

        # Yakıt progress fill genişliğini yeniden hesapla
        if hasattr(self, "_yk_back") and hasattr(self, "_yk_pct_value"):
            try:
                bw = max(1, self._yk_back.width())
                fw = int(bw * (self._yk_pct_value / 100.0))
                self._yk_fill.setGeometry(0, 0, fw, 8)
            except Exception:
                pass

    def showEvent(self, event):
        super().showEvent(event)
        # Pencere tam çizildikten sonra layout'a göre overlay'leri yerleştir
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(0, self.__force_layout)

    def __force_layout(self):
        self._relayout_overlays()



# ============================================================
#   HARİTA YARDIMCISI
# ============================================================
def harita_ac(arac):
    """Aracın konumunu Leaflet + OpenStreetMap ile tarayıcıda açar."""
    if not arac.enlem or not arac.boylam:
        return

    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8"/>
  <title>{arac.marka} {arac.model}</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <style>html,body,#map{{height:100%;margin:0;padding:0;}}</style>
</head>
<body>
<div id="map"></div>
<script>
  var map = L.map('map').setView([{arac.enlem}, {arac.boylam}], 15);
  L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
    attribution: '&copy; OpenStreetMap contributors'
  }}).addTo(map);
  L.marker([{arac.enlem}, {arac.boylam}])
    .addTo(map)
    .bindPopup('<b>{arac.marka} {arac.model}</b><br>{arac.sinif.upper()} sinifi')
    .openPopup();
</script>
</body>
</html>"""

    tmp = tempfile.NamedTemporaryFile(
        mode="w", suffix=".html", delete=False, encoding="utf-8"
    )
    tmp.write(html)
    tmp.close()
    webbrowser.open(f"file:///{tmp.name.replace(os.sep, '/')}")
