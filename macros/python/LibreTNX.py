# -*- coding: utf-8 -*-
"""LibreTNX — Standalone Single-File LibreOffice Writer & Calc Python Macro."""


# ==========================================================================
# MODULE: i18n.py
# ==========================================================================
"""Bilingual (English / Turkish) UI strings and LibreOffice locale detection for LibreTNX."""

import os
from typing import Dict


def detect_ui_language(ctx=None) -> str:
    """LibreOffice arayüz dilini veya sistem dilini algılar ('tr' veya 'en')."""
    if ctx is not None:
        try:
            smgr = ctx.ServiceManager
            cp = smgr.createInstanceWithContext("com.sun.star.configuration.ConfigurationProvider", ctx)
            pv = __import__("uno").createUnoStruct("com.sun.star.beans.PropertyValue")
            pv.Name = "nodepath"
            pv.Value = "/org.openoffice.Setup/L10N"
            access = cp.createInstanceWithArguments("com.sun.star.configuration.ConfigurationAccess", (pv,))
            loc = str(access.getByName("ooLocale") or "").lower()
            if loc.startswith("tr"):
                return "tr"
            if loc:
                return "en"
        except Exception:
            pass
    lang = (os.environ.get("LC_ALL") or os.environ.get("LANG") or "").lower()
    return "tr" if lang.startswith("tr") else "en"


_STRINGS: Dict[str, Dict[str, str]] = {
    "en": {
        "win_title": "LibreTNX — Tanex Label Studio & Margin Control",
        "tab_0": "1. Templates",
        "tab_1": "2. Margin / Offset",
        "tab_2": "3. Clone",
        "tab_3": "4. QR & Barcode",
        "tab_4": "5. Calc Batch",
        "ready": "Ready.",
        "close": "Close",
        "lang_btn": "TR / EN",
        # Tab 0
        "s0_h1": "Tanex Model Selection & Page / Label Geometry",
        "cat_all": "All Models",
        "cat_a6": "A6 / Pocket (OFC & A6)",
        "cat_a4": "A4 Laser (TW Series)",
        "cat_prof": "My Saved Profiles",
        "category": "Category:",
        "model": "Model:",
        "page_w": "Page W:",
        "page_h": "Page H:",
        "cols": "Cols:",
        "rows": "Rows:",
        "lbl_w": "Label W:",
        "lbl_h": "Label H:",
        "left_m": "Left M:",
        "top_m": "Top M:",
        "h_gap": "H.Gap:",
        "v_gap": "V.Gap:",
        "s0_tol_h": "Initial Laser Tolerance, Safe Padding & Feed Mode (mm)",
        "x_off": "X Offset:",
        "y_off": "Y Offset:",
        "padding": "Padding:",
        "pages": "Pages:",
        "a4_mode_lbl": "A6 Feed Mode:",
        "a4_modes_0": "Native ISO A6 Portrait (105x148 mm)",
        "a4_modes_1": "A4 Carrier — Top Center (Bypass Tray)",
        "a4_modes_2": "A4 Carrier — Top Left",
        "show_borders": "Show cut guide borders",
        "calib_test": "Print calibration markers (+ #No)",
        "prof_name": "Profile:",
        "swap_wh": "Swap Label W / H",
        "save_prof": "Save Profile",
        "del_prof": "Delete",
        "create_writer": "Create in Writer",
        "create_calc": "Create Grid in Calc",
        "no_profiles": "No saved profiles yet. Adjust settings and click 'Save Profile'.",
        "warn_safe": "Printer margin status: Safe (>= 4.0 mm).",
        "warn_prefix": "Warning: ",
        "grid_summary": "Layout: {cols}x{rows} = {per_page} labels/page | Safe inner area: {iw:.1f}x{ih:.1f} mm\n{notes}",
        # Tab 1 (Margin Tool)
        "s1_no_doc": "No LibreTNX template metadata found in active document. Create one in Tab 1 first.",
        "s1_nudge_h": "Live Feed Offset, Outer Margins & Label Gaps (mm):",
        "step_mm": "Step (mm):",
        "left_ext": "Left Ext:",
        "top_ext": "Top Ext:",
        "col_gap": "Col Gap (X):",
        "row_gap": "Row Gap (Y):",
        "s1_pad_h": "Safe Inner Label Padding / Tolerance (mm):",
        "pad_l": "Left:",
        "pad_r": "Right:",
        "pad_t": "Top:",
        "pad_b": "Bot:",
        "eq_all": "Equalize",
        "safe_laser": "Protect Laser Margins (>=4.5 mm)",
        "test_page": "Create Calibration Test Sheet",
        "s1_chk_brd": "Show cut guide borders (enable for alignment test, disable for final print)",
        "s1_aln_h": "Content Alignment Across All Labels:",
        "al_top": "Top",
        "al_vc": "V.Center",
        "al_bot": "Bottom",
        "al_left": "Left",
        "al_hc": "H.Center",
        "al_right": "Right",
        "apply_live": "Apply Live",
        "save_calib": "Save Calibration Profile",
        # Tab 2 (Clone)
        "s2_info": "Select source label and cloning mode:",
        "src_lbl": "Source Label #:",
        "avail_fmt": "(Available: {tot} labels)",
        "clone_mode": "Clone Mode:",
        "cm_0": "Fill Entire Sheet (1..N)",
        "cm_1": "Clone N Copies from Start (Partial Sheet / Multi-Page)",
        "cm_2": "Custom Label List (e.g. 1,3,5-10)",
        "start_no": "Start #:",
        "copies": "Copies:",
        "custom_list": "Custom List:",
        "seq_start": "Sequence Start ({NO}):",
        "s2_tip": "Tip: Write {NO} or {NO:001} inside a label to auto-increment on each copy.\nFonts, colors, alignment, and embedded QR/barcode SVGs are cloned identically.",
        "q_fill": "Quick: Clone #1 to Entire Sheet",
        "q_clear": "Clear All Except Source",
        "run_clone": "Apply Cloning",
        # Tab 3 (QR & Barcode)
        "s3_hdr": "Vector SVG QR Code & Barcode Generator",
        "code_type": "Code Type:",
        "kt_0": "QR Code (UTF-8 Text / URL)",
        "kt_1": "Code 128 (Alphanumeric / SKU)",
        "kt_2": "EAN-13 (12 or 13 Digits)",
        "kt_3": "Code 39 (Uppercase / Digits)",
        "code_data": "Data / Text:",
        "qr_ecc": "QR ECC:",
        "show_hr_txt": "Show human-readable text under barcode",
        "auto_fit": "Auto-fit inside label safe padding (Recommended)",
        "width_mm": "Width (mm):",
        "height_mm": "Height (mm):",
        "target": "Target:",
        "tg_0": "Insert into Active Label / Selected Calc Cell",
        "tg_1": "Insert into All Labels",
        "tg_2": "(Calc) Batch Generate into Adjacent Column",
        "s3_note": "Embedded as crisp vector SVG for sharp laser printing.\nFor EAN-13, entering 12 digits automatically computes the 13th check digit.",
        "run_barcode": "Generate & Insert Code",
        # Tab 4 (Calc Batch)
        "s4_h": "Batch Multi-Page Writer Labels from Calc Table",
        "col_map": "Column Mapping (1=A, 2=B, 3=C, 4=D; 0=Unused):",
        "c_title": "Title:",
        "c_sub": "Subtitle:",
        "c_code": "QR/Code:",
        "c_qty": "Qty:",
        "hdr_row": "Row 1 is header row",
        "open_sample": "Open Sample Calc Table",
        "run_batch": "Generate Writer Label Document",
        "s4_note": "Reads product/shipping rows from an open Calc spreadsheet and repeats each by Qty.\nUse Start # > 1 to resume on a partially used label sheet.",
    },
    "tr": {
        "win_title": "LibreTNX — Tanex Etiket Stüdyosu & Margin Kontrol Merkezi",
        "tab_0": "1. Şablonlar",
        "tab_1": "2. Margin / Tolerans",
        "tab_2": "3. Klonla",
        "tab_3": "4. QR & Barkod",
        "tab_4": "5. Calc Toplu",
        "ready": "Hazır.",
        "close": "Kapat",
        "lang_btn": "EN / TR",
        # Tab 0
        "s0_h1": "Tanex Model Seçimi ve Sayfa/Etiket Geometrisi",
        "cat_all": "Tümü",
        "cat_a6": "A6 / Cep (OFC & A6)",
        "cat_a4": "A4 Lazer (TW Serisi)",
        "cat_prof": "Kayıtlı Profillerim",
        "category": "Kategori:",
        "model": "Model:",
        "page_w": "Sayfa G:",
        "page_h": "Sayfa Y:",
        "cols": "Sütun:",
        "rows": "Satır:",
        "lbl_w": "Etiket G:",
        "lbl_h": "Etiket Y:",
        "left_m": "Sol Boş.:",
        "top_m": "Üst Boş.:",
        "h_gap": "Y.Ara:",
        "v_gap": "D.Ara:",
        "s0_tol_h": "Başlangıç Lazer Toleransı, İç Boşluk ve Besleme Modu (mm)",
        "x_off": "X Ofset:",
        "y_off": "Y Ofset:",
        "padding": "İç Boşluk:",
        "pages": "Syf:",
        "a4_mode_lbl": "A6 Besleme:",
        "a4_modes_0": "Doğrudan ISO A6 Dikey (105x148 mm)",
        "a4_modes_1": "A4 Taşıyıcı — Üst Orta (Önerilen Bypass)",
        "a4_modes_2": "A4 Taşıyıcı — Üst Sol",
        "show_borders": "Kesim kılavuz çizgilerini göster",
        "calib_test": "Kalibrasyon test no yaz (+ #No)",
        "prof_name": "Profil Adı:",
        "swap_wh": "Etiket En / Boy Çevir",
        "save_prof": "Profil Kaydet",
        "del_prof": "Sil",
        "create_writer": "Writer'da Etiket Sayfası Oluştur",
        "create_calc": "Calc'ta Etiket Izgarası Oluştur",
        "no_profiles": "Henüz kayıtlı profiliniz yok. Ölçü ve ofsetleri girip 'Profil Kaydet'e basın.",
        "warn_safe": "Yazıcı kenar boşluğu: Güvenli (>= 4.0 mm).",
        "warn_prefix": "Uyarı: ",
        "grid_summary": "Düzen: {cols}x{rows} = {per_page} etiket/sayfa | Güvenli iç alan: {iw:.1f}x{ih:.1f} mm\n{notes}",
        # Tab 1 (Margin Tool)
        "s1_no_doc": "Aktif belgede LibreTNX şablonu yok. Önce '1. Şablonlar' sekmesinden oluşturun.",
        "s1_nudge_h": "Kağıt Ofseti, Dış Kenar & Satır/Sütun Aralığı (mm):",
        "step_mm": "Adım (mm):",
        "left_ext": "Sol Dış:",
        "top_ext": "Üst Dış:",
        "col_gap": "Sütun Arası (X):",
        "row_gap": "Satır Arası (Y):",
        "s1_pad_h": "Etiket İçi Güvenli Kenarlık / Tolerans Payı (Padding — mm):",
        "pad_l": "Sol:",
        "pad_r": "Sağ:",
        "pad_t": "Üst:",
        "pad_b": "Alt:",
        "eq_all": "Tümüne Eşitle",
        "safe_laser": "Lazer Güvenli Sınır Koru (>=4.5 mm)",
        "test_page": "Test / Kalibrasyon Sayfası Oluştur",
        "s1_chk_brd": "Kesim kılavuz çizgilerini göster (Test için açık, baskıda kapalı)",
        "s1_aln_h": "Tüm Etiketlerin İçerik Hizalaması:",
        "al_top": "Üst",
        "al_vc": "D.Orta",
        "al_bot": "Alt",
        "al_left": "Sola",
        "al_hc": "Y.Orta",
        "al_right": "Sağa",
        "apply_live": "Canlı Uygula",
        "save_calib": "Kalibrasyonu Profile Kaydet",
        # Tab 2 (Clone)
        "s2_info": "Kaynak etiketi seçin ve çoğaltma yöntemini belirleyin:",
        "src_lbl": "Kaynak Etiket No:",
        "avail_fmt": "(Mevcut: {tot} etiket)",
        "clone_mode": "Çoğaltma Modu:",
        "cm_0": "Tüm Sayfayı Doldur (1..N)",
        "cm_1": "Başlangıçtan N Adet Klonla (Yarım Sayfa / Çoklu Sayfa)",
        "cm_2": "Özel Etiket Listesi (örn: 1,3,5-10)",
        "start_no": "Başlangıç No:",
        "copies": "Kopya Adedi:",
        "custom_list": "Özel Liste:",
        "seq_start": "Sıra No Başlangıcı ({NO}):",
        "s2_tip": "İpucu: Etiketin içine {NO} veya {NO:001} yazarsanız her klonda otomatik artar.\nBiçimlendirme, yazı tipi, renk ve eklenen QR/Barkod görselleri birebir kopyalanır.",
        "q_fill": "Hızlı: 1. Etiketi Tüm Sayfaya Yay",
        "q_clear": "Kaynak Dışındaki Etiketleri Temizle",
        "run_clone": "Seçili Klonlama Ayarını Uygula",
        # Tab 3 (QR & Barcode)
        "s3_hdr": "Vektör SVG QR Kod & Barkod Oluşturucu",
        "code_type": "Kod Türü:",
        "kt_0": "QR Kod (UTF-8 Türkçe / URL / Metin)",
        "kt_1": "Code 128 (Alfanümerik / Stok Kodu)",
        "kt_2": "EAN-13 (12 veya 13 Rakam)",
        "kt_3": "Code 39 (Büyük Harf / Rakam)",
        "code_data": "Veri / Metin:",
        "qr_ecc": "QR Hata Düz.:",
        "show_hr_txt": "Barkod altında okunabilir metni göster",
        "auto_fit": "Etiketin güvenli iç boşluğuna göre otomatik sığdır (Önerilen)",
        "width_mm": "Genişlik (mm):",
        "height_mm": "Yükseklik (mm):",
        "target": "Hedef:",
        "tg_0": "Aktif Etikete / Seçili Calc Hücresine Ekle",
        "tg_1": "Tüm Etiketlere Ekle",
        "tg_2": "(Calc) Seçili Sütundan Yan Sütuna Toplu Barkod Üret",
        "s3_note": "Vektör SVG olarak belgeye gömülür; lazer yazıcıda piksellenme olmadan net çıkar.\nEAN-13 için 12 hane girerseniz 13. kontrol hanesi otomatik hesaplanır.",
        "run_barcode": "QR Kod / Barkod Oluştur ve Ekle",
        # Tab 4 (Calc Batch)
        "s4_h": "Calc Veri Tablosundan Çok Sayfalı Writer Etiket Üretimi",
        "col_map": "Sütun Eşleştirme (1=A, 2=B, 3=C, 4=D; 0=Kullanma):",
        "c_title": "Başlık:",
        "c_sub": "Alt Bilgi:",
        "c_code": "QR/Kod:",
        "c_qty": "Adet:",
        "hdr_row": "1. satır sütun başlığıdır",
        "open_sample": "Örnek Calc Veri Tablosu Aç",
        "run_batch": "Writer Etiket Belgesi Üret",
        "s4_note": "Açık bir Calc tablosundaki ürün/kargo satırlarından kopya adedine göre baskı hazırlar.\nYarım kalmış etiket sayfası için Başlangıç Etiket sayısını 2, 3... yapabilirsiniz.",
    },
}


def tr(lang: str, key: str, **kwargs) -> str:
    table = _STRINGS.get(lang, _STRINGS["en"])
    text = table.get(key, _STRINGS["en"].get(key, key))
    if kwargs:
        return text.format(**kwargs)
    return text

# ==========================================================================
# MODULE: catalog.py
# ==========================================================================
"""Tanex A4 (TW series) and A6 / Pocket (OFC series) label catalog and user profile management."""

from dataclasses import dataclass, asdict
import json
import os
from typing import Dict, List, Optional, Tuple


@dataclass
class LabelModel:
    """Millimetric geometry of a Tanex label sheet model."""

    code: str
    name: str
    category: str  # "A6" or "A4"
    page_w: float
    page_h: float
    label_w: float
    label_h: float
    cols: int
    rows: int
    left_margin: float
    top_margin: float
    h_gap: float
    v_gap: float
    default_padding: float = 1.5
    notes: str = ""

    @property
    def per_page(self) -> int:
        return self.cols * self.rows

    @property
    def h_pitch(self) -> float:
        return self.label_w + self.h_gap

    @property
    def v_pitch(self) -> float:
        return self.label_h + self.v_gap

    def label_rect(self, index_zero_based: int, offset_x: float = 0.0, offset_y: float = 0.0) -> Tuple[float, float, float, float]:
        """Returns (x_mm, y_mm, w_mm, h_mm) for a 0-based label index."""
        col = index_zero_based % self.cols
        row = index_zero_based // self.cols
        x = self.left_margin + col * self.h_pitch + offset_x
        y = self.top_margin + row * self.v_pitch + offset_y
        return (round(x, 3), round(y, 3), round(self.label_w, 3), round(self.label_h, 3))

    def with_a4_carrier(self, align: str = "CENTER") -> "LabelModel":
        """Embeds a small (A6) sheet onto a standard A4 Portrait (210x297 mm) page for bypass-tray feeding.

        align: 'CENTER' (center-fed manual tray, +52.5 mm) or 'LEFT' (left-aligned manual tray, +0 mm).
        """
        if self.page_w >= 200.0 and self.page_h >= 280.0:
            return self
        shift_x = max(0.0, (210.0 - self.page_w) / 2.0) if align.upper() == "CENTER" else 0.0
        return LabelModel(
            code=self.code,
            name=f"{self.name} [A4 {align.title()}]",
            category=self.category,
            page_w=210.0,
            page_h=297.0,
            label_w=self.label_w,
            label_h=self.label_h,
            cols=self.cols,
            rows=self.rows,
            left_margin=round(self.left_margin + shift_x, 3),
            top_margin=self.top_margin,
            h_gap=self.h_gap,
            v_gap=self.v_gap,
            default_padding=self.default_padding,
            notes=self.notes,
        )

    def edge_clearance_warnings(self, offset_x: float = 0.0, offset_y: float = 0.0, min_printer_margin: float = 4.0) -> List[str]:
        """Returns warnings if any label sits inside a laser printer's ~4 mm unprintable margin."""
        warnings = []
        left = self.left_margin + offset_x
        top = self.top_margin + offset_y
        right_end = self.left_margin + (self.cols - 1) * self.h_pitch + self.label_w + offset_x
        bottom_end = self.top_margin + (self.rows - 1) * self.v_pitch + self.label_h + offset_y
        right_margin = self.page_w - right_end
        bottom_margin = self.page_h - bottom_end

        if left < min_printer_margin:
            warnings.append(f"Left edge ({left:.1f} mm) < {min_printer_margin:.1f} mm")
        if top < min_printer_margin:
            warnings.append(f"Top edge ({top:.1f} mm) < {min_printer_margin:.1f} mm")
        if right_margin < min_printer_margin:
            warnings.append(f"Right edge ({right_margin:.1f} mm) < {min_printer_margin:.1f} mm")
        if bottom_margin < min_printer_margin:
            warnings.append(f"Bottom edge ({bottom_margin:.1f} mm) < {min_printer_margin:.1f} mm")
        return warnings

    def to_dict(self) -> Dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> "LabelModel":
        return cls(
            code=str(data["code"]),
            name=str(data.get("name", data["code"])),
            category=str(data.get("category", "A4")),
            page_w=float(data["page_w"]),
            page_h=float(data["page_h"]),
            label_w=float(data["label_w"]),
            label_h=float(data["label_h"]),
            cols=int(data["cols"]),
            rows=int(data["rows"]),
            left_margin=float(data["left_margin"]),
            top_margin=float(data["top_margin"]),
            h_gap=float(data["h_gap"]),
            v_gap=float(data["v_gap"]),
            default_padding=float(data.get("default_padding", 1.5)),
            notes=str(data.get("notes", "")),
        )


# Standard ISO A6 (105x148 mm) for all OFC/A6 sheets prevents laser printer drivers from auto-rotating custom sizes!
BUILTIN_MODELS: List[LabelModel] = [
    # --- A6 / Pocket Models (OFC Series) ---
    LabelModel(
        code="OFC-116",
        name="Tanex OFC-116 (32 x 22 mm, 18 labels, A6)",
        category="A6",
        page_w=105.0,
        page_h=148.0,
        label_w=32.0,
        label_h=22.0,
        cols=3,
        rows=6,
        left_margin=4.3,
        top_margin=0.4,
        h_gap=1.9,
        v_gap=3.1,
        default_padding=1.8,
        notes="105x148 mm ISO A6 (3x6). If your printer rotates A6, use 'A4 Carrier - Top Center' feed mode.",
    ),
    LabelModel(
        code="OFC-104",
        name="Tanex OFC-104 / OFV-104 (8 x 12 mm, 110 labels, A6)",
        category="A6",
        page_w=105.0,
        page_h=148.0,
        label_w=8.0,
        label_h=12.0,
        cols=10,
        rows=11,
        left_margin=4.4,
        top_margin=1.2,
        h_gap=1.8,
        v_gap=1.4,
        default_padding=0.6,
        notes="10x11 = 110 micro office labels on ISO A6.",
    ),
    LabelModel(
        code="OFC-106",
        name="Tanex OFC-106 (12 x 17 mm, 56 labels, A6)",
        category="A6",
        page_w=105.0,
        page_h=148.0,
        label_w=12.0,
        label_h=17.0,
        cols=7,
        rows=8,
        left_margin=4.5,
        top_margin=1.2,
        h_gap=2.0,
        v_gap=1.4,
        default_padding=0.8,
        notes="7x8 = 56 small price/office labels on ISO A6.",
    ),
    LabelModel(
        code="OFC-110",
        name="Tanex OFC-110 (22 x 16 mm, 32 labels, A6)",
        category="A6",
        page_w=105.0,
        page_h=148.0,
        label_w=22.0,
        label_h=16.0,
        cols=4,
        rows=8,
        left_margin=4.7,
        top_margin=2.0,
        h_gap=2.5,
        v_gap=2.2,
        default_padding=1.2,
        notes="4x8 = 32 compact product/barcode labels on ISO A6.",
    ),
    LabelModel(
        code="OFC-118",
        name="Tanex OFC-118 (50 x 23 mm, 12 labels, A6)",
        category="A6",
        page_w=105.0,
        page_h=148.0,
        label_w=50.0,
        label_h=23.0,
        cols=2,
        rows=6,
        left_margin=1.5,
        top_margin=1.2,
        h_gap=2.0,
        v_gap=1.5,
        default_padding=2.0,
        notes="2x6 = 12 wide shelf/office labels on ISO A6.",
    ),
    LabelModel(
        code="OFC-120",
        name="Tanex OFC-120 (52 x 34 mm, 8 labels, A6)",
        category="A6",
        page_w=105.0,
        page_h=148.0,
        label_w=52.0,
        label_h=34.0,
        cols=2,
        rows=4,
        left_margin=0.3,
        top_margin=2.0,
        h_gap=0.4,
        v_gap=2.5,
        default_padding=2.2,
        notes="2x4 = 8 medium labels on ISO A6.",
    ),
    LabelModel(
        code="A6-TEK",
        name="Tanex A6 Full Sheet (105 x 148 mm, 1 label)",
        category="A6",
        page_w=105.0,
        page_h=148.0,
        label_w=105.0,
        label_h=148.0,
        cols=1,
        rows=1,
        left_margin=0.0,
        top_margin=0.0,
        h_gap=0.0,
        v_gap=0.0,
        default_padding=5.0,
        notes="Single full-bleed A6 shipping/parcel label.",
    ),
    LabelModel(
        code="A6-4LU",
        name="Tanex A6 Quartered (52.5 x 74 mm, 4 labels)",
        category="A6",
        page_w=105.0,
        page_h=148.0,
        label_w=52.5,
        label_h=74.0,
        cols=2,
        rows=2,
        left_margin=0.0,
        top_margin=0.0,
        h_gap=0.0,
        v_gap=0.0,
        default_padding=4.0,
        notes="2x2 A6 split address/shipping labels.",
    ),
    # --- Popular A4 Laser Models (TW Series) ---
    LabelModel(
        code="TW-2021",
        name="Tanex TW-2021 (63.5 x 38.1 mm, 21 labels, A4 - Most Popular)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=63.5,
        label_h=38.1,
        cols=3,
        rows=7,
        left_margin=7.2,
        top_margin=15.15,
        h_gap=2.54,
        v_gap=0.0,
        default_padding=2.0,
        notes="Avery L7160 compatible 3x7 address, barcode & product labels.",
    ),
    LabelModel(
        code="TW-2014",
        name="Tanex TW-2014 (99.1 x 38.1 mm, 14 labels, A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=99.1,
        label_h=38.1,
        cols=2,
        rows=7,
        left_margin=4.67,
        top_margin=15.15,
        h_gap=2.5,
        v_gap=0.0,
        default_padding=2.5,
        notes="Avery L7163 compatible 2x7 wide address/shipping labels.",
    ),
    LabelModel(
        code="TW-2008",
        name="Tanex TW-2008 (99.1 x 67.7 mm, 8 labels, A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=99.1,
        label_h=67.7,
        cols=2,
        rows=4,
        left_margin=4.67,
        top_margin=13.04,
        h_gap=2.5,
        v_gap=0.0,
        default_padding=3.0,
        notes="Avery L7165 compatible 2x4 parcel/shelf labels.",
    ),
    LabelModel(
        code="TW-2204",
        name="Tanex TW-2204 (105 x 148.5 mm, 4x A6 on A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=105.0,
        label_h=148.5,
        cols=2,
        rows=2,
        left_margin=0.0,
        top_margin=0.0,
        h_gap=0.0,
        v_gap=0.0,
        default_padding=5.0,
        notes="4 full A6 shipping/logistics labels on one A4 sheet.",
    ),
    LabelModel(
        code="TW-2004",
        name="Tanex TW-2004 (99.1 x 139 mm, 4 labels w/ margins, A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=99.1,
        label_h=139.0,
        cols=2,
        rows=2,
        left_margin=4.63,
        top_margin=9.5,
        h_gap=2.54,
        v_gap=0.0,
        default_padding=3.5,
        notes="Avery L7169 compatible 2x2 parcel/binder labels.",
    ),
    LabelModel(
        code="TW-2065",
        name="Tanex TW-2065 (38.1 x 21.2 mm, 65 mini labels, A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=38.1,
        label_h=21.2,
        cols=5,
        rows=13,
        left_margin=4.67,
        top_margin=10.9,
        h_gap=2.54,
        v_gap=0.0,
        default_padding=1.2,
        notes="Avery L7651 compatible 5x13 mini barcode & price labels.",
    ),
    LabelModel(
        code="TW-2040",
        name="Tanex TW-2040 (52.5 x 29.7 mm, 40 labels, A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=52.5,
        label_h=29.7,
        cols=4,
        rows=10,
        left_margin=0.0,
        top_margin=0.0,
        h_gap=0.0,
        v_gap=0.0,
        default_padding=3.5,
        notes="4x10 edge-to-edge barcode & product labels.",
    ),
    LabelModel(
        code="TW-2024",
        name="Tanex TW-2024 (64 x 33.9 mm, 24 labels, A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=64.0,
        label_h=33.9,
        cols=3,
        rows=8,
        left_margin=6.46,
        top_margin=13.06,
        h_gap=2.54,
        v_gap=0.0,
        default_padding=2.0,
        notes="Avery L7159 compatible 3x8 address/product labels.",
    ),
    LabelModel(
        code="TW-2037",
        name="Tanex TW-2037 (70 x 37.1 mm, 24 edge-to-edge labels, A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=70.0,
        label_h=37.1,
        cols=3,
        rows=8,
        left_margin=0.0,
        top_margin=0.0,
        h_gap=0.0,
        v_gap=0.0,
        default_padding=3.5,
        notes="3x8 edge-to-edge address/barcode labels.",
    ),
    LabelModel(
        code="TW-2016",
        name="Tanex TW-2016 (99.1 x 33.9 mm, 16 labels, A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=99.1,
        label_h=33.9,
        cols=2,
        rows=8,
        left_margin=4.67,
        top_margin=13.02,
        h_gap=2.5,
        v_gap=0.0,
        default_padding=2.0,
        notes="Avery L7162 compatible 2x8 file/barcode labels.",
    ),
    LabelModel(
        code="TW-2010",
        name="Tanex TW-2010 (99.1 x 57 mm, 10 labels, A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=99.1,
        label_h=57.0,
        cols=2,
        rows=5,
        left_margin=4.67,
        top_margin=6.0,
        h_gap=2.5,
        v_gap=0.0,
        default_padding=2.5,
        notes="Avery L7173 compatible 2x5 shipping/barcode labels.",
    ),
    LabelModel(
        code="TW-2012",
        name="Tanex TW-2012 (63.5 x 72 mm, 12 labels, A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=63.5,
        label_h=72.0,
        cols=3,
        rows=4,
        left_margin=7.2,
        top_margin=4.5,
        h_gap=2.54,
        v_gap=0.0,
        default_padding=2.5,
        notes="3x4 portrait medium product labels.",
    ),
    LabelModel(
        code="TW-2006",
        name="Tanex TW-2006 (99.1 x 93.1 mm, 6 labels, A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=99.1,
        label_h=93.1,
        cols=2,
        rows=3,
        left_margin=4.67,
        top_margin=8.81,
        h_gap=2.5,
        v_gap=0.0,
        default_padding=3.0,
        notes="Avery L7166 compatible 2x3 shelf/box labels.",
    ),
    LabelModel(
        code="TW-2106",
        name="Tanex TW-2106 (70 x 148.5 mm, 6 tall labels, A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=70.0,
        label_h=148.5,
        cols=3,
        rows=2,
        left_margin=0.0,
        top_margin=0.0,
        h_gap=0.0,
        v_gap=0.0,
        default_padding=4.5,
        notes="3x2 tall strip logistics labels.",
    ),
    LabelModel(
        code="TW-2003",
        name="Tanex TW-2003 (210 x 99 mm, 3 labels, A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=210.0,
        label_h=99.0,
        cols=1,
        rows=3,
        left_margin=0.0,
        top_margin=0.0,
        h_gap=0.0,
        v_gap=0.0,
        default_padding=5.0,
        notes="1x3 wide binder spine & carton labels.",
    ),
    LabelModel(
        code="TW-2002",
        name="Tanex TW-2002 (199.6 x 143.5 mm, 2x ~A5 labels, A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=199.6,
        label_h=143.5,
        cols=1,
        rows=2,
        left_margin=5.2,
        top_margin=4.97,
        h_gap=0.0,
        v_gap=0.0,
        default_padding=4.0,
        notes="Avery L7168 compatible 1x2 large shipping labels.",
    ),
    LabelModel(
        code="TW-2001",
        name="Tanex TW-2001 (199.6 x 289.1 mm, 1 label w/ margins, A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=199.6,
        label_h=289.1,
        cols=1,
        rows=1,
        left_margin=5.2,
        top_margin=3.98,
        h_gap=0.0,
        v_gap=0.0,
        default_padding=4.0,
        notes="Avery L7167 compatible full-page label with margins.",
    ),
    LabelModel(
        code="TW-2000",
        name="Tanex TW-2000 (210 x 297 mm, Full A4 sheet)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=210.0,
        label_h=297.0,
        cols=1,
        rows=1,
        left_margin=0.0,
        top_margin=0.0,
        h_gap=0.0,
        v_gap=0.0,
        default_padding=6.0,
        notes="Full A4 uncut adhesive sheet.",
    ),
    LabelModel(
        code="TW-2027",
        name="Tanex TW-2027 (70 x 32.1 mm, 27 labels, A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=70.0,
        label_h=32.125,
        cols=3,
        rows=9,
        left_margin=0.0,
        top_margin=3.9,
        h_gap=0.0,
        v_gap=0.0,
        default_padding=3.5,
        notes="3x9 product and barcode labels.",
    ),
    LabelModel(
        code="TW-2044",
        name="Tanex TW-2044 (48.5 x 25.4 mm, 44 labels, A4)",
        category="A4",
        page_w=210.0,
        page_h=297.0,
        label_w=48.5,
        label_h=25.4,
        cols=4,
        rows=11,
        left_margin=8.0,
        top_margin=8.8,
        h_gap=0.0,
        v_gap=0.0,
        default_padding=1.5,
        notes="4x11 inventory and barcode labels.",
    ),
]


def _default_profiles_path() -> str:
    cfg = os.path.join(os.path.expanduser("~"), ".config", "libreoffice", "4", "user")
    if os.path.isdir(os.path.dirname(cfg)):
        os.makedirs(cfg, exist_ok=True)
        return os.path.join(cfg, "libretnx_profiles.json")
    return os.path.join(os.path.expanduser("~"), ".libretnx_profiles.json")


def load_user_profiles(path: Optional[str] = None) -> Dict[str, Dict]:
    """Loads user-saved calibrated or custom label profiles (migrating legacy profiles if present)."""
    p = path or _default_profiles_path()
    if not os.path.isfile(p) and path is None:
        legacy = os.path.join(os.path.dirname(p), "tanex_etiket_profiles.json")
        if os.path.isfile(legacy):
            p = legacy
    if not os.path.isfile(p):
        return {}
    try:
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_user_profile(
    profile_name: str,
    model: LabelModel,
    offset_x: float = 0.0,
    offset_y: float = 0.0,
    padding: float = 1.5,
    show_borders: bool = False,
    path: Optional[str] = None,
) -> str:
    p = path or _default_profiles_path()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    profiles = load_user_profiles(p)
    profiles[profile_name] = {
        "model": model.to_dict(),
        "offset_x": float(offset_x),
        "offset_y": float(offset_y),
        "padding": float(padding),
        "show_borders": bool(show_borders),
    }
    with open(p, "w", encoding="utf-8") as f:
        json.dump(profiles, f, ensure_ascii=False, indent=2)
    return p


def delete_user_profile(profile_name: str, path: Optional[str] = None) -> bool:
    p = path or _default_profiles_path()
    profiles = load_user_profiles(p)
    if profile_name in profiles:
        del profiles[profile_name]
        with open(p, "w", encoding="utf-8") as f:
            json.dump(profiles, f, ensure_ascii=False, indent=2)
        return True
    return False


def get_all_models(category: Optional[str] = None) -> List[LabelModel]:
    if not category or category == "ALL":
        return list(BUILTIN_MODELS)
    return [m for m in BUILTIN_MODELS if m.category == category]


def get_model_by_code(code: str) -> Optional[LabelModel]:
    norm = code.strip().upper()
    if norm == "OFV-104":
        norm = "OFC-104"
    for m in BUILTIN_MODELS:
        if m.code.upper() == norm:
            return m
    return None

# ==========================================================================
# MODULE: barcode_qr.py
# ==========================================================================
"""Sıfır bağımlılıklı saf Python QR Kod (ISO/IEC 18004) ve Barkod (Code 128, EAN-13, Code 39) SVG üreticisi."""

import xml.sax.saxutils as saxutils
from typing import Dict, List, Optional, Tuple


# ============================================================================
# QR KOD ÜRETİCİ (ISO/IEC 18004, Sürüm 1..10, UTF-8 Bayt Modu, ECC L/M/Q/H)
# ============================================================================

# GF(256) ilkel polinom: x^8 + x^4 + x^3 + x^2 + 1 (0x11D)
_GF_EXP = [0] * 512
_GF_LOG = [0] * 256
_x = 1
for _i in range(255):
    _GF_EXP[_i] = _x
    _GF_LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _GF_EXP[_i] = _GF_EXP[_i - 255]


def _gf_mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _GF_EXP[_GF_LOG[a] + _GF_LOG[b]]


def _rs_generator(ec_len: int) -> List[int]:
    poly = [1]
    for i in range(ec_len):
        factor = [1, _GF_EXP[i]]
        nxt = [0] * (len(poly) + 1)
        for j, a in enumerate(poly):
            for k, b in enumerate(factor):
                nxt[j + k] ^= _gf_mul(a, b)
        poly = nxt
    return poly


def _rs_encode(data: List[int], ec_len: int) -> List[int]:
    gen = _rs_generator(ec_len)
    res = list(data) + [0] * ec_len
    for i in range(len(data)):
        coef = res[i]
        if coef != 0:
            for j in range(1, len(gen)):
                res[i + j] ^= _gf_mul(gen[j], coef)
    return res[len(data):]


# (ec_per_block, g1_blocks, g1_data, g2_blocks, g2_data)
_QR_EC_TABLE: Dict[int, Dict[str, Tuple[int, int, int, int, int]]] = {
    1:  {"L": (7, 1, 19, 0, 0),   "M": (10, 1, 16, 0, 0),  "Q": (13, 1, 13, 0, 0),  "H": (17, 1, 9, 0, 0)},
    2:  {"L": (10, 1, 34, 0, 0),  "M": (16, 1, 28, 0, 0),  "Q": (22, 1, 22, 0, 0),  "H": (28, 1, 16, 0, 0)},
    3:  {"L": (15, 1, 55, 0, 0),  "M": (26, 1, 44, 0, 0),  "Q": (18, 2, 17, 0, 0),  "H": (22, 2, 13, 0, 0)},
    4:  {"L": (20, 1, 80, 0, 0),  "M": (18, 2, 32, 0, 0),  "Q": (26, 2, 24, 0, 0),  "H": (16, 4, 9, 0, 0)},
    5:  {"L": (26, 1, 108, 0, 0), "M": (24, 2, 43, 0, 0),  "Q": (18, 2, 15, 2, 16), "H": (22, 2, 11, 2, 12)},
    6:  {"L": (18, 2, 68, 0, 0),  "M": (16, 4, 27, 0, 0),  "Q": (24, 4, 19, 0, 0),  "H": (28, 4, 15, 0, 0)},
    7:  {"L": (20, 2, 78, 0, 0),  "M": (18, 4, 31, 0, 0),  "Q": (18, 2, 14, 4, 15), "H": (26, 4, 13, 1, 14)},
    8:  {"L": (24, 2, 97, 0, 0),  "M": (22, 2, 38, 2, 39), "Q": (22, 4, 18, 2, 19), "H": (26, 4, 14, 2, 15)},
    9:  {"L": (30, 2, 116, 0, 0), "M": (22, 3, 36, 2, 37), "Q": (20, 4, 16, 4, 17), "H": (24, 4, 12, 4, 13)},
    10: {"L": (18, 2, 68, 2, 69), "M": (26, 4, 43, 1, 44), "Q": (24, 6, 19, 2, 20), "H": (28, 6, 15, 2, 16)},
}

_QR_ALIGN: Dict[int, List[int]] = {
    1: [],
    2: [6, 18],
    3: [6, 22],
    4: [6, 26],
    5: [6, 30],
    6: [6, 34],
    7: [6, 22, 38],
    8: [6, 24, 42],
    9: [6, 26, 46],
    10: [6, 28, 50],
}

_ECC_FORMAT_BITS = {"L": 0b01, "M": 0b00, "Q": 0b11, "H": 0b10}


def _bch_format(ecc: str, mask: int) -> int:
    data = (_ECC_FORMAT_BITS[ecc] << 3) | mask
    rem = data << 10
    gen = 0b10100110111
    for i in range(14, 9, -1):
        if (rem >> i) & 1:
            rem ^= gen << (i - 10)
    return ((data << 10) | rem) ^ 0b101010000010010


def _bch_version(version: int) -> int:
    rem = version << 12
    gen = 0b1111100100101
    for i in range(17, 11, -1):
        if (rem >> i) & 1:
            rem ^= gen << (i - 12)
    return (version << 12) | rem


def _qr_choose_version(byte_len: int, ecc: str) -> int:
    for v in range(1, 11):
        _, b1, d1, b2, d2 = _QR_EC_TABLE[v][ecc]
        total_data_bytes = b1 * d1 + b2 * d2
        cc_bits = 8 if v <= 9 else 16
        needed_bits = 4 + cc_bits + byte_len * 8
        if (needed_bits + 7) // 8 <= total_data_bytes:
            return v
    raise ValueError(f"QR verisi çok uzun ({byte_len} bayt, ECC={ecc}). Maksimum Sürüm 10 kapasitesi aşıldı.")


def _qr_encode_data(payload: bytes, version: int, ecc: str) -> List[int]:
    ec_len, b1, d1, b2, d2 = _QR_EC_TABLE[version][ecc]
    total_data = b1 * d1 + b2 * d2
    cc_bits = 8 if version <= 9 else 16

    bits: List[int] = []

    def push(val: int, width: int) -> None:
        for i in range(width - 1, -1, -1):
            bits.append((val >> i) & 1)

    push(0b0100, 4)  # Byte mode
    push(len(payload), cc_bits)
    for b in payload:
        push(b, 8)

    max_bits = total_data * 8
    term = min(4, max_bits - len(bits))
    bits.extend([0] * term)
    while len(bits) % 8 != 0:
        bits.append(0)

    data_bytes = []
    for i in range(0, len(bits), 8):
        val = 0
        for j in range(8):
            val = (val << 1) | bits[i + j]
        data_bytes.append(val)

    pad_cycle = (0xEC, 0x11)
    idx = 0
    while len(data_bytes) < total_data:
        data_bytes.append(pad_cycle[idx & 1])
        idx += 1

    # Bloklara ayır ve RS hata düzeltme kodlarını üret
    data_blocks: List[List[int]] = []
    ec_blocks: List[List[int]] = []
    pos = 0
    for count, dsize in ((b1, d1), (b2, d2)):
        for _ in range(count):
            blk = data_bytes[pos:pos + dsize]
            pos += dsize
            data_blocks.append(blk)
            ec_blocks.append(_rs_encode(blk, ec_len))

    # Interleave
    interleaved: List[int] = []
    max_d = max(len(b) for b in data_blocks)
    for i in range(max_d):
        for blk in data_blocks:
            if i < len(blk):
                interleaved.append(blk[i])
    for i in range(ec_len):
        for ec in ec_blocks:
            interleaved.append(ec[i])

    out_bits: List[int] = []
    for byte in interleaved:
        for i in range(7, -1, -1):
            out_bits.append((byte >> i) & 1)
    if 2 <= version <= 6:
        out_bits.extend([0] * 7)
    return out_bits


def _qr_build_matrix(version: int, ecc: str, payload: bytes) -> List[List[int]]:
    size = 17 + 4 * version
    mat = [[0] * size for _ in range(size)]
    reserved = [[False] * size for _ in range(size)]

    def set_fn(r: int, c: int, val: int) -> None:
        mat[r][c] = val
        reserved[r][c] = True

    def place_finder(r0: int, c0: int) -> None:
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = r0 + dr, c0 + dc
                if 0 <= r < size and 0 <= c < size:
                    if 0 <= dr <= 6 and 0 <= dc <= 6:
                        on = (dr in (0, 6) or dc in (0, 6) or (2 <= dr <= 4 and 2 <= dc <= 4))
                        set_fn(r, c, 1 if on else 0)
                    else:
                        set_fn(r, c, 0)

    place_finder(0, 0)
    place_finder(0, size - 7)
    place_finder(size - 7, 0)

    # Timing patterns
    for i in range(8, size - 8):
        val = 1 if i % 2 == 0 else 0
        if not reserved[6][i]:
            set_fn(6, i, val)
        if not reserved[i][6]:
            set_fn(i, 6, val)

    # Dark module
    set_fn(size - 8, 8, 1)

    # Alignment patterns
    coords = _QR_ALIGN[version]
    for r0 in coords:
        for c0 in coords:
            if reserved[r0][c0]:
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    on = (abs(dr) == 2 or abs(dc) == 2 or (dr == 0 and dc == 0))
                    set_fn(r0 + dr, c0 + dc, 1 if on else 0)

    # Format info alanlarını rezerve et
    for i in range(9):
        if i != 6:
            reserved[8][i] = True
            reserved[i][8] = True
    for i in range(8):
        reserved[8][size - 1 - i] = True
        if i < 7:
            reserved[size - 1 - i][8] = True

    # Version info (v >= 7)
    if version >= 7:
        vbits = _bch_version(version)
        for i in range(18):
            bit = (vbits >> i) & 1
            r = i // 3
            c = size - 11 + (i % 3)
            set_fn(r, c, bit)
            set_fn(c, r, bit)

    # Veriyi zikzak yerleştir
    code_bits = _qr_encode_data(payload, version, ecc)
    bit_idx = 0
    col = size - 1
    upward = True
    while col > 0:
        if col == 6:
            col -= 1
        row_range = range(size - 1, -1, -1) if upward else range(size)
        for r in row_range:
            for dc in (0, -1):
                c = col + dc
                if not reserved[r][c]:
                    mat[r][c] = code_bits[bit_idx] if bit_idx < len(code_bits) else 0
                    bit_idx += 1
        upward = not upward
        col -= 2

    def mask_cond(m: int, r: int, c: int) -> bool:
        if m == 0:
            return (r + c) % 2 == 0
        if m == 1:
            return r % 2 == 0
        if m == 2:
            return c % 3 == 0
        if m == 3:
            return (r + c) % 3 == 0
        if m == 4:
            return ((r // 2) + (c // 3)) % 2 == 0
        if m == 5:
            return ((r * c) % 2 + (r * c) % 3) == 0
        if m == 6:
            return (((r * c) % 2 + (r * c) % 3) % 2) == 0
        return (((r + c) % 2 + (r * c) % 3) % 2) == 0

    def apply_format(grid: List[List[int]], m: int) -> None:
        f = _bch_format(ecc, m)
        for i in range(15):
            bit = (f >> i) & 1
            # Yatay / Dikey format bitleri
            if i < 6:
                grid[8][i] = bit
            elif i < 8:
                grid[8][i + 1] = bit
            elif i == 8:
                grid[7][8] = bit
            else:
                grid[14 - i][8] = bit

            if i < 7:
                grid[size - 1 - i][8] = bit
            elif i == 7:
                grid[8][size - 8] = bit
            else:
                grid[8][size - 15 + i] = bit

    def penalty(grid: List[List[int]]) -> int:
        score = 0
        # Kural 1: satır ve sütunlarda 5+ ardışık aynı modül
        for r in range(size):
            run_val = grid[r][0]
            run_len = 1
            for c in range(1, size):
                if grid[r][c] == run_val:
                    run_len += 1
                else:
                    if run_len >= 5:
                        score += 3 + (run_len - 5)
                    run_val = grid[r][c]
                    run_len = 1
            if run_len >= 5:
                score += 3 + (run_len - 5)
        for c in range(size):
            run_val = grid[0][c]
            run_len = 1
            for r in range(1, size):
                if grid[r][c] == run_val:
                    run_len += 1
                else:
                    if run_len >= 5:
                        score += 3 + (run_len - 5)
                    run_val = grid[r][c]
                    run_len = 1
            if run_len >= 5:
                score += 3 + (run_len - 5)
        # Kural 2: 2x2 aynı bloklar
        for r in range(size - 1):
            for c in range(size - 1):
                v = grid[r][c]
                if v == grid[r][c + 1] == grid[r + 1][c] == grid[r + 1][c + 1]:
                    score += 3
        # Kural 3: 1011101 desenleri
        p1 = [1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0]
        p2 = [0, 0, 0, 0, 1, 0, 1, 1, 1, 0, 1]
        for r in range(size):
            row = grid[r]
            for c in range(size - 10):
                sl = row[c:c + 11]
                if sl == p1 or sl == p2:
                    score += 40
        for c in range(size):
            for r in range(size - 10):
                sl = [grid[r + k][c] for k in range(11)]
                if sl == p1 or sl == p2:
                    score += 40
        # Kural 4: siyah oran dengesi
        dark = sum(sum(r) for r in grid)
        pct = (dark * 100) / (size * size)
        prev5 = abs(int(pct // 5) * 5 - 50) // 5
        next5 = abs(int(pct // 5) * 5 + 5 - 50) // 5
        score += min(prev5, next5) * 10
        return score

    best_grid = None
    best_score = 10**9
    for m in range(8):
        g = [row[:] for row in mat]
        for r in range(size):
            for c in range(size):
                if not reserved[r][c] and mask_cond(m, r, c):
                    g[r][c] ^= 1
        apply_format(g, m)
        sc = penalty(g)
        if sc < best_score:
            best_score = sc
            best_grid = g

    assert best_grid is not None
    return best_grid


def generate_qr_matrix(text: str, ecc: str = "M") -> List[List[int]]:
    """Verilen metin için 0/1 modül matrisi döndürür."""
    ecc = ecc.upper()
    if ecc not in ("L", "M", "Q", "H"):
        ecc = "M"
    payload = text.encode("utf-8")
    if not payload:
        raise ValueError("QR kod verisi boş olamaz.")
    version = _qr_choose_version(len(payload), ecc)
    return _qr_build_matrix(version, ecc, payload)


def generate_qr_svg(text: str, ecc: str = "M", quiet_zone: int = 2, fg: str = "#000000", bg: str = "#ffffff") -> str:
    """Saf vektör SVG QR kod metni üretir."""
    grid = generate_qr_matrix(text, ecc=ecc)
    n = len(grid)
    total = n + 2 * quiet_zone
    paths: List[str] = []
    for r in range(n):
        c = 0
        while c < n:
            if grid[r][c]:
                start = c
                while c < n and grid[r][c]:
                    c += 1
                run = c - start
                paths.append(f"M{start + quiet_zone},{r + quiet_zone}h{run}v1h-{run}z")
            else:
                c += 1
    path_d = "".join(paths)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total} {total}" '
        f'width="{total}mm" height="{total}mm" shape-rendering="crispEdges">'
        f'<rect width="{total}" height="{total}" fill="{bg}"/>'
        f'<path d="{path_d}" fill="{fg}"/>'
        f"</svg>"
    )


# ============================================================================
# CODE 128 BARKOD ÜRETİCİ (Set B / Set C Otomatik Optimizasyon)
# ============================================================================

_CODE128_PATTERNS: List[str] = [
    "212222", "222122", "222221", "121223", "121322", "131222", "122213", "122312", "132212", "221213",
    "221312", "231212", "112232", "122132", "122231", "113222", "123122", "123221", "223211", "221132",
    "221231", "213212", "223112", "312131", "311222", "321122", "321221", "312212", "322112", "322211",
    "212123", "212321", "232121", "111323", "131123", "131321", "112313", "132113", "132311", "211313",
    "231113", "231311", "112133", "112331", "132131", "113123", "113321", "133121", "313121", "211331",
    "231131", "213113", "213311", "213131", "311123", "311321", "331121", "312113", "312311", "332111",
    "314111", "221411", "431111", "111224", "111422", "121124", "121421", "141122", "141221", "112214",
    "112412", "122114", "122411", "142112", "142211", "241211", "221114", "413111", "241112", "134111",
    "111242", "121142", "121241", "114212", "124112", "124211", "411212", "421112", "421211", "212141",
    "214121", "412121", "111143", "111341", "131141", "114113", "114311", "411113", "411311", "113141",
    "114131", "311141", "411131", "211412", "211214", "211232", "2331112",
]


def encode_code128_values(text: str) -> List[int]:
    if not text:
        raise ValueError("Barkod metni boş olamaz.")
    for ch in text:
        if not (32 <= ord(ch) <= 126):
            raise ValueError(f"Code 128 yalnızca ASCII karakterleri destekler: {ch!r}")

    codes: List[int] = []
    i = 0
    n = len(text)
    # Başlangıçta 4+ ardışık rakam varsa Set C kullan
    if n >= 4 and text[:4].isdigit():
        mode = "C"
        codes.append(105)  # Start C
    elif n == 2 and text.isdigit():
        mode = "C"
        codes.append(105)
    else:
        mode = "B"
        codes.append(104)  # Start B

    while i < n:
        if mode == "C":
            if i + 1 < n and text[i:i + 2].isdigit():
                codes.append(int(text[i:i + 2]))
                i += 2
            else:
                mode = "B"
                codes.append(100)  # Code B
        else:
            # İleride 4+ rakam varsa Set C'ye geç
            digits = 0
            while i + digits < n and text[i + digits].isdigit():
                digits += 1
            if digits >= 4 and (digits % 2 == 0 or i + digits < n):
                if digits % 2 == 1:
                    codes.append(ord(text[i]) - 32)
                    i += 1
                mode = "C"
                codes.append(99)  # Code C
            else:
                codes.append(ord(text[i]) - 32)
                i += 1

    checksum = codes[0]
    for pos, val in enumerate(codes[1:], start=1):
        checksum += pos * val
    codes.append(checksum % 103)
    codes.append(106)  # Stop
    return codes


def generate_code128_svg(text: str, show_text: bool = True, bar_height: int = 44) -> str:
    codes = encode_code128_values(text)
    widths = [_CODE128_PATTERNS[c] for c in codes]
    quiet = 10
    total_modules = quiet * 2 + sum(int(d) for p in widths for d in p)
    text_h = 13 if show_text else 0
    total_h = bar_height + text_h + 4

    bars: List[str] = []
    x = quiet
    for pattern in widths:
        is_bar = True
        for ch in pattern:
            w = int(ch)
            if is_bar:
                bars.append(f"M{x},2h{w}v{bar_height}h-{w}z")
            x += w
            is_bar = not is_bar

    label_xml = ""
    if show_text:
        esc = saxutils.escape(text)
        label_xml = (
            f'<text x="{total_modules / 2:.1f}" y="{bar_height + 13}" '
            f'text-anchor="middle" font-family="DejaVu Sans Mono, monospace" '
            f'font-size="10" fill="#000000">{esc}</text>'
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_modules} {total_h}" '
        f'width="{total_modules}px" height="{total_h}px" shape-rendering="crispEdges">'
        f'<rect width="{total_modules}" height="{total_h}" fill="#ffffff"/>'
        f'<path d="{"".join(bars)}" fill="#000000"/>'
        f'{label_xml}</svg>'
    )


# ============================================================================
# EAN-13 BARKOD ÜRETİCİ (12 veya 13 Hane)
# ============================================================================

_EAN_L = ["0001101", "0011001", "0010011", "0111101", "0100011", "0110001", "0101111", "0111011", "0110111", "0001011"]
_EAN_G = ["0100111", "0110011", "0011011", "0100001", "0011101", "0111001", "0000101", "0010001", "0001001", "0010111"]
_EAN_R = ["1110010", "1100110", "1101100", "1000010", "1011100", "1001110", "1010000", "1000100", "1001000", "1110100"]
_EAN_PARITY = ["LLLLLL", "LLGLGG", "LLGGLG", "LLGGGL", "LGLLGG", "LGGLLG", "LGGGLL", "LGLGLG", "LGLGGL", "LGGLGL"]


def compute_ean13_check_digit(digits12: str) -> str:
    if len(digits12) != 12 or not digits12.isdigit():
        raise ValueError("EAN-13 kontrol hanesi için 12 rakam gerekir.")
    s = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(digits12))
    return str((10 - (s % 10)) % 10)


def generate_ean13_svg(code: str, show_text: bool = True, bar_height: int = 44) -> str:
    clean = code.strip()
    if not clean.isdigit() or len(clean) not in (12, 13):
        raise ValueError("EAN-13 kodu 12 veya 13 rakam olmalıdır.")
    if len(clean) == 12:
        clean = clean + compute_ean13_check_digit(clean)
    else:
        expected = compute_ean13_check_digit(clean[:12])
        if clean[12] != expected:
            raise ValueError(f"EAN-13 kontrol hanesi hatalı (beklenen son hane: {expected}).")

    first = int(clean[0])
    left_digits = clean[1:7]
    right_digits = clean[7:13]
    parity = _EAN_PARITY[first]

    bits = ["101"]  # Start guard
    for d_ch, p in zip(left_digits, parity):
        d = int(d_ch)
        bits.append(_EAN_L[d] if p == "L" else _EAN_G[d])
    bits.append("01010")  # Center guard
    for d_ch in right_digits:
        bits.append(_EAN_R[int(d_ch)])
    bits.append("101")  # End guard

    full_bits = "".join(bits)
    quiet_l = 11
    quiet_r = 7
    total_w = quiet_l + len(full_bits) + quiet_r
    guard_extra = 5 if show_text else 0
    text_h = 13 if show_text else 0
    total_h = bar_height + text_h + 4

    bars: List[str] = []
    for idx, b in enumerate(full_bits):
        if b == "1":
            is_guard = idx < 3 or (45 <= idx < 50) or idx >= 92
            h = bar_height + (guard_extra if is_guard else 0)
            bars.append(f"M{quiet_l + idx},2h1v{h}h-1z")

    label_xml = ""
    if show_text:
        y_txt = bar_height + 13
        label_xml = (
            f'<text x="5" y="{y_txt}" text-anchor="middle" font-family="DejaVu Sans Mono, monospace" font-size="10">{clean[0]}</text>'
            f'<text x="{quiet_l + 24}" y="{y_txt}" text-anchor="middle" font-family="DejaVu Sans Mono, monospace" font-size="10">{left_digits}</text>'
            f'<text x="{quiet_l + 71}" y="{y_txt}" text-anchor="middle" font-family="DejaVu Sans Mono, monospace" font-size="10">{right_digits}</text>'
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} {total_h}" '
        f'width="{total_w}px" height="{total_h}px" shape-rendering="crispEdges">'
        f'<rect width="{total_w}" height="{total_h}" fill="#ffffff"/>'
        f'<path d="{"".join(bars)}" fill="#000000"/>'
        f'{label_xml}</svg>'
    )


# ============================================================================
# CODE 39 BARKOD ÜRETİCİ
# ============================================================================

_CODE39_MAP: Dict[str, str] = {
    "0": "nnnwwnwnn", "1": "wnnwnnnnw", "2": "nnwwnnnnw", "3": "wnwwnnnnn",
    "4": "nnnwwnnnw", "5": "wnnwwnnnn", "6": "nnwwwnnnn", "7": "nnnwnnwnw",
    "8": "wnnwnnwnn", "9": "nnwwnnwnn", "A": "wnnnnwnnw", "B": "nnwnnwnnw",
    "C": "wnwnnwnnn", "D": "nnnnwwnnw", "E": "wnnnwwnnn", "F": "nnwnwwnnn",
    "G": "nnnnnwwnw", "H": "wnnnnwwnn", "I": "nnwnnwwnn", "J": "nnnnwwwnn",
    "K": "wnnnnnnww", "L": "nnwnnnnww", "M": "wnwnnnnwn", "N": "nnnnwnnww",
    "O": "wnnnwnnwn", "P": "nnwnwnnwn", "Q": "nnnnnnwww", "R": "wnnnnnwwn",
    "S": "nnwnnnwwn", "T": "nnnnwnwwn", "U": "wwnnnnnnw", "V": "nwwnnnnnw",
    "W": "wwwnnnnnn", "X": "nwnnwnnnw", "Y": "wwnnwnnnn", "Z": "nwwnwnnnn",
    "-": "nwnnnnwnw", ".": "wwnnnnwnn", " ": "nwwnnnwnn", "$": "nwnwnwnnn",
    "/": "nwnwnnnwn", "+": "nwnnnwnwn", "%": "nnnwnwnwn", "*": "nwnnwnwnn",
}


def generate_code39_svg(text: str, show_text: bool = True, bar_height: int = 44) -> str:
    clean = text.strip().upper()
    if not clean:
        raise ValueError("Code 39 metni boş olamaz.")
    for ch in clean:
        if ch not in _CODE39_MAP or ch == "*":
            raise ValueError(f"Code 39 geçersiz karakter: {ch!r}")
    full = f"*{clean}*"
    narrow, wide = 1, 3
    quiet = 10
    bars: List[str] = []
    x = quiet
    for idx, ch in enumerate(full):
        pat = _CODE39_MAP[ch]
        for j, sym in enumerate(pat):
            w = wide if sym == "w" else narrow
            if j % 2 == 0:
                bars.append(f"M{x},2h{w}v{bar_height}h-{w}z")
            x += w
        if idx < len(full) - 1:
            x += narrow  # inter-character gap

    total_w = x + quiet
    text_h = 13 if show_text else 0
    total_h = bar_height + text_h + 4
    label_xml = ""
    if show_text:
        esc = saxutils.escape(clean)
        label_xml = (
            f'<text x="{total_w / 2:.1f}" y="{bar_height + 13}" '
            f'text-anchor="middle" font-family="DejaVu Sans Mono, monospace" '
            f'font-size="10" fill="#000000">{esc}</text>'
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} {total_h}" '
        f'width="{total_w}px" height="{total_h}px" shape-rendering="crispEdges">'
        f'<rect width="{total_w}" height="{total_h}" fill="#ffffff"/>'
        f'<path d="{"".join(bars)}" fill="#000000"/>'
        f'{label_xml}</svg>'
    )


def generate_code_svg(kind: str, data: str, ecc: str = "M", show_text: bool = True) -> str:
    """Birleşik arayüz: 'QR', 'CODE128', 'EAN13', 'CODE39' için SVG döndürür."""
    k = kind.strip().upper()
    if k in ("QR", "QRCODE", "QR KOD"):
        return generate_qr_svg(data, ecc=ecc)
    if k in ("CODE128", "CODE 128", "C128"):
        return generate_code128_svg(data, show_text=show_text)
    if k in ("EAN13", "EAN-13"):
        return generate_ean13_svg(data, show_text=show_text)
    if k in ("CODE39", "CODE 39", "C39"):
        return generate_code39_svg(data, show_text=show_text)
    raise ValueError(f"Desteklenmeyen barkod/QR türü: {kind}")

# ==========================================================================
# MODULE: writer_engine.py
# ==========================================================================
"""LibreOffice Writer için Tanex etiket şablonu, tolerans kalibrasyonu, klonlama ve QR/barkod motoru."""

import json
import re
from typing import Dict, List, Optional, Tuple

import uno



CONFIG_PROP_NAME = "TanexEtiketConfig"
FRAME_PREFIX = "TanexLabel_"


def _pv(name: str, value):
    pv = uno.createUnoStruct("com.sun.star.beans.PropertyValue")
    pv.Name = name
    pv.Value = value
    return pv


def mm_to_100mm(val_mm: float) -> int:
    return int(round(val_mm * 100.0))


def _make_border_line(visible: bool, color: int = 0xB8B8B8, width_100mm: int = 15, style: int = 1):
    bl = uno.createUnoStruct("com.sun.star.table.BorderLine2")
    bl.Color = color
    bl.LineStyle = style if visible else 0  # 0=NONE, 1=DASHED/DOTTED/SOLID depending on LO; 2=DASHED, 0=SOLID?
    if visible:
        # BorderLineStyle: 0=SOLID, 1=DOTTED, 2=DASHED
        bl.LineStyle = 2
        bl.LineWidth = width_100mm
        bl.OuterLineWidth = width_100mm
    else:
        bl.LineStyle = 0
        bl.LineWidth = 0
        bl.OuterLineWidth = 0
    return bl


def _set_frame_style(
    frame,
    pad_left_mm: float,
    pad_right_mm: float,
    pad_top_mm: float,
    pad_bottom_mm: float,
    show_borders: bool,
) -> None:
    frame.LeftBorderDistance = mm_to_100mm(max(0.0, pad_left_mm))
    frame.RightBorderDistance = mm_to_100mm(max(0.0, pad_right_mm))
    frame.TopBorderDistance = mm_to_100mm(max(0.0, pad_top_mm))
    frame.BottomBorderDistance = mm_to_100mm(max(0.0, pad_bottom_mm))

    bl = _make_border_line(show_borders)
    frame.LeftBorder = bl
    frame.RightBorder = bl
    frame.TopBorder = bl
    frame.BottomBorder = bl


def save_doc_config(doc, cfg: Dict) -> None:
    """Etiket geometrisi ve tolerans ayarlarını belge özelliklerine kaydeder."""
    udp = doc.DocumentProperties.UserDefinedProperties
    raw = json.dumps(cfg, ensure_ascii=False)
    if udp.getPropertySetInfo().hasPropertyByName(CONFIG_PROP_NAME):
        udp.setPropertyValue(CONFIG_PROP_NAME, raw)
    else:
        # PropertyAttribute.MAYBEVOID | REMOVABLE (16 + 128 = 144)
        udp.addProperty(CONFIG_PROP_NAME, 128, raw)


def load_doc_config(doc) -> Optional[Dict]:
    """Belgeye kayıtlı Tanex etiket yapılandırmasını okur."""
    try:
        udp = doc.DocumentProperties.UserDefinedProperties
        if udp.getPropertySetInfo().hasPropertyByName(CONFIG_PROP_NAME):
            raw = udp.getPropertyValue(CONFIG_PROP_NAME)
            if raw:
                return json.loads(raw)
    except Exception:
        pass
    return None


def apply_printer_orientation_and_size(doc, page_w_mm: float, page_h_mm: float) -> None:
    """Yazıcı sürücüsünün kağıdı 90 derece döndürmesini önlemek için yön ve kağıt boyutunu açıkça ayarlar."""
    try:
        is_land = page_w_mm > page_h_mm
        orient = uno.Enum(
            "com.sun.star.view.PaperOrientation",
            "LANDSCAPE" if is_land else "PORTRAIT",
        )
        sz = uno.createUnoStruct("com.sun.star.awt.Size")
        sz.Width = mm_to_100mm(page_w_mm)
        sz.Height = mm_to_100mm(page_h_mm)
        doc.setPrinter((_pv("PaperOrientation", orient), _pv("PaperSize", sz)))
    except Exception:
        pass


def _configure_page_style(doc, page_w_mm: float, page_h_mm: float) -> None:
    pstyle = doc.StyleFamilies.getByName("PageStyles").getByName("Standard")
    # IsLandscape önce ayarlanmalı ki LibreOffice Width/Height değerlerini sonradan takas etmesin
    pstyle.IsLandscape = page_w_mm > page_h_mm
    pstyle.Width = mm_to_100mm(page_w_mm)
    pstyle.Height = mm_to_100mm(page_h_mm)
    pstyle.LeftMargin = 0
    pstyle.RightMargin = 0
    pstyle.TopMargin = 0
    pstyle.BottomMargin = 0
    pstyle.HeaderIsOn = False
    pstyle.FooterIsOn = False
    apply_printer_orientation_and_size(doc, page_w_mm, page_h_mm)


def _ensure_page_count(doc, target_pages: int) -> None:
    """Writer belgesinde en az target_pages kadar sayfa olmasını sağlar."""
    page_before = uno.Enum("com.sun.star.style.BreakType", "PAGE_BEFORE")
    text = doc.Text
    # Mevcut sayfa sonu paragraflarını say
    cur_pages = 1
    enum = text.createEnumeration()
    while enum.hasMoreElements():
        el = enum.nextElement()
        if el.supportsService("com.sun.star.text.Paragraph"):
            if el.BreakType == page_before:
                cur_pages += 1

    while cur_pages < target_pages:
        cursor = text.createTextCursor()
        cursor.gotoEnd(False)
        text.insertControlCharacter(cursor, 0, False)  # PARAGRAPH_BREAK
        cursor.BreakType = page_before
        cur_pages += 1


def _create_label_frame(
    doc,
    index_1: int,
    page_no: int,
    x_mm: float,
    y_mm: float,
    w_mm: float,
    h_mm: float,
    pad_l: float,
    pad_r: float,
    pad_t: float,
    pad_b: float,
    show_borders: bool,
):
    frame = doc.createInstance("com.sun.star.text.TextFrame")
    frame.Name = f"{FRAME_PREFIX}{index_1}"
    frame.Width = mm_to_100mm(w_mm)
    frame.Height = mm_to_100mm(h_mm)
    frame.SizeType = 1  # FIX (1=FIX, 2=MIN, 0=VAR) - sabit etiket yüksekliği
    frame.AnchorType = uno.Enum("com.sun.star.text.TextContentAnchorType", "AT_PAGE")
    frame.AnchorPageNo = page_no
    frame.HoriOrient = 0  # NONE
    frame.VertOrient = 0  # NONE
    frame.HoriOrientRelation = 7  # PAGE_FRAME
    frame.VertOrientRelation = 7  # PAGE_FRAME
    frame.HoriOrientPosition = mm_to_100mm(x_mm)
    frame.VertOrientPosition = mm_to_100mm(y_mm)
    frame.TextWrap = uno.Enum("com.sun.star.text.WrapTextMode", "THROUGH")
    frame.Opaque = False

    _set_frame_style(frame, pad_l, pad_r, pad_t, pad_b, show_borders)

    text = doc.Text
    text.insertTextContent(text.getEnd(), frame, False)
    return frame


def get_sorted_label_frames(doc) -> List:
    """Belgedeki tüm TanexLabel_* çerçevelerini sıra numarasına göre döndürür."""
    frames = []
    tf_col = doc.getTextFrames()
    for name in tf_col.getElementNames():
        if name.startswith(FRAME_PREFIX):
            try:
                num = int(name[len(FRAME_PREFIX):])
            except ValueError:
                continue
            frames.append((num, tf_col.getByName(name)))
    frames.sort(key=lambda item: item[0])
    return [f for _, f in frames]


def create_label_document(
    ctx,
    model: LabelModel,
    offset_x: float = 0.0,
    offset_y: float = 0.0,
    pad_l: Optional[float] = None,
    pad_r: Optional[float] = None,
    pad_t: Optional[float] = None,
    pad_b: Optional[float] = None,
    show_borders: bool = False,
    pages: int = 1,
    calibration_test: bool = False,
    existing_doc=None,
):
    """Yeni bir Writer belgesinde (veya mevcut boş belgede) Tanex etiket şablonunu kurar."""
    smgr = ctx.ServiceManager
    desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    doc = existing_doc if existing_doc is not None else desktop.loadComponentFromURL("private:factory/swriter", "_blank", 0, ())

    if pad_l is None:
        pad_l = model.default_padding
    if pad_r is None:
        pad_r = model.default_padding
    if pad_t is None:
        pad_t = model.default_padding
    if pad_b is None:
        pad_b = model.default_padding

    doc.lockControllers()
    try:
        # Önce varsa eski Tanex çerçevelerini temizle
        for old in get_sorted_label_frames(doc):
            old.dispose()

        _configure_page_style(doc, model.page_w, model.page_h)
        _ensure_page_count(doc, max(1, pages))

        per_page = model.per_page
        for p in range(max(1, pages)):
            for i in range(per_page):
                global_idx = p * per_page + i + 1
                x_mm, y_mm, w_mm, h_mm = model.label_rect(i, offset_x=offset_x, offset_y=offset_y)
                frame = _create_label_frame(
                    doc,
                    index_1=global_idx,
                    page_no=p + 1,
                    x_mm=x_mm,
                    y_mm=y_mm,
                    w_mm=w_mm,
                    h_mm=h_mm,
                    pad_l=pad_l,
                    pad_r=pad_r,
                    pad_t=pad_t,
                    pad_b=pad_b,
                    show_borders=show_borders or calibration_test,
                )
                if calibration_test:
                    frame.TextVerticalAdjust = uno.Enum("com.sun.star.drawing.TextVerticalAdjust", "CENTER")
                    ft = frame.getText()
                    cur = ft.createTextCursor()
                    cur.ParaAdjust = 3  # CENTER
                    cur.CharHeight = 6.5 if model.label_h < 20 else 8.0
                    ft.insertString(cur, f"+ #{global_idx} +\n({x_mm:.1f}, {y_mm:.1f})", False)

        cfg = {
            "model": model.to_dict(),
            "offset_x": float(offset_x),
            "offset_y": float(offset_y),
            "pad_l": float(pad_l),
            "pad_r": float(pad_r),
            "pad_t": float(pad_t),
            "pad_b": float(pad_b),
            "show_borders": bool(show_borders or calibration_test),
        }
        save_doc_config(doc, cfg)
    finally:
        doc.unlockControllers()

    return doc


def update_writer_tolerance(
    doc,
    offset_x: float,
    offset_y: float,
    pad_l: float,
    pad_r: float,
    pad_t: float,
    pad_b: float,
    show_borders: bool,
    left_margin: Optional[float] = None,
    top_margin: Optional[float] = None,
    h_gap: Optional[float] = None,
    v_gap: Optional[float] = None,
) -> int:
    """Mevcut Writer etiket belgesindeki tüm etiketlerin ofset, dış boşluk, satır/sütun aralığı ve iç kenarlıklarını canlı günceller."""
    cfg = load_doc_config(doc)
    if not cfg or "model" not in cfg:
        raise ValueError("Bu belge Tanex Etiket şablonu meta verisi içermiyor.")

    model = LabelModel.from_dict(cfg["model"])
    if left_margin is not None:
        model.left_margin = float(left_margin)
    if top_margin is not None:
        model.top_margin = float(top_margin)
    if h_gap is not None:
        model.h_gap = max(0.0, float(h_gap))
    if v_gap is not None:
        model.v_gap = max(0.0, float(v_gap))

    frames = get_sorted_label_frames(doc)
    per_page = model.per_page

    doc.lockControllers()
    try:
        for frame in frames:
            idx_1 = int(frame.Name[len(FRAME_PREFIX):])
            slot_in_page = (idx_1 - 1) % per_page
            x_mm, y_mm, w_mm, h_mm = model.label_rect(slot_in_page, offset_x=offset_x, offset_y=offset_y)
            frame.HoriOrientPosition = mm_to_100mm(x_mm)
            frame.VertOrientPosition = mm_to_100mm(y_mm)
            frame.Width = mm_to_100mm(w_mm)
            frame.Height = mm_to_100mm(h_mm)
            _set_frame_style(frame, pad_l, pad_r, pad_t, pad_b, show_borders)

        cfg["model"] = model.to_dict()
        cfg["offset_x"] = float(offset_x)
        cfg["offset_y"] = float(offset_y)
        cfg["pad_l"] = float(pad_l)
        cfg["pad_r"] = float(pad_r)
        cfg["pad_t"] = float(pad_t)
        cfg["pad_b"] = float(pad_b)
        cfg["show_borders"] = bool(show_borders)
        save_doc_config(doc, cfg)
    finally:
        doc.unlockControllers()

    return len(frames)


def apply_writer_safe_laser_margins(doc, min_edge_mm: float = 4.5, base_pad_mm: float = 1.5) -> int:
    """Kağıt kenarına 4.5 mm'den yakın olan kenar etiketlerin iç boşluğunu otomatik artırır."""
    cfg = load_doc_config(doc)
    if not cfg or "model" not in cfg:
        raise ValueError("Bu belge Tanex Etiket şablonu meta verisi içermiyor.")

    model = LabelModel.from_dict(cfg["model"])
    ox = float(cfg.get("offset_x", 0.0))
    oy = float(cfg.get("offset_y", 0.0))
    show_borders = bool(cfg.get("show_borders", False))
    frames = get_sorted_label_frames(doc)
    per_page = model.per_page

    doc.lockControllers()
    try:
        for frame in frames:
            idx_1 = int(frame.Name[len(FRAME_PREFIX):])
            slot = (idx_1 - 1) % per_page
            x_mm, y_mm, w_mm, h_mm = model.label_rect(slot, offset_x=ox, offset_y=oy)
            right_gap = model.page_w - (x_mm + w_mm)
            bottom_gap = model.page_h - (y_mm + h_mm)

            pl = max(base_pad_mm, min_edge_mm - x_mm) if x_mm < min_edge_mm else base_pad_mm
            pr = max(base_pad_mm, min_edge_mm - right_gap) if right_gap < min_edge_mm else base_pad_mm
            pt = max(base_pad_mm, min_edge_mm - y_mm) if y_mm < min_edge_mm else base_pad_mm
            pb = max(base_pad_mm, min_edge_mm - bottom_gap) if bottom_gap < min_edge_mm else base_pad_mm

            # İçerik alanının tamamen kapanmasını önle
            pl = min(pl, w_mm * 0.35)
            pr = min(pr, w_mm * 0.35)
            pt = min(pt, h_mm * 0.35)
            pb = min(pb, h_mm * 0.35)
            _set_frame_style(frame, pl, pr, pt, pb, show_borders)

        cfg["pad_l"] = base_pad_mm
        cfg["pad_r"] = base_pad_mm
        cfg["pad_t"] = base_pad_mm
        cfg["pad_b"] = base_pad_mm
        save_doc_config(doc, cfg)
    finally:
        doc.unlockControllers()

    return len(frames)


def set_writer_label_alignment(doc, vert_align: Optional[str] = None, horiz_align: Optional[str] = None) -> int:
    """Writer etiket çerçevelerinin dikey (TOP/CENTER/BOTTOM) ve yatay (LEFT/CENTER/RIGHT) hizalamasını ayarlar."""
    frames = get_sorted_label_frames(doc)
    v_map = {"TOP": "TOP", "CENTER": "CENTER", "BOTTOM": "BOTTOM"}
    # ParagraphAdjust: 0=LEFT, 1=RIGHT, 3=CENTER
    h_map = {"LEFT": 0, "RIGHT": 1, "CENTER": 3}

    doc.lockControllers()
    try:
        for frame in frames:
            if vert_align and vert_align.upper() in v_map:
                frame.TextVerticalAdjust = uno.Enum("com.sun.star.drawing.TextVerticalAdjust", v_map[vert_align.upper()])
            if horiz_align and horiz_align.upper() in h_map:
                cur = frame.getText().createTextCursor()
                cur.gotoStart(False)
                cur.gotoEnd(True)
                cur.ParaAdjust = h_map[horiz_align.upper()]
    finally:
        doc.unlockControllers()
    return len(frames)


def clear_writer_labels(doc, target_indices: Optional[List[int]] = None) -> int:
    """Belirtilen (veya tüm) etiket çerçevelerinin metin ve grafik içeriğini temizler."""
    frames = get_sorted_label_frames(doc)
    wanted = set(target_indices) if target_indices else None
    cleared = 0
    doc.lockControllers()
    try:
        for frame in frames:
            idx_1 = int(frame.Name[len(FRAME_PREFIX):])
            if wanted is not None and idx_1 not in wanted:
                continue
            cur = frame.getText().createTextCursor()
            cur.gotoStart(False)
            cur.gotoEnd(True)
            cur.setString("")
            cleared += 1
    finally:
        doc.unlockControllers()
    return cleared


def ensure_total_writer_labels(doc, needed_count: int) -> List:
    """Gerekirse yeni sayfalar ve TanexLabel_* çerçeveleri ekleyerek toplam etiket sayısını needed_count'a çıkarır."""
    frames = get_sorted_label_frames(doc)
    if len(frames) >= needed_count:
        return frames

    cfg = load_doc_config(doc)
    if not cfg or "model" not in cfg:
        raise ValueError("Yeni sayfa eklemek için belgede Tanex şablon bilgisi bulunamadı.")

    model = LabelModel.from_dict(cfg["model"])
    per_page = model.per_page
    needed_pages = (needed_count + per_page - 1) // per_page

    doc.lockControllers()
    try:
        _ensure_page_count(doc, needed_pages)
        existing_count = len(frames)
        for idx_1 in range(existing_count + 1, needed_pages * per_page + 1):
            page_no = (idx_1 - 1) // per_page + 1
            slot_in_page = (idx_1 - 1) % per_page
            x_mm, y_mm, w_mm, h_mm = model.label_rect(
                slot_in_page,
                offset_x=cfg.get("offset_x", 0.0),
                offset_y=cfg.get("offset_y", 0.0),
            )
            frame = _create_label_frame(
                doc,
                index_1=idx_1,
                page_no=page_no,
                x_mm=x_mm,
                y_mm=y_mm,
                w_mm=w_mm,
                h_mm=h_mm,
                pad_l=cfg.get("pad_l", model.default_padding),
                pad_r=cfg.get("pad_r", model.default_padding),
                pad_t=cfg.get("pad_t", model.default_padding),
                pad_b=cfg.get("pad_b", model.default_padding),
                show_borders=cfg.get("show_borders", False),
            )
            frames.append(frame)
    finally:
        doc.unlockControllers()

    return get_sorted_label_frames(doc)


def detect_active_label_index(doc) -> int:
    """İmlecin bulunduğu etiketin 1-tabanlı numarasını döndürür (bulunamazsa 1)."""
    try:
        ctrl = doc.getCurrentController()
        sel = ctrl.getSelection()
        if sel is not None:
            # TextRanges veya TextFrame seçili olabilir
            if hasattr(sel, "supportsService") and sel.supportsService("com.sun.star.text.TextFrame"):
                if sel.Name.startswith(FRAME_PREFIX):
                    return int(sel.Name[len(FRAME_PREFIX):])
            if hasattr(sel, "getCount") and sel.getCount() > 0:
                rng = sel.getByIndex(0)
                tf = getattr(rng, "TextFrame", None)
                if tf is not None and tf.Name.startswith(FRAME_PREFIX):
                    return int(tf.Name[len(FRAME_PREFIX):])
    except Exception:
        pass
    return 1


def parse_index_spec(spec: str, max_idx: int) -> List[int]:
    """'1,3,5-8' gibi ifadeyi sıralı 1-tabanlı indeks listesine dönüştürür."""
    result: List[int] = []
    seen = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a_s, b_s = part.split("-", 1)
            a, b = int(a_s.strip()), int(b_s.strip())
            if a > b:
                a, b = b, a
            for v in range(a, b + 1):
                if 1 <= v <= max_idx and v not in seen:
                    seen.add(v)
                    result.append(v)
        else:
            v = int(part)
            if 1 <= v <= max_idx and v not in seen:
                seen.add(v)
                result.append(v)
    return result


def _replace_seq_placeholder(frame, seq_num: int) -> None:
    """Etiket metnindeki {NO}, {NO:000} veya {NO:001} şablonunu sıra numarasıyla değiştirir."""
    text = frame.getText()
    raw = text.getString()
    if "{NO" not in raw:
        return
    pattern = re.compile(r"\{NO(?::(\d+))?\}")
    for m in reversed(list(pattern.finditer(raw))):
        spec = m.group(1)
        if spec:
            width = int(spec) if (len(spec) <= 2 and not spec.startswith("0")) else len(spec)
            rep = f"{seq_num:0{width}d}"
        else:
            rep = str(seq_num)
        c = text.createTextCursor()
        c.gotoStart(False)
        c.goRight(m.start(), False)
        c.goRight(m.end() - m.start(), True)
        c.setString(rep)


def clone_writer_label(
    doc,
    source_index: int,
    target_indices: List[int],
    sequential_start: int = 1,
) -> int:
    """Kaynak etiketin metin, biçim ve QR/barkod içeriğini hedef etiketlere klonlar."""
    if not target_indices:
        return 0

    max_needed = max([source_index] + target_indices)
    frames = ensure_total_writer_labels(doc, max_needed)
    frame_map = {int(f.Name[len(FRAME_PREFIX):]): f for f in frames}

    if source_index not in frame_map:
        raise ValueError(f"Kaynak etiket #{source_index} bulunamadı.")

    src_frame = frame_map[source_index]
    ctrl = doc.getCurrentController()

    # Kaynak içeriği al
    c_src = src_frame.getText().createTextCursor()
    c_src.gotoStart(False)
    c_src.gotoEnd(True)
    ctrl.select(c_src)
    transferable = ctrl.getTransferable()

    cloned = 0
    seq = sequential_start
    doc.lockControllers()
    try:
        for tidx in target_indices:
            if tidx == source_index:
                if "{NO" in src_frame.getText().getString():
                    _replace_seq_placeholder(src_frame, seq)
                seq += 1
                continue
            tgt_frame = frame_map.get(tidx)
            if tgt_frame is None:
                continue
            c_tgt = tgt_frame.getText().createTextCursor()
            c_tgt.gotoStart(False)
            c_tgt.gotoEnd(True)
            ctrl.select(c_tgt)
            ctrl.insertTransferable(transferable)
            _replace_seq_placeholder(tgt_frame, seq)
            cloned += 1
            seq += 1
        # Seçimi kaynak etikete döndür
        c_back = src_frame.getText().createTextCursor()
        c_back.gotoEnd(False)
        ctrl.select(c_back)
    finally:
        doc.unlockControllers()

    return cloned


def load_svg_graphic(ctx, svg_xml: str):
    """SVG XML metnini bellek içi akıştan LibreOffice XGraphic nesnesine yükler."""
    smgr = ctx.ServiceManager
    gp = smgr.createInstanceWithContext("com.sun.star.graphic.GraphicProvider", ctx)
    data = svg_xml.encode("utf-8")

    # SequenceInputStream ile geçici dosya açmadan yükle
    stream = smgr.createInstanceWithContext("com.sun.star.io.SequenceInputStream", ctx)
    stream.initialize((uno.ByteSequence(data),))

    pv = _pv("InputStream", stream)
    return gp.queryGraphic((pv,))


def _svg_aspect_ratio(svg_xml: str) -> float:
    m = re.search(r'viewBox="0 0 ([0-9.]+) ([0-9.]+)"', svg_xml)
    if m:
        w = float(m.group(1))
        h = float(m.group(2))
        if h > 0:
            return w / h
    return 1.0


def insert_code_into_writer_label(
    ctx,
    doc,
    kind: str,
    data: str,
    target_indices: List[int],
    width_mm: Optional[float] = None,
    height_mm: Optional[float] = None,
    ecc: str = "M",
    show_text: bool = True,
    append_newline: bool = True,
) -> int:
    """Belirtilen etiketlere vektör SVG QR kod veya barkod ekler."""
    svg_xml = generate_code_svg(kind, data, ecc=ecc, show_text=show_text)
    graphic = load_svg_graphic(ctx, svg_xml)
    ratio = _svg_aspect_ratio(svg_xml)

    cfg = load_doc_config(doc)
    frames = ensure_total_writer_labels(doc, max(target_indices))
    frame_map = {int(f.Name[len(FRAME_PREFIX):]): f for f in frames}

    count = 0
    doc.lockControllers()
    try:
        for idx in target_indices:
            frame = frame_map.get(idx)
            if frame is None:
                continue

            avail_w = (frame.Width - frame.LeftBorderDistance - frame.RightBorderDistance) / 100.0
            avail_h = (frame.Height - frame.TopBorderDistance - frame.BottomBorderDistance) / 100.0
            avail_w = max(4.0, avail_w - 0.5)
            avail_h = max(4.0, avail_h - 0.5)

            if width_mm is None and height_mm is None:
                # Etikete tolerans payına uygun şekilde otomatik sığdır
                if kind.upper().startswith("QR"):
                    side = min(avail_w, avail_h) * 0.78
                    w_use, h_use = side, side
                else:
                    w_use = avail_w * 0.92
                    h_use = min(avail_h * 0.55, w_use / max(ratio, 0.2))
                    w_use = min(avail_w * 0.92, h_use * ratio)
            elif width_mm is not None and height_mm is None:
                w_use = min(width_mm, avail_w)
                h_use = w_use / max(ratio, 0.1)
                if h_use > avail_h:
                    h_use = avail_h
                    w_use = h_use * ratio
            elif width_mm is None and height_mm is not None:
                h_use = min(height_mm, avail_h)
                w_use = h_use * ratio
                if w_use > avail_w:
                    w_use = avail_w
                    h_use = w_use / max(ratio, 0.1)
            else:
                w_use = min(width_mm, avail_w)
                h_use = min(height_mm, avail_h)

            ft = frame.getText()
            cur = ft.createTextCursor()
            cur.gotoEnd(False)
            if append_newline and ft.getString().strip():
                ft.insertControlCharacter(cur, 0, False)

            gobj = doc.createInstance("com.sun.star.text.TextGraphicObject")
            gobj.Graphic = graphic
            gobj.AnchorType = uno.Enum("com.sun.star.text.TextContentAnchorType", "AS_CHARACTER")
            gobj.Width = mm_to_100mm(w_use)
            gobj.Height = mm_to_100mm(h_use)
            ft.insertTextContent(cur, gobj, False)
            count += 1
    finally:
        doc.unlockControllers()

    return count

# ==========================================================================
# MODULE: calc_engine.py
# ==========================================================================
"""LibreOffice Calc için Tanex etiket ızgarası, tolerans ayarı, hücre klonlama, QR/barkod ve toplu Writer aktarımı."""

import json
import re
from typing import Dict, List, Optional, Tuple

import uno



def _point(x: int, y: int):
    p = uno.createUnoStruct("com.sun.star.awt.Point")
    p.X = x
    p.Y = y
    return p


def _size(w: int, h: int):
    s = uno.createUnoStruct("com.sun.star.awt.Size")
    s.Width = w
    s.Height = h
    return s


def _calc_cell_coords(model: LabelModel, slot_1: int) -> Tuple[int, int]:
    """1-tabanlı etiket slotundan Calc (col_idx, row_idx) koordinatlarını hesaplar."""
    col_step = 2 if model.h_gap > 0.05 else 1
    row_step = 2 if model.v_gap > 0.05 else 1
    idx0 = slot_1 - 1
    c = (idx0 % model.cols) * col_step
    r = (idx0 // model.cols) * row_step
    return c, r


def _make_calc_border(visible: bool):
    bl = uno.createUnoStruct("com.sun.star.table.BorderLine2")
    bl.Color = 0xB8B8B8
    if visible:
        bl.LineStyle = 2  # DASHED
        bl.LineWidth = 15
        bl.OuterLineWidth = 15
    else:
        bl.LineStyle = 0
        bl.LineWidth = 0
        bl.OuterLineWidth = 0
    return bl


def create_calc_label_sheet(
    ctx,
    model: LabelModel,
    offset_x: float = 0.0,
    offset_y: float = 0.0,
    pad_l: Optional[float] = None,
    pad_r: Optional[float] = None,
    pad_t: Optional[float] = None,
    pad_b: Optional[float] = None,
    show_borders: bool = False,
    calibration_test: bool = False,
    existing_doc=None,
):
    """Calc sayfasını milimetrik Tanex etiket ızgarasına dönüştürür."""
    smgr = ctx.ServiceManager
    desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    doc = existing_doc if existing_doc is not None else desktop.loadComponentFromURL("private:factory/scalc", "_blank", 0, ())
    sheet = doc.Sheets.getByIndex(0)

    if pad_l is None:
        pad_l = model.default_padding
    if pad_r is None:
        pad_r = model.default_padding
    if pad_t is None:
        pad_t = model.default_padding
    if pad_b is None:
        pad_b = model.default_padding

    doc.lockControllers()
    try:
        pstyle = doc.StyleFamilies.getByName("PageStyles").getByName(sheet.PageStyle)
        pstyle.IsLandscape = model.page_w > model.page_h
        pstyle.Width = mm_to_100mm(model.page_w)
        pstyle.Height = mm_to_100mm(model.page_h)
        pstyle.LeftMargin = max(0, mm_to_100mm(model.left_margin + offset_x))
        pstyle.TopMargin = max(0, mm_to_100mm(model.top_margin + offset_y))
        pstyle.RightMargin = 0
        pstyle.BottomMargin = 0
        pstyle.HeaderIsOn = False
        pstyle.FooterIsOn = False
        pstyle.PageScale = 100
        apply_printer_orientation_and_size(doc, model.page_w, model.page_h)

        col_step = 2 if model.h_gap > 0.05 else 1
        row_step = 2 if model.v_gap > 0.05 else 1

        for c_idx in range(model.cols):
            col_pos = c_idx * col_step
            sheet.Columns.getByIndex(col_pos).Width = mm_to_100mm(model.label_w)
            if col_step == 2 and c_idx < model.cols - 1:
                sheet.Columns.getByIndex(col_pos + 1).Width = mm_to_100mm(model.h_gap)

        for r_idx in range(model.rows):
            row_pos = r_idx * row_step
            sheet.Rows.getByIndex(row_pos).Height = mm_to_100mm(model.label_h)
            if row_step == 2 and r_idx < model.rows - 1:
                sheet.Rows.getByIndex(row_pos + 1).Height = mm_to_100mm(model.v_gap)

        bl = _make_calc_border(show_borders or calibration_test)
        for slot in range(1, model.per_page + 1):
            c, r = _calc_cell_coords(model, slot)
            cell = sheet.getCellByPosition(c, r)
            cell.ParaLeftMargin = mm_to_100mm(max(0.0, pad_l))
            cell.ParaRightMargin = mm_to_100mm(max(0.0, pad_r))
            cell.ParaTopMargin = mm_to_100mm(max(0.0, pad_t))
            cell.ParaBottomMargin = mm_to_100mm(max(0.0, pad_b))
            cell.IsTextWrapped = True
            cell.LeftBorder = bl
            cell.RightBorder = bl
            cell.TopBorder = bl
            cell.BottomBorder = bl
            if calibration_test:
                x_mm, y_mm, _, _ = model.label_rect(slot - 1, offset_x=offset_x, offset_y=offset_y)
                cell.String = f"#{slot} ({model.code})\n[{x_mm:.1f},{y_mm:.1f}]"

        # Etiket yazdırma alanını ayarla
        last_c, last_r = _calc_cell_coords(model, model.per_page)
        rng = sheet.getCellRangeByPosition(0, 0, last_c, last_r)
        sheet.setPrintAreas((rng.getRangeAddress(),))

        cfg = {
            "model": model.to_dict(),
            "offset_x": float(offset_x),
            "offset_y": float(offset_y),
            "pad_l": float(pad_l),
            "pad_r": float(pad_r),
            "pad_t": float(pad_t),
            "pad_b": float(pad_b),
            "show_borders": bool(show_borders or calibration_test),
        }
        save_doc_config(doc, cfg)
    finally:
        doc.unlockControllers()

    return doc


def update_calc_tolerance(
    doc,
    offset_x: float,
    offset_y: float,
    pad_l: float,
    pad_r: float,
    pad_t: float,
    pad_b: float,
    show_borders: bool,
    left_margin: Optional[float] = None,
    top_margin: Optional[float] = None,
    h_gap: Optional[float] = None,
    v_gap: Optional[float] = None,
) -> int:
    """Mevcut Calc etiket çalışma sayfasının tolerans payını, dış kenarını, satır/sütun aralığını ve kenarlıklarını günceller."""
    cfg = load_doc_config(doc)
    if not cfg or "model" not in cfg:
        raise ValueError("Bu Calc dosyasında Tanex Etiket şablonu meta verisi bulunamadı.")

    model = LabelModel.from_dict(cfg["model"])
    if left_margin is not None:
        model.left_margin = float(left_margin)
    if top_margin is not None:
        model.top_margin = float(top_margin)
    if h_gap is not None and model.h_gap > 0.05:
        model.h_gap = max(0.05, float(h_gap))
    if v_gap is not None and model.v_gap > 0.05:
        model.v_gap = max(0.05, float(v_gap))

    sheet = doc.Sheets.getByIndex(0)

    doc.lockControllers()
    try:
        pstyle = doc.StyleFamilies.getByName("PageStyles").getByName(sheet.PageStyle)
        pstyle.LeftMargin = max(0, mm_to_100mm(model.left_margin + offset_x))
        pstyle.TopMargin = max(0, mm_to_100mm(model.top_margin + offset_y))

        if model.h_gap > 0.05:
            for c_idx in range(model.cols - 1):
                sheet.Columns.getByIndex(c_idx * 2 + 1).Width = mm_to_100mm(model.h_gap)
        if model.v_gap > 0.05:
            for r_idx in range(model.rows - 1):
                sheet.Rows.getByIndex(r_idx * 2 + 1).Height = mm_to_100mm(model.v_gap)

        bl = _make_calc_border(show_borders)
        for slot in range(1, model.per_page + 1):
            c, r = _calc_cell_coords(model, slot)
            cell = sheet.getCellByPosition(c, r)
            cell.ParaLeftMargin = mm_to_100mm(max(0.0, pad_l))
            cell.ParaRightMargin = mm_to_100mm(max(0.0, pad_r))
            cell.ParaTopMargin = mm_to_100mm(max(0.0, pad_t))
            cell.ParaBottomMargin = mm_to_100mm(max(0.0, pad_b))
            cell.LeftBorder = bl
            cell.RightBorder = bl
            cell.TopBorder = bl
            cell.BottomBorder = bl

        cfg["model"] = model.to_dict()
        cfg["offset_x"] = float(offset_x)
        cfg["offset_y"] = float(offset_y)
        cfg["pad_l"] = float(pad_l)
        cfg["pad_r"] = float(pad_r)
        cfg["pad_t"] = float(pad_t)
        cfg["pad_b"] = float(pad_b)
        cfg["show_borders"] = bool(show_borders)
        save_doc_config(doc, cfg)
    finally:
        doc.unlockControllers()

    return model.per_page


def apply_calc_safe_laser_margins(doc, min_edge_mm: float = 4.5, base_pad_mm: float = 1.5) -> int:
    """Calc etiket ızgarasında kağıt kenarına 4.5 mm'den yakın olan kenar hücrelerin iç boşluğunu artırır."""
    cfg = load_doc_config(doc)
    if not cfg or "model" not in cfg:
        raise ValueError("Bu Calc dosyasında Tanex Etiket şablonu meta verisi bulunamadı.")

    model = LabelModel.from_dict(cfg["model"])
    ox = float(cfg.get("offset_x", 0.0))
    oy = float(cfg.get("offset_y", 0.0))
    sheet = doc.Sheets.getByIndex(0)

    doc.lockControllers()
    try:
        for slot in range(1, model.per_page + 1):
            x_mm, y_mm, w_mm, h_mm = model.label_rect(slot - 1, offset_x=ox, offset_y=oy)
            right_gap = model.page_w - (x_mm + w_mm)
            bottom_gap = model.page_h - (y_mm + h_mm)

            pl = max(base_pad_mm, min_edge_mm - x_mm) if x_mm < min_edge_mm else base_pad_mm
            pr = max(base_pad_mm, min_edge_mm - right_gap) if right_gap < min_edge_mm else base_pad_mm
            pt = max(base_pad_mm, min_edge_mm - y_mm) if y_mm < min_edge_mm else base_pad_mm
            pb = max(base_pad_mm, min_edge_mm - bottom_gap) if bottom_gap < min_edge_mm else base_pad_mm

            pl = min(pl, w_mm * 0.35)
            pr = min(pr, w_mm * 0.35)
            pt = min(pt, h_mm * 0.35)
            pb = min(pb, h_mm * 0.35)

            c, r = _calc_cell_coords(model, slot)
            cell = sheet.getCellByPosition(c, r)
            cell.ParaLeftMargin = mm_to_100mm(pl)
            cell.ParaRightMargin = mm_to_100mm(pr)
            cell.ParaTopMargin = mm_to_100mm(pt)
            cell.ParaBottomMargin = mm_to_100mm(pb)

        cfg["pad_l"] = base_pad_mm
        cfg["pad_r"] = base_pad_mm
        cfg["pad_t"] = base_pad_mm
        cfg["pad_b"] = base_pad_mm
        save_doc_config(doc, cfg)
    finally:
        doc.unlockControllers()
    return model.per_page


def set_calc_label_alignment(doc, vert_align: Optional[str] = None, horiz_align: Optional[str] = None) -> int:
    """Calc etiket hücrelerinin dikey (TOP/CENTER/BOTTOM) ve yatay (LEFT/CENTER/RIGHT) hizalamasını ayarlar."""
    cfg = load_doc_config(doc)
    if not cfg or "model" not in cfg:
        raise ValueError("Bu Calc dosyasında Tanex Etiket şablonu meta verisi bulunamadı.")
    model = LabelModel.from_dict(cfg["model"])
    sheet = doc.Sheets.getByIndex(0)

    v_enum = {"TOP": "TOP", "CENTER": "CENTER", "BOTTOM": "BOTTOM"}
    h_enum = {"LEFT": "LEFT", "CENTER": "CENTER", "RIGHT": "RIGHT"}

    doc.lockControllers()
    try:
        for slot in range(1, model.per_page + 1):
            c, r = _calc_cell_coords(model, slot)
            cell = sheet.getCellByPosition(c, r)
            if vert_align and vert_align.upper() in v_enum:
                cell.VertJustify = uno.Enum("com.sun.star.table.CellVertJustify", v_enum[vert_align.upper()])
            if horiz_align and horiz_align.upper() in h_enum:
                cell.HoriJustify = uno.Enum("com.sun.star.table.CellHoriJustify", h_enum[horiz_align.upper()])
    finally:
        doc.unlockControllers()
    return model.per_page


def clear_calc_labels(doc, target_slots: Optional[List[int]] = None) -> int:
    """Calc etiket hücrelerinin metin ve üzerindeki grafiklerini temizler."""
    cfg = load_doc_config(doc)
    if not cfg or "model" not in cfg:
        raise ValueError("Bu Calc dosyasında Tanex Etiket şablonu meta verisi bulunamadı.")
    model = LabelModel.from_dict(cfg["model"])
    sheet = doc.Sheets.getByIndex(0)
    dp = sheet.getDrawPage()
    slots = target_slots or list(range(1, model.per_page + 1))

    doc.lockControllers()
    try:
        for slot in slots:
            if not (1 <= slot <= model.per_page):
                continue
            c, r = _calc_cell_coords(model, slot)
            cell = sheet.getCellByPosition(c, r)
            cell.String = ""
            for sh in _shapes_inside_cell(sheet, cell):
                dp.remove(sh)
    finally:
        doc.unlockControllers()
    return len(slots)


def create_sample_calc_data_doc(ctx):
    """Örnek ürün, fiyat, QR/barkod ve kopya adedi sütunlarıyla yeni Calc belgesi açar."""
    smgr = ctx.ServiceManager
    desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    doc = desktop.loadComponentFromURL("private:factory/scalc", "_blank", 0, ())
    sheet = doc.Sheets.getByIndex(0)
    headers = ["Başlık / Ürün Adı", "Alt Bilgi / Fiyat", "QR veya Barkod Verisi", "Kopya Adedi"]
    sample_rows = [
        ["Örnek Ürün A", "149,90 TL - Raf B2", "https://tanexlabel.com/urun/A", 4],
        ["Örnek Ürün B", "299,00 TL - Stok Var", "869000000001", 6],
        ["Kargo Paketi", "Kırılacak Eşya", "TR-2026-00042", 2],
    ]
    for c, h in enumerate(headers):
        cell = sheet.getCellByPosition(c, 0)
        cell.String = h
        cell.CharWeight = 150.0
        sheet.Columns.getByIndex(c).Width = 5200 if c != 3 else 3200
    for r_idx, row in enumerate(sample_rows, start=1):
        for c_idx, val in enumerate(row):
            cell = sheet.getCellByPosition(c_idx, r_idx)
            if isinstance(val, int):
                cell.Value = val
            else:
                cell.String = val
    return doc


def _shapes_inside_cell(sheet, cell) -> List:
    """Hücre sınırları içinde kalan DrawPage şekillerini döndürür."""
    dp = sheet.getDrawPage()
    cx, cy = cell.Position.X, cell.Position.Y
    cw, ch = cell.Size.Width, cell.Size.Height
    found = []
    for i in range(dp.getCount()):
        sh = dp.getByIndex(i)
        p = sh.getPosition()
        s = sh.getSize()
        mid_x = p.X + s.Width // 2
        mid_y = p.Y + s.Height // 2
        if cx <= mid_x <= cx + cw and cy <= mid_y <= cy + ch:
            found.append(sh)
    return found


def detect_active_calc_slot(doc) -> int:
    """Calc'ta seçili hücrenin 1-tabanlı etiket numarasını döndürür (yoksa 1)."""
    cfg = load_doc_config(doc)
    if not cfg or "model" not in cfg:
        return 1
    model = LabelModel.from_dict(cfg["model"])
    try:
        sel = doc.getCurrentController().getSelection()
        addr = sel.getRangeAddress()
        c, r = addr.StartColumn, addr.StartRow
        col_step = 2 if model.h_gap > 0.05 else 1
        row_step = 2 if model.v_gap > 0.05 else 1
        if c % col_step != 0 or r % row_step != 0:
            return 1
        slot = (r // row_step) * model.cols + (c // col_step) + 1
        if 1 <= slot <= model.per_page:
            return slot
    except Exception:
        pass
    return 1


def clone_calc_label(
    doc,
    source_slot: int,
    target_slots: List[int],
    sequential_start: int = 1,
) -> int:
    """Calc etiket hücresini (metin, stil + üzerindeki QR/barkod grafikleriyle) hedef slotlara klonlar."""
    cfg = load_doc_config(doc)
    if not cfg or "model" not in cfg:
        raise ValueError("Klonlama için Calc dosyasında Tanex Etiket şablonu bulunmalıdır.")

    model = LabelModel.from_dict(cfg["model"])
    sheet = doc.Sheets.getByIndex(0)
    sc, sr = _calc_cell_coords(model, source_slot)
    src_cell = sheet.getCellByPosition(sc, sr)
    src_shapes = _shapes_inside_cell(sheet, src_cell)
    dp = sheet.getDrawPage()

    cloned = 0
    seq = sequential_start
    pattern = re.compile(r"\{NO(?::(\d+))?\}")

    def _fmt_seq(m):
        spec = m.group(1)
        if spec:
            width = int(spec) if (len(spec) <= 2 and not spec.startswith("0")) else len(spec)
            return f"{seq:0{width}d}"
        return str(seq)

    doc.lockControllers()
    try:
        for tslot in target_slots:
            if not (1 <= tslot <= model.per_page):
                continue
            if tslot == source_slot:
                if "{NO" in src_cell.String:
                    src_cell.String = pattern.sub(_fmt_seq, src_cell.String)
                seq += 1
                continue

            tc, tr = _calc_cell_coords(model, tslot)
            tgt_cell = sheet.getCellByPosition(tc, tr)

            # İçeriği ve biçimlendirmeyi kopyala
            sheet.copyRange(tgt_cell.CellAddress, src_cell.RangeAddress)
            if "{NO" in tgt_cell.String:
                tgt_cell.String = pattern.sub(_fmt_seq, tgt_cell.String)

            # Hedef hücredeki eski şekilleri temizle, kaynak şekilleri göreli ofsetle kopyala
            for old_sh in _shapes_inside_cell(sheet, tgt_cell):
                dp.remove(old_sh)

            for sh in src_shapes:
                rel_x = sh.getPosition().X - src_cell.Position.X
                rel_y = sh.getPosition().Y - src_cell.Position.Y
                new_sh = doc.createInstance("com.sun.star.drawing.GraphicObjectShape")
                new_sh.Graphic = sh.Graphic
                dp.add(new_sh)
                new_sh.setPosition(_point(tgt_cell.Position.X + rel_x, tgt_cell.Position.Y + rel_y))
                new_sh.setSize(sh.getSize())

            cloned += 1
            seq += 1
    finally:
        doc.unlockControllers()

    return cloned


def insert_code_into_calc_cell(
    ctx,
    doc,
    kind: str,
    data: str,
    cell,
    width_mm: Optional[float] = None,
    height_mm: Optional[float] = None,
    ecc: str = "M",
    show_text: bool = True,
    pad_mm: float = 1.5,
):
    """Calc hücresinin içine güvenli kenar boşluğunu koruyarak vektör SVG QR/barkod ekler."""
    svg_xml = generate_code_svg(kind, data, ecc=ecc, show_text=show_text)
    graphic = load_svg_graphic(ctx, svg_xml)
    ratio = _svg_aspect_ratio(svg_xml)

    sheet = doc.Sheets.getByIndex(cell.RangeAddress.Sheet)
    dp = sheet.getDrawPage()

    cell_w_mm = cell.Size.Width / 100.0
    cell_h_mm = cell.Size.Height / 100.0
    avail_w = max(4.0, cell_w_mm - 2 * pad_mm)
    avail_h = max(4.0, cell_h_mm - 2 * pad_mm)

    if width_mm is None and height_mm is None:
        if kind.upper().startswith("QR"):
            side = min(avail_w, avail_h) * 0.85
            w_use, h_use = side, side
        else:
            w_use = avail_w * 0.92
            h_use = min(avail_h * 0.80, w_use / max(ratio, 0.2))
            w_use = min(avail_w * 0.92, h_use * ratio)
    else:
        w_use = min(width_mm or avail_w, avail_w)
        h_use = min(height_mm or (w_use / max(ratio, 0.1)), avail_h)

    w_100 = mm_to_100mm(w_use)
    h_100 = mm_to_100mm(h_use)

    # Hücre sağ alt veya ortalanmış yerleşim
    pos_x = cell.Position.X + max(mm_to_100mm(pad_mm), (cell.Size.Width - w_100) // 2)
    pos_y = cell.Position.Y + max(mm_to_100mm(pad_mm), cell.Size.Height - mm_to_100mm(pad_mm) - h_100)

    sh = doc.createInstance("com.sun.star.drawing.GraphicObjectShape")
    sh.Graphic = graphic
    dp.add(sh)
    sh.setPosition(_point(pos_x, pos_y))
    sh.setSize(_size(w_100, h_100))
    return sh


def batch_calc_to_writer(
    ctx,
    calc_doc,
    model: LabelModel,
    col_title: int = 0,
    col_subtitle: int = 1,
    col_code: int = 2,
    col_copies: int = 3,
    code_kind: str = "QR",
    has_header: bool = True,
    start_slot: int = 1,
    offset_x: float = 0.0,
    offset_y: float = 0.0,
    padding: Optional[float] = None,
    show_borders: bool = False,
):
    """Calc tablosundaki satırlardan kopya adetli ve QR/barkodlu Writer etiket belgesi üretir."""
    sheet = calc_doc.Sheets.getByIndex(0)
    cursor = sheet.createCursor()
    cursor.gotoStartOfUsedArea(False)
    cursor.gotoEndOfUsedArea(True)
    end_row = cursor.RangeAddress.EndRow
    start_row = 1 if has_header else 0

    items: List[Tuple[str, str, str]] = []
    for r in range(start_row, end_row + 1):
        title = sheet.getCellByPosition(col_title, r).String.strip() if col_title >= 0 else ""
        sub = sheet.getCellByPosition(col_subtitle, r).String.strip() if col_subtitle >= 0 else ""
        code_val = sheet.getCellByPosition(col_code, r).String.strip() if col_code >= 0 else ""
        if col_copies >= 0:
            c_cell = sheet.getCellByPosition(col_copies, r)
            try:
                copies = max(0, int(round(c_cell.Value))) if c_cell.String.strip() else 1
            except Exception:
                copies = 1
        else:
            copies = 1

        if not (title or sub or code_val) or copies <= 0:
            continue
        for _ in range(copies):
            items.append((title, sub, code_val))

    if not items:
        raise ValueError("Calc sayfasında yazdırılacak geçerli etiket satırı bulunamadı.")

    total_slots = max(1, start_slot - 1) + len(items)
    needed_pages = (total_slots + model.per_page - 1) // model.per_page
    pad = model.default_padding if padding is None else padding

    writer_doc = create_label_document(
        ctx,
        model=model,
        offset_x=offset_x,
        offset_y=offset_y,
        pad_l=pad,
        pad_r=pad,
        pad_t=pad,
        pad_b=pad,
        show_borders=show_borders,
        pages=needed_pages,
    )

    frames = get_sorted_label_frames(writer_doc)
    svg_cache: Dict[str, Tuple] = {}

    writer_doc.lockControllers()
    try:
        for i, (title, sub, code_val) in enumerate(items):
            slot_idx = (start_slot - 1) + i
            if slot_idx >= len(frames):
                break
            frame = frames[slot_idx]
            ft = frame.getText()
            cur = ft.createTextCursor()

            font_title = 8.0 if model.label_h < 25 else 10.0
            font_sub = 7.0 if model.label_h < 25 else 8.5

            if title:
                cur.CharHeight = font_title
                cur.CharWeight = 150.0  # Bold
                ft.insertString(cur, title, False)
            if sub:
                if title:
                    ft.insertControlCharacter(cur, 0, False)
                cur.CharHeight = font_sub
                cur.CharWeight = 100.0
                ft.insertString(cur, sub, False)

            if code_val and code_kind.upper() != "YOK":
                key = f"{code_kind}:{code_val}"
                if key not in svg_cache:
                    svg_xml = generate_code_svg(code_kind, code_val)
                    svg_cache[key] = (load_svg_graphic(ctx, svg_xml), _svg_aspect_ratio(svg_xml))
                graphic, ratio = svg_cache[key]

                avail_w = max(4.0, (frame.Width - frame.LeftBorderDistance - frame.RightBorderDistance) / 100.0 - 0.5)
                avail_h = max(4.0, (frame.Height - frame.TopBorderDistance - frame.BottomBorderDistance) / 100.0 - 0.5)
                has_txt = bool(title or sub)
                max_code_h = avail_h * (0.48 if has_txt else 0.85)

                if code_kind.upper().startswith("QR"):
                    side = min(avail_w * 0.7, max_code_h)
                    w_use, h_use = side, side
                else:
                    w_use = avail_w * 0.90
                    h_use = min(max_code_h, w_use / max(ratio, 0.2))
                    w_use = min(avail_w * 0.90, h_use * ratio)

                if has_txt:
                    ft.insertControlCharacter(cur, 0, False)
                gobj = writer_doc.createInstance("com.sun.star.text.TextGraphicObject")
                gobj.Graphic = graphic
                gobj.AnchorType = uno.Enum("com.sun.star.text.TextContentAnchorType", "AS_CHARACTER")
                gobj.Width = mm_to_100mm(w_use)
                gobj.Height = mm_to_100mm(h_use)
                ft.insertTextContent(cur, gobj, False)
    finally:
        writer_doc.unlockControllers()

    return writer_doc, len(items)

# ==========================================================================
# MODULE: ui_dialogs.py
# ==========================================================================
"""LibreTNX — Bilingual (EN/TR) Step-tabbed UNO AWT UI for Writer & Calc."""

import traceback
from typing import Callable, Dict, List, Optional

import uno
from com.sun.star.awt import XActionListener, XItemListener
from com.sun.star.awt.MessageBoxButtons import BUTTONS_OK
from com.sun.star.awt.MessageBoxType import ERRORBOX, INFOBOX, WARNINGBOX
import unohelper



def show_message(ctx, title: str, message: str, box_type=INFOBOX, parent_peer=None) -> None:
    try:
        smgr = ctx.ServiceManager
        toolkit = smgr.createInstanceWithContext("com.sun.star.awt.Toolkit", ctx)
        win = parent_peer
        if win is None:
            desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
            frame = desktop.getCurrentFrame()
            win = frame.getContainerWindow() if frame else None
        if win is not None:
            mb = toolkit.createMessageBox(win, box_type, BUTTONS_OK, title, message)
            mb.execute()
            mb.dispose()
    except Exception:
        pass


class _ActionListener(unohelper.Base, XActionListener):
    def __init__(self, callback: Callable, ctx=None, dialog=None):
        self.callback = callback
        self.ctx = ctx
        self.dialog = dialog

    def actionPerformed(self, event):
        try:
            self.callback(event)
        except Exception as ex:
            if self.ctx is not None:
                peer = self.dialog.getPeer() if self.dialog is not None else None
                show_message(self.ctx, "Error", f"{ex}\n\n{traceback.format_exc(limit=3)}", ERRORBOX, parent_peer=peer)

    def disposing(self, event):
        pass


class _ItemListener(unohelper.Base, XItemListener):
    def __init__(self, callback: Callable, ctx=None, dialog=None):
        self.callback = callback
        self.ctx = ctx
        self.dialog = dialog

    def itemStateChanged(self, event):
        try:
            self.callback(event)
        except Exception as ex:
            if self.ctx is not None:
                peer = self.dialog.getPeer() if self.dialog is not None else None
                show_message(self.ctx, "Error", str(ex), ERRORBOX, parent_peer=peer)

    def disposing(self, event):
        pass


class DialogBuilder:
    """Native UNO Step-based multi-tab dialog helper."""

    def __init__(self, ctx, title: str, width: int, height: int):
        self.ctx = ctx
        self.smgr = ctx.ServiceManager
        self.model = self.smgr.createInstanceWithContext("com.sun.star.awt.UnoControlDialogModel", ctx)
        self.model.Title = title
        self.model.Width = width
        self.model.Height = height
        self.model.Step = 1
        self.dialog = self.smgr.createInstanceWithContext("com.sun.star.awt.UnoControlDialog", ctx)
        self.dialog.setModel(self.model)
        self._tab = 0
        self._listeners: List = []
        self._current_step: int = 0

    def set_step(self, step: int) -> None:
        self._current_step = step

    def show_step(self, step: int) -> None:
        self.model.Step = step

    def _next_tab(self) -> int:
        self._tab += 1
        return self._tab

    def add_label(self, name: str, x: int, y: int, w: int, h: int, text: str, bold: bool = False, multi: bool = False):
        m = self.model.createInstance("com.sun.star.awt.UnoControlFixedTextModel")
        m.Name = name
        m.PositionX = x
        m.PositionY = y
        m.Width = w
        m.Height = h
        m.Label = text
        m.MultiLine = multi
        m.Step = self._current_step
        if bold:
            fd = m.FontDescriptor
            fd.Weight = 150.0
            m.FontDescriptor = fd
        self.model.insertByName(name, m)
        return self.dialog.getControl(name)

    def add_line(self, name: str, x: int, y: int, w: int):
        m = self.model.createInstance("com.sun.star.awt.UnoControlFixedLineModel")
        m.Name = name
        m.PositionX = x
        m.PositionY = y
        m.Width = w
        m.Height = 2
        m.Step = self._current_step
        self.model.insertByName(name, m)
        return self.dialog.getControl(name)

    def add_edit(self, name: str, x: int, y: int, w: int, h: int, text: str = ""):
        m = self.model.createInstance("com.sun.star.awt.UnoControlEditModel")
        m.Name = name
        m.PositionX = x
        m.PositionY = y
        m.Width = w
        m.Height = h
        m.Text = text
        m.Step = self._current_step
        m.TabIndex = self._next_tab()
        self.model.insertByName(name, m)
        return self.dialog.getControl(name)

    def add_num(
        self,
        name: str,
        x: int,
        y: int,
        w: int,
        h: int,
        val: float,
        min_v: float = -50.0,
        max_v: float = 500.0,
        step: float = 0.5,
        decimals: int = 2,
    ):
        m = self.model.createInstance("com.sun.star.awt.UnoControlNumericFieldModel")
        m.Name = name
        m.PositionX = x
        m.PositionY = y
        m.Width = w
        m.Height = h
        m.ValueMin = min_v
        m.ValueMax = max_v
        m.ValueStep = step
        m.DecimalAccuracy = decimals
        m.Spin = True
        m.Value = float(val)
        m.Step = self._current_step
        m.TabIndex = self._next_tab()
        self.model.insertByName(name, m)
        return self.dialog.getControl(name)

    def add_combo(self, name: str, x: int, y: int, w: int, h: int, items: List[str], selected: int = 0, on_change=None):
        m = self.model.createInstance("com.sun.star.awt.UnoControlListBoxModel")
        m.Name = name
        m.PositionX = x
        m.PositionY = y
        m.Width = w
        m.Height = h
        m.Dropdown = True
        m.StringItemList = tuple(items)
        if items:
            m.SelectedItems = (min(selected, len(items) - 1),)
        m.Step = self._current_step
        m.TabIndex = self._next_tab()
        self.model.insertByName(name, m)
        ctrl = self.dialog.getControl(name)
        if on_change is not None:
            lst = _ItemListener(on_change, self.ctx, self.dialog)
            ctrl.addItemListener(lst)
            self._listeners.append(lst)
        return ctrl

    def add_check(self, name: str, x: int, y: int, w: int, h: int, text: str, checked: bool = False):
        m = self.model.createInstance("com.sun.star.awt.UnoControlCheckBoxModel")
        m.Name = name
        m.PositionX = x
        m.PositionY = y
        m.Width = w
        m.Height = h
        m.Label = text
        m.State = 1 if checked else 0
        m.Step = self._current_step
        m.TabIndex = self._next_tab()
        self.model.insertByName(name, m)
        return self.dialog.getControl(name)

    def add_button(
        self,
        name: str,
        x: int,
        y: int,
        w: int,
        h: int,
        text: str,
        on_click: Optional[Callable] = None,
        default: bool = False,
        push_type: int = 0,
    ):
        m = self.model.createInstance("com.sun.star.awt.UnoControlButtonModel")
        m.Name = name
        m.PositionX = x
        m.PositionY = y
        m.Width = w
        m.Height = h
        m.Label = text
        m.DefaultButton = default
        m.PushButtonType = push_type
        m.Step = self._current_step
        m.TabIndex = self._next_tab()
        self.model.insertByName(name, m)
        ctrl = self.dialog.getControl(name)
        if on_click is not None:
            lst = _ActionListener(on_click, self.ctx, self.dialog)
            ctrl.addActionListener(lst)
            self._listeners.append(lst)
        return ctrl

    def execute(self) -> int:
        try:
            toolkit = self.smgr.createInstanceWithContext("com.sun.star.awt.Toolkit", self.ctx)
            parent = None
            try:
                desktop = self.smgr.createInstanceWithContext("com.sun.star.frame.Desktop", self.ctx)
                frame = desktop.getCurrentFrame()
                if frame is not None:
                    parent = frame.getContainerWindow()
            except Exception:
                parent = None
            self.dialog.createPeer(toolkit, parent)
            return self.dialog.execute()
        finally:
            self.dialog.dispose()


def _is_calc_doc(doc) -> bool:
    return doc is not None and doc.supportsService("com.sun.star.sheet.SpreadsheetDocument")


def _is_writer_doc(doc) -> bool:
    return doc is not None and doc.supportsService("com.sun.star.text.TextDocument")


def _find_open_calc_doc(ctx):
    try:
        smgr = ctx.ServiceManager
        desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        comp = desktop.getCurrentComponent()
        if _is_calc_doc(comp):
            return comp
        frames = desktop.getFrames()
        for i in range(frames.getCount()):
            c = frames.getByIndex(i).getController().getModel()
            if _is_calc_doc(c):
                return c
    except Exception:
        pass
    return None


def show_hub_dialog(ctx, current_doc=None, initial_tab: int = 0, lang: Optional[str] = None) -> None:
    cur_lang = lang or detect_ui_language(ctx)
    switch_lang_target = {"next": None, "tab": initial_tab, "doc": current_doc}

    def L(key: str, **kwargs) -> str:
        return tr(cur_lang, key, **kwargs)

    db = DialogBuilder(ctx, L("win_title"), 400, 344)
    doc_ref = {"doc": current_doc}

    def get_doc():
        if doc_ref["doc"] is not None:
            return doc_ref["doc"]
        smgr = ctx.ServiceManager
        desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        return desktop.getCurrentComponent()

    def msg(title: str, text: str, box_type=INFOBOX):
        show_message(ctx, title, text, box_type=box_type, parent_peer=db.dialog.getPeer())

    # --- Step 0: Persistent Tab Bar & Bottom Status / Language / Close Bar ---
    db.set_step(0)
    tab_titles = [L("tab_0"), L("tab_1"), L("tab_2"), L("tab_3"), L("tab_4")]
    tab_btns = []
    tab_w = 74
    for t_idx, t_lbl in enumerate(tab_titles):
        def _mk_tab_cb(tid):
            return lambda _e: switch_tab(tid)
        btn = db.add_button(f"tab_{t_idx}", 8 + t_idx * (tab_w + 3), 6, tab_w, 18, t_lbl, _mk_tab_cb(t_idx))
        tab_btns.append(btn)

    db.add_line("top_sep", 8, 27, 384)
    db.add_line("bot_sep", 8, 313, 384)
    lbl_status = db.add_label("lbl_status", 10, 321, 248, 14, L("ready"))

    def on_toggle_lang(_e):
        switch_lang_target["next"] = "en" if cur_lang == "tr" else "tr"
        switch_lang_target["tab"] = max(0, db.model.Step - 1)
        switch_lang_target["doc"] = doc_ref["doc"]
        db.dialog.endExecute()

    db.add_button("btn_lang", 264, 318, 52, 18, L("lang_btn"), on_toggle_lang)
    db.add_button("btn_hub_close", 322, 318, 70, 18, L("close"), lambda _e: db.dialog.endExecute(), push_type=2)

    def set_status(text: str) -> None:
        lbl_status.setText(text)

    # ========================================================================
    # STEP 1 (TAB 0): TEMPLATES & GEOMETRY
    # ========================================================================
    db.set_step(1)
    categories = [L("cat_all"), L("cat_a6"), L("cat_a4"), L("cat_prof")]
    cat_map = {L("cat_all"): "ALL", L("cat_a6"): "A6", L("cat_a4"): "A4"}
    t0_state = {"models": get_all_models(), "profiles": load_user_profiles(), "is_prof": False}

    db.add_label("s0_h1", 10, 33, 380, 12, L("s0_h1"), bold=True)
    db.add_label("s0_lc", 10, 50, 44, 12, L("category"))

    def s0_read_raw_model() -> LabelModel:
        idx = s0_mod.getSelectedItemPos()
        code, cat, notes = "CUSTOM", "A4", ""
        if not t0_state["is_prof"] and 0 <= idx < len(t0_state["models"]):
            b = t0_state["models"][idx]
            code, cat, notes = b.code, b.category, b.notes
        elif t0_state["is_prof"]:
            pnames = sorted(t0_state["profiles"].keys())
            if 0 <= idx < len(pnames):
                bd = t0_state["profiles"][pnames[idx]]["model"]
                code = bd.get("code", "CUSTOM")
                cat = bd.get("category", "A4")
        return LabelModel(
            code=code,
            name=f"{code} ({s0_lw.getValue():.1f}x{s0_lh.getValue():.1f} mm)",
            category="A6" if s0_pw.getValue() <= 130 else cat,
            page_w=float(s0_pw.getValue()),
            page_h=float(s0_ph.getValue()),
            label_w=float(s0_lw.getValue()),
            label_h=float(s0_lh.getValue()),
            cols=int(s0_cols.getValue()),
            rows=int(s0_rows.getValue()),
            left_margin=float(s0_ml.getValue()),
            top_margin=float(s0_mt.getValue()),
            h_gap=float(s0_hg.getValue()),
            v_gap=float(s0_vg.getValue()),
            default_padding=float(s0_pad.getValue()),
            notes=notes,
        )

    def s0_effective_model() -> LabelModel:
        m = s0_read_raw_model()
        a4_idx = s0_a4mode.getSelectedItemPos()
        if a4_idx == 1:
            return m.with_a4_carrier("CENTER")
        if a4_idx == 2:
            return m.with_a4_carrier("LEFT")
        return m

    def s0_refresh_info():
        m = s0_effective_model()
        pad = float(s0_pad.getValue())
        iw = max(0.0, m.label_w - 2 * pad)
        ih = max(0.0, m.label_h - 2 * pad)
        s0_card.setText(L("grid_summary", cols=m.cols, rows=m.rows, per_page=m.per_page, iw=iw, ih=ih, notes=m.notes))
        warns = m.edge_clearance_warnings(float(s0_ox.getValue()), float(s0_oy.getValue()))
        if warns:
            s0_warn.setText(L("warn_prefix") + " | ".join(warns[:2]))
        else:
            s0_warn.setText(L("warn_safe"))

    def s0_apply_model(m: LabelModel, ox: float = 0.0, oy: float = 0.0, pad: Optional[float] = None, brd: bool = True):
        s0_pw.setValue(m.page_w)
        s0_ph.setValue(m.page_h)
        s0_lw.setValue(m.label_w)
        s0_lh.setValue(m.label_h)
        s0_cols.setValue(m.cols)
        s0_rows.setValue(m.rows)
        s0_ml.setValue(m.left_margin)
        s0_mt.setValue(m.top_margin)
        s0_hg.setValue(m.h_gap)
        s0_vg.setValue(m.v_gap)
        s0_ox.setValue(ox)
        s0_oy.setValue(oy)
        s0_pad.setValue(m.default_padding if pad is None else pad)
        s0_chk_brd.setState(1 if brd else 0)
        s0_pname.setText(f"Laser_{m.code}")
        s0_refresh_info()

    def s0_on_mod(_e):
        idx = s0_mod.getSelectedItemPos()
        if idx < 0:
            return
        if t0_state["is_prof"]:
            pnames = sorted(t0_state["profiles"].keys())
            if idx < len(pnames):
                pd = t0_state["profiles"][pnames[idx]]
                m = LabelModel.from_dict(pd["model"])
                s0_apply_model(m, pd.get("offset_x", 0.0), pd.get("offset_y", 0.0), pd.get("padding", m.default_padding), pd.get("show_borders", True))
        elif idx < len(t0_state["models"]):
            s0_apply_model(t0_state["models"][idx])

    def s0_on_cat(_e):
        ct = s0_cat.getSelectedItem()
        s0_mod.removeItems(0, s0_mod.getItemCount())
        if ct == L("cat_prof"):
            t0_state["is_prof"] = True
            t0_state["profiles"] = load_user_profiles()
            pnames = sorted(t0_state["profiles"].keys())
            if pnames:
                s0_mod.addItems(tuple(pnames), 0)
                s0_mod.selectItemPos(0, True)
                s0_on_mod(None)
            else:
                s0_card.setText(L("no_profiles"))
        else:
            t0_state["is_prof"] = False
            t0_state["models"] = get_all_models(cat_map.get(ct))
            s0_mod.addItems(tuple(m.name for m in t0_state["models"]), 0)
            if t0_state["models"]:
                s0_mod.selectItemPos(0, True)
                s0_on_mod(None)

    s0_cat = db.add_combo("s0_cat", 56, 48, 112, 14, categories, 0, on_change=s0_on_cat)
    db.add_label("s0_lm", 174, 50, 34, 12, L("model"))
    s0_mod = db.add_combo("s0_mod", 210, 48, 180, 14, [m.name for m in t0_state["models"]], 0, on_change=s0_on_mod)

    s0_card = db.add_label("s0_card", 10, 66, 380, 24, "", multi=True)

    db.add_label("s0_pw_l", 10, 95, 48, 12, L("page_w"))
    s0_pw = db.add_num("s0_pw", 58, 93, 46, 13, 105.0, 20, 500, 1.0, 1)
    db.add_label("s0_ph_l", 110, 95, 48, 12, L("page_h"))
    s0_ph = db.add_num("s0_ph", 158, 93, 46, 13, 148.0, 20, 500, 1.0, 1)
    db.add_label("s0_c_l", 214, 95, 28, 12, L("cols"))
    s0_cols = db.add_num("s0_cols", 244, 93, 38, 13, 3, 1, 30, 1, 0)
    db.add_label("s0_r_l", 292, 95, 28, 12, L("rows"))
    s0_rows = db.add_num("s0_rows", 322, 93, 38, 13, 6, 1, 50, 1, 0)

    db.add_label("s0_lw_l", 10, 114, 48, 12, L("lbl_w"))
    s0_lw = db.add_num("s0_lw", 58, 112, 46, 13, 32.0, 3, 300, 0.5, 2)
    db.add_label("s0_lh_l", 110, 114, 48, 12, L("lbl_h"))
    s0_lh = db.add_num("s0_lh", 158, 112, 46, 13, 22.0, 3, 300, 0.5, 2)

    db.add_label("s0_ml_l", 10, 133, 48, 12, L("left_m"))
    s0_ml = db.add_num("s0_ml", 58, 131, 46, 13, 4.3, 0, 100, 0.1, 2)
    db.add_label("s0_mt_l", 110, 133, 48, 12, L("top_m"))
    s0_mt = db.add_num("s0_mt", 158, 131, 46, 13, 0.4, 0, 100, 0.1, 2)
    db.add_label("s0_hg_l", 214, 133, 38, 12, L("h_gap"))
    s0_hg = db.add_num("s0_hg", 252, 131, 42, 13, 1.9, 0, 50, 0.1, 2)
    db.add_label("s0_vg_l", 302, 133, 34, 12, L("v_gap"))
    s0_vg = db.add_num("s0_vg", 338, 131, 42, 13, 3.1, 0, 50, 0.1, 2)

    db.add_label("s0_tol_h", 10, 152, 380, 12, L("s0_tol_h"), bold=True)
    db.add_label("s0_ox_l", 10, 169, 48, 12, L("x_off"))
    s0_ox = db.add_num("s0_ox", 58, 167, 46, 13, 0.0, -30, 30, 0.2, 2)
    db.add_label("s0_oy_l", 110, 169, 48, 12, L("y_off"))
    s0_oy = db.add_num("s0_oy", 158, 167, 46, 13, 0.0, -30, 30, 0.2, 2)
    db.add_label("s0_pad_l", 214, 169, 52, 12, L("padding"))
    s0_pad = db.add_num("s0_pad", 268, 167, 44, 13, 1.8, 0, 20, 0.2, 2)
    db.add_label("s0_pg_l", 322, 169, 28, 12, L("pages"))
    s0_pages = db.add_num("s0_pages", 352, 167, 32, 13, 1, 1, 50, 1, 0)

    db.add_label("s0_a4m_l", 10, 189, 68, 12, L("a4_mode_lbl"))
    s0_a4mode = db.add_combo(
        "s0_a4mode",
        80,
        187,
        310,
        14,
        [L("a4_modes_0"), L("a4_modes_1"), L("a4_modes_2")],
        0,
        on_change=lambda _e: s0_refresh_info(),
    )

    s0_warn = db.add_label("s0_warn", 10, 206, 380, 14, "")
    s0_chk_brd = db.add_check("s0_chk_brd", 10, 224, 182, 12, L("show_borders"), True)
    s0_chk_cal = db.add_check("s0_chk_cal", 198, 224, 192, 12, L("calib_test"), False)

    db.add_label("s0_pn_l", 10, 246, 52, 12, L("prof_name"))
    s0_pname = db.add_edit("s0_pname", 64, 244, 152, 14, "Laser_OFC-116")

    def s0_swap(_e):
        w, h = s0_lw.getValue(), s0_lh.getValue()
        s0_lw.setValue(h)
        s0_lh.setValue(w)
        s0_refresh_info()

    def s0_save_prof(_e):
        pn = s0_pname.getText().strip()
        if not pn:
            msg("!", L("no_profiles"), WARNINGBOX)
            return
        m = s0_effective_model()
        save_user_profile(pn, m, float(s0_ox.getValue()), float(s0_oy.getValue()), float(s0_pad.getValue()), bool(s0_chk_brd.getState()))
        t0_state["profiles"] = load_user_profiles()
        set_status(f"{pn} OK")

    def s0_del_prof(_e):
        pn = s0_mod.getSelectedItem() if t0_state["is_prof"] else s0_pname.getText().strip()
        if pn and delete_user_profile(pn):
            s0_on_cat(None)
            set_status(f"{pn} deleted")

    def s0_create_writer(_e):
        m = s0_effective_model()
        pad = float(s0_pad.getValue())
        new_doc = create_label_document(
            ctx,
            model=m,
            offset_x=float(s0_ox.getValue()),
            offset_y=float(s0_oy.getValue()),
            pad_l=pad,
            pad_r=pad,
            pad_t=pad,
            pad_b=pad,
            show_borders=bool(s0_chk_brd.getState()),
            pages=int(s0_pages.getValue()),
            calibration_test=bool(s0_chk_cal.getState()),
        )
        doc_ref["doc"] = new_doc
        set_status(f"Writer: {m.code} ({m.page_w:.0f}x{m.page_h:.0f} mm)")

    def s0_create_calc(_e):
        m = s0_effective_model()
        pad = float(s0_pad.getValue())
        new_doc = create_calc_label_sheet(
            ctx,
            model=m,
            offset_x=float(s0_ox.getValue()),
            offset_y=float(s0_oy.getValue()),
            pad_l=pad,
            pad_r=pad,
            pad_t=pad,
            pad_b=pad,
            show_borders=bool(s0_chk_brd.getState()),
            calibration_test=bool(s0_chk_cal.getState()),
        )
        doc_ref["doc"] = new_doc
        set_status(f"Calc: {m.code} ({m.page_w:.0f}x{m.page_h:.0f} mm)")

    db.add_button("s0_btn_swap", 214, 112, 176, 14, L("swap_wh"), s0_swap)
    db.add_button("s0_btn_psave", 222, 243, 90, 15, L("save_prof"), s0_save_prof)
    db.add_button("s0_btn_pdel", 316, 243, 74, 15, L("del_prof"), s0_del_prof)
    db.add_button("s0_btn_w", 10, 274, 186, 26, L("create_writer"), s0_create_writer, default=True)
    db.add_button("s0_btn_c", 204, 274, 186, 26, L("create_calc"), s0_create_calc)

    # ========================================================================
    # STEP 2 (TAB 1): MARGIN / OFFSET / GAP CALIBRATION TOOL
    # ========================================================================
    db.set_step(2)
    s1_info = db.add_label("s1_info", 10, 33, 380, 18, L("s1_no_doc"), multi=True, bold=True)

    db.add_label("s1_nudge_h", 10, 56, 224, 12, L("s1_nudge_h"), bold=True)
    db.add_label("s1_step_l", 244, 56, 56, 12, L("step_mm"))
    s1_step = db.add_combo("s1_step", 304, 54, 54, 14, ["0.1", "0.2", "0.5", "1.0"], 2)

    db.add_label("s1_ox_l", 10, 76, 48, 12, L("x_off"))
    s1_ox = db.add_num("s1_ox", 58, 74, 48, 13, 0.0, -30, 30, 0.1, 2)
    db.add_label("s1_oy_l", 114, 76, 48, 12, L("y_off"))
    s1_oy = db.add_num("s1_oy", 162, 74, 48, 13, 0.0, -30, 30, 0.1, 2)

    db.add_label("s1_ml_l", 10, 98, 48, 12, L("left_ext"))
    s1_ml = db.add_num("s1_ml", 58, 96, 48, 13, 4.3, 0, 150, 0.1, 2)
    db.add_label("s1_mt_l", 114, 98, 48, 12, L("top_ext"))
    s1_mt = db.add_num("s1_mt", 162, 96, 48, 13, 0.4, 0, 150, 0.1, 2)

    db.add_label("s1_hg_l", 10, 120, 72, 12, L("col_gap"))
    s1_hg = db.add_num("s1_hg", 84, 118, 48, 13, 1.9, 0, 50, 0.1, 2)
    db.add_label("s1_vg_l", 142, 120, 72, 12, L("row_gap"))
    s1_vg = db.add_num("s1_vg", 216, 118, 48, 13, 3.1, 0, 50, 0.1, 2)

    db.add_label("s1_pad_h", 10, 138, 380, 12, L("s1_pad_h"), bold=True)
    db.add_label("s1_pl_l", 10, 155, 26, 12, L("pad_l"))
    s1_pl = db.add_num("s1_pl", 36, 153, 44, 13, 1.8, 0, 25, 0.2, 2)
    db.add_label("s1_pr_l", 86, 155, 28, 12, L("pad_r"))
    s1_pr = db.add_num("s1_pr", 114, 153, 44, 13, 1.8, 0, 25, 0.2, 2)
    db.add_label("s1_pt_l", 164, 155, 26, 12, L("pad_t"))
    s1_pt = db.add_num("s1_pt", 190, 153, 44, 13, 1.8, 0, 25, 0.2, 2)
    db.add_label("s1_pb_l", 240, 155, 22, 12, L("pad_b"))
    s1_pb = db.add_num("s1_pb", 262, 153, 44, 13, 1.8, 0, 25, 0.2, 2)

    s1_chk_brd = db.add_check("s1_chk_brd", 10, 198, 380, 12, L("s1_chk_brd"), False)
    db.add_label("s1_aln_h", 10, 216, 380, 12, L("s1_aln_h"), bold=True)
    s1_warn = db.add_label("s1_warn", 10, 254, 380, 14, "")

    def _s1_apply_live() -> bool:
        d = get_doc()
        cfg = load_doc_config(d) if d else None
        if not cfg or "model" not in cfg:
            msg("LibreTNX", L("s1_no_doc"), WARNINGBOX)
            return False
        ox, oy = float(s1_ox.getValue()), float(s1_oy.getValue())
        ml, mt = float(s1_ml.getValue()), float(s1_mt.getValue())
        hg, vg = float(s1_hg.getValue()), float(s1_vg.getValue())
        pl, pr, pt, pb = float(s1_pl.getValue()), float(s1_pr.getValue()), float(s1_pt.getValue()), float(s1_pb.getValue())
        brd = bool(s1_chk_brd.getState())
        if _is_writer_doc(d):
            cnt = update_writer_tolerance(d, ox, oy, pl, pr, pt, pb, brd, left_margin=ml, top_margin=mt, h_gap=hg, v_gap=vg)
        elif _is_calc_doc(d):
            cnt = update_calc_tolerance(d, ox, oy, pl, pr, pt, pb, brd, left_margin=ml, top_margin=mt, h_gap=hg, v_gap=vg)
        else:
            return False
        m = LabelModel.from_dict(load_doc_config(d)["model"])
        warns = m.edge_clearance_warnings(ox, oy)
        s1_warn.setText((L("warn_prefix") + warns[0]) if warns else L("warn_safe"))
        set_status(f"{cnt} | X:{ox:+.1f} Y:{oy:+.1f} | Gap:{hg:.1f}x{vg:.1f}")
        return True

    def _nudge(dx_sign: int, dy_sign: int):
        step = float(s1_step.getSelectedItem() or "0.5")
        s1_ox.setValue(round(float(s1_ox.getValue()) + dx_sign * step, 2))
        s1_oy.setValue(round(float(s1_oy.getValue()) + dy_sign * step, 2))
        _s1_apply_live()

    db.add_button("s1_up", 286, 70, 32, 14, "▲", lambda _e: _nudge(0, -1))
    db.add_button("s1_lt", 250, 85, 34, 14, "◄", lambda _e: _nudge(-1, 0))
    db.add_button("s1_zr", 286, 85, 32, 14, "0,0", lambda _e: (s1_ox.setValue(0.0), s1_oy.setValue(0.0), _s1_apply_live()))
    db.add_button("s1_rt", 320, 85, 34, 14, "►", lambda _e: _nudge(1, 0))
    db.add_button("s1_dn", 286, 100, 32, 14, "▼", lambda _e: _nudge(0, 1))

    def s1_eq(_e):
        v = s1_pl.getValue()
        s1_pr.setValue(v)
        s1_pt.setValue(v)
        s1_pb.setValue(v)

    def s1_safe_laser(_e):
        d = get_doc()
        if not d:
            return
        base = float(s1_pl.getValue())
        if _is_writer_doc(d):
            cnt = apply_writer_safe_laser_margins(d, min_edge_mm=4.5, base_pad_mm=base)
        elif _is_calc_doc(d):
            cnt = apply_calc_safe_laser_margins(d, min_edge_mm=4.5, base_pad_mm=base)
        else:
            msg("LibreTNX", L("s1_no_doc"), WARNINGBOX)
            return
        set_status(f"Safe >=4.5 mm -> {cnt}")

    def s1_align(va=None, ha=None):
        d = get_doc()
        if not d:
            return
        if _is_writer_doc(d):
            set_writer_label_alignment(d, vert_align=va, horiz_align=ha)
        elif _is_calc_doc(d):
            set_calc_label_alignment(d, vert_align=va, horiz_align=ha)
        set_status("Alignment updated.")

    def s1_test_page(_e):
        d = get_doc()
        cfg = load_doc_config(d) if d else None
        if not cfg or "model" not in cfg:
            msg("LibreTNX", L("s1_no_doc"), WARNINGBOX)
            return
        m = LabelModel.from_dict(cfg["model"])
        m.left_margin = float(s1_ml.getValue())
        m.top_margin = float(s1_mt.getValue())
        m.h_gap = float(s1_hg.getValue())
        m.v_gap = float(s1_vg.getValue())
        ox, oy = float(s1_ox.getValue()), float(s1_oy.getValue())
        pl, pr, pt, pb = float(s1_pl.getValue()), float(s1_pr.getValue()), float(s1_pt.getValue()), float(s1_pb.getValue())
        if _is_calc_doc(d):
            new_doc = create_calc_label_sheet(ctx, m, ox, oy, pl, pr, pt, pb, show_borders=True, calibration_test=True)
        else:
            new_doc = create_label_document(ctx, m, ox, oy, pl, pr, pt, pb, show_borders=True, calibration_test=True)
        doc_ref["doc"] = new_doc
        set_status("Test sheet created.")

    def s1_save_prof(_e):
        d = get_doc()
        cfg = load_doc_config(d) if d else None
        if not cfg or "model" not in cfg:
            return
        m = LabelModel.from_dict(cfg["model"])
        m.left_margin = float(s1_ml.getValue())
        m.top_margin = float(s1_mt.getValue())
        m.h_gap = float(s1_hg.getValue())
        m.v_gap = float(s1_vg.getValue())
        pname = f"Calib_{m.code}"
        save_user_profile(pname, m, float(s1_ox.getValue()), float(s1_oy.getValue()), float(s1_pl.getValue()), bool(s1_chk_brd.getState()))
        set_status(f"Saved: {pname}")

    db.add_button("s1_btn_eq", 312, 153, 78, 14, L("eq_all"), s1_eq)
    db.add_button("s1_btn_safe", 10, 173, 186, 18, L("safe_laser"), s1_safe_laser)
    db.add_button("s1_btn_test", 204, 173, 186, 18, L("test_page"), s1_test_page)

    db.add_button("s1_vt", 10, 232, 54, 16, L("al_top"), lambda _e: s1_align(va="TOP"))
    db.add_button("s1_vc", 66, 232, 60, 16, L("al_vc"), lambda _e: s1_align(va="CENTER"))
    db.add_button("s1_vb", 128, 232, 54, 16, L("al_bot"), lambda _e: s1_align(va="BOTTOM"))
    db.add_button("s1_hl", 204, 232, 56, 16, L("al_left"), lambda _e: s1_align(ha="LEFT"))
    db.add_button("s1_hc", 262, 232, 64, 16, L("al_hc"), lambda _e: s1_align(ha="CENTER"))
    db.add_button("s1_hr", 328, 232, 62, 16, L("al_right"), lambda _e: s1_align(ha="RIGHT"))

    db.add_button("s1_btn_apply", 10, 274, 186, 24, L("apply_live"), lambda _e: _s1_apply_live(), default=True)
    db.add_button("s1_btn_save", 204, 274, 186, 24, L("save_calib"), s1_save_prof)

    def refresh_margin_tab():
        d = get_doc()
        cfg = load_doc_config(d) if d else None
        if not cfg or "model" not in cfg:
            s1_info.setText(L("s1_no_doc"))
            s1_warn.setText("")
            return
        m = LabelModel.from_dict(cfg["model"])
        s1_info.setText(f"{m.name}\n{m.page_w:.1f}x{m.page_h:.1f} mm | {m.label_w:.1f}x{m.label_h:.1f} mm ({m.per_page}/pg)")
        s1_ox.setValue(cfg.get("offset_x", 0.0))
        s1_oy.setValue(cfg.get("offset_y", 0.0))
        s1_ml.setValue(m.left_margin)
        s1_mt.setValue(m.top_margin)
        s1_hg.setValue(m.h_gap)
        s1_vg.setValue(m.v_gap)
        s1_pl.setValue(cfg.get("pad_l", m.default_padding))
        s1_pr.setValue(cfg.get("pad_r", m.default_padding))
        s1_pt.setValue(cfg.get("pad_t", m.default_padding))
        s1_pb.setValue(cfg.get("pad_b", m.default_padding))
        s1_chk_brd.setState(1 if cfg.get("show_borders", False) else 0)
        warns = m.edge_clearance_warnings(cfg.get("offset_x", 0.0), cfg.get("offset_y", 0.0))
        s1_warn.setText((L("warn_prefix") + warns[0]) if warns else L("warn_safe"))

    # ========================================================================
    # STEP 3 (TAB 2): CLONE & AUTO-SEQUENCE
    # ========================================================================
    db.set_step(3)
    db.add_label("s2_info", 10, 34, 380, 14, L("s2_info"), bold=True)
    db.add_label("s2_src_l", 10, 58, 96, 12, L("src_lbl"))
    s2_src = db.add_num("s2_src", 108, 56, 48, 13, 1, 1, 5000, 1, 0)
    s2_tot_l = db.add_label("s2_tot_l", 164, 58, 180, 12, L("avail_fmt", tot=18))

    s2_modes = [L("cm_0"), L("cm_1"), L("cm_2")]
    db.add_label("s2_m_l", 10, 80, 96, 12, L("clone_mode"))
    s2_mode = db.add_combo("s2_mode", 108, 78, 282, 14, s2_modes, 0)

    db.add_label("s2_st_l", 10, 102, 96, 12, L("start_no"))
    s2_start = db.add_num("s2_start", 108, 100, 48, 13, 1, 1, 5000, 1, 0)
    db.add_label("s2_cnt_l", 168, 102, 70, 12, L("copies"))
    s2_cnt = db.add_num("s2_cnt", 240, 100, 52, 13, 18, 1, 5000, 1, 0)

    db.add_label("s2_lst_l", 10, 124, 96, 12, L("custom_list"))
    s2_list = db.add_edit("s2_list", 108, 122, 282, 14, "1-18")

    db.add_label("s2_seq_l", 10, 146, 134, 12, L("seq_start"))
    s2_seq = db.add_num("s2_seq", 146, 144, 55, 13, 1, 0, 999999, 1, 0)

    db.add_label("s2_tip", 10, 168, 380, 28, L("s2_tip"), multi=True)

    def _run_clone():
        d = get_doc()
        is_w, is_c = _is_writer_doc(d), _is_calc_doc(d)
        if not (is_w or is_c):
            msg("LibreTNX", L("s1_no_doc"), WARNINGBOX)
            return
        cfg = load_doc_config(d)
        per_page = LabelModel.from_dict(cfg["model"]).per_page if cfg and "model" in cfg else 18
        total_avail = len(get_sorted_label_frames(d)) if is_w else per_page
        src = int(s2_src.getValue())
        seq0 = int(s2_seq.getValue())

        m_idx = s2_mode.getSelectedItemPos()
        if m_idx == 0:
            targets = list(range(1, max(total_avail, per_page) + 1))
        elif m_idx == 1:
            st = int(s2_start.getValue())
            cnt = int(s2_cnt.getValue())
            targets = list(range(st, st + cnt))
        else:
            targets = parse_index_spec(s2_list.getText(), 5000 if is_w else per_page)

        if not targets:
            return
        if is_w:
            done = clone_writer_label(d, source_index=src, target_indices=targets, sequential_start=seq0)
        else:
            done = clone_calc_label(d, source_slot=src, target_slots=targets, sequential_start=seq0)
        refresh_clone_tab()
        set_status(f"#{src} -> {done} OK")

    def s2_clear_others(_e):
        d = get_doc()
        if _is_writer_doc(d):
            frames = get_sorted_label_frames(d)
            src = int(s2_src.getValue())
            idxs = [int(f.Name[len("TanexLabel_"):]) for f in frames if int(f.Name[len("TanexLabel_"):]) != src]
            cnt = clear_writer_labels(d, idxs)
            set_status(f"Cleared {cnt}")
        elif _is_calc_doc(d):
            cfg = load_doc_config(d)
            per_p = LabelModel.from_dict(cfg["model"]).per_page if cfg and "model" in cfg else 18
            src = int(s2_src.getValue())
            cnt = clear_calc_labels(d, [i for i in range(1, per_p + 1) if i != src])
            set_status(f"Cleared {cnt}")

    db.add_button("s2_q1", 10, 210, 186, 20, L("q_fill"), lambda _e: (s2_src.setValue(1), s2_mode.selectItemPos(0, True), _run_clone()))
    db.add_button("s2_q2", 204, 210, 186, 20, L("q_clear"), s2_clear_others)
    db.add_button("s2_go", 10, 246, 380, 24, L("run_clone"), lambda _e: _run_clone(), default=True)

    def refresh_clone_tab():
        d = get_doc()
        if not d:
            return
        cfg = load_doc_config(d)
        per_p = LabelModel.from_dict(cfg["model"]).per_page if cfg and "model" in cfg else 18
        if _is_writer_doc(d):
            tot = max(1, len(get_sorted_label_frames(d)))
            act = detect_active_label_index(d)
        elif _is_calc_doc(d):
            tot = per_p
            act = detect_active_calc_slot(d)
        else:
            tot, act = per_p, 1
        s2_src.setValue(act)
        s2_start.setValue(act)
        s2_cnt.setValue(max(1, tot - act + 1))
        s2_list.setText(f"1-{tot}")
        s2_tot_l.setText(L("avail_fmt", tot=tot))

    # ========================================================================
    # STEP 4 (TAB 3): QR CODE & BARCODE GENERATOR
    # ========================================================================
    db.set_step(4)
    kinds = ["QR", "CODE128", "EAN13", "CODE39"]
    kind_labels = [L("kt_0"), L("kt_1"), L("kt_2"), L("kt_3")]
    db.add_label("s3_hdr", 10, 34, 380, 12, L("s3_hdr"), bold=True)
    db.add_label("s3_kl", 10, 54, 68, 12, L("code_type"))
    s3_kind = db.add_combo("s3_kind", 80, 52, 310, 14, kind_labels, 0)

    db.add_label("s3_dl", 10, 76, 68, 12, L("code_data"))
    s3_data = db.add_edit("s3_data", 80, 74, 310, 14, "https://github.com/ta4anx/LibreTNX")

    eccs = ["L", "M", "Q", "H"]
    db.add_label("s3_el", 10, 98, 68, 12, L("qr_ecc"))
    s3_ecc = db.add_combo("s3_ecc", 80, 96, 58, 14, eccs, 1)
    s3_chk_txt = db.add_check("s3_chk_txt", 150, 98, 240, 12, L("show_hr_txt"), True)

    s3_chk_auto = db.add_check("s3_chk_auto", 10, 120, 380, 12, L("auto_fit"), True)
    db.add_label("s3_wl", 10, 140, 68, 12, L("width_mm"))
    s3_w = db.add_num("s3_w", 80, 138, 48, 13, 18.0, 4, 200, 1.0, 1)
    db.add_label("s3_hl", 142, 140, 68, 12, L("height_mm"))
    s3_h = db.add_num("s3_h", 212, 138, 48, 13, 18.0, 4, 200, 1.0, 1)

    s3_tgts = [L("tg_0"), L("tg_1"), L("tg_2")]
    db.add_label("s3_tl", 10, 162, 68, 12, L("target"))
    s3_tgt = db.add_combo("s3_tgt", 80, 160, 310, 14, s3_tgts, 0)

    db.add_label("s3_note", 10, 184, 380, 28, L("s3_note"), multi=True)

    def s3_insert(_e):
        d = get_doc()
        is_w, is_c = _is_writer_doc(d), _is_calc_doc(d)
        if not (is_w or is_c):
            msg("LibreTNX", L("s1_no_doc"), WARNINGBOX)
            return
        kind = kinds[max(0, s3_kind.getSelectedItemPos())]
        data = s3_data.getText().strip()
        ecc = eccs[max(0, s3_ecc.getSelectedItemPos())]
        show_t = bool(s3_chk_txt.getState())
        auto_fit = bool(s3_chk_auto.getState())
        w_mm = None if auto_fit else float(s3_w.getValue())
        h_mm = None if auto_fit else float(s3_h.getValue())
        tgt_mode = s3_tgt.getSelectedItemPos()

        if is_w:
            frames = get_sorted_label_frames(d)
            if not frames:
                msg("LibreTNX", L("s1_no_doc"), WARNINGBOX)
                return
            idxs = [int(f.Name[len("TanexLabel_"):]) for f in frames] if tgt_mode == 1 else [detect_active_label_index(d)]
            cnt = insert_code_into_writer_label(ctx, d, kind, data, idxs, width_mm=w_mm, height_mm=h_mm, ecc=ecc, show_text=show_t)
            set_status(f"{kind} -> {cnt}")
        else:
            sel = d.getCurrentController().getSelection()
            sheet = d.Sheets.getByIndex(0)
            addr = sel.getRangeAddress()
            cfg = load_doc_config(d)
            pad = cfg.get("pad_l", 1.5) if cfg else 1.0
            if tgt_mode == 2:
                cnt = 0
                for r in range(addr.StartRow, addr.EndRow + 1):
                    val = sheet.getCellByPosition(addr.StartColumn, r).String.strip()
                    if not val:
                        continue
                    tgt_cell = sheet.getCellByPosition(addr.StartColumn + 1, r)
                    insert_code_into_calc_cell(ctx, d, kind, val, tgt_cell, width_mm=w_mm, height_mm=h_mm, ecc=ecc, show_text=show_t, pad_mm=pad)
                    cnt += 1
                set_status(f"{kind} -> {cnt} rows")
            elif tgt_mode == 1 and cfg and "model" in cfg:
                m = LabelModel.from_dict(cfg["model"])
                from .calc_engine import _calc_cell_coords
                for slot in range(1, m.per_page + 1):
                    c, r = _calc_cell_coords(m, slot)
                    insert_code_into_calc_cell(ctx, d, kind, data, sheet.getCellByPosition(c, r), width_mm=w_mm, height_mm=h_mm, ecc=ecc, show_text=show_t, pad_mm=pad)
                set_status(f"{kind} -> {m.per_page}")
            else:
                cell = sheet.getCellByPosition(addr.StartColumn, addr.StartRow)
                insert_code_into_calc_cell(ctx, d, kind, data, cell, width_mm=w_mm, height_mm=h_mm, ecc=ecc, show_text=show_t, pad_mm=pad)
                set_status(f"{kind} OK")

    db.add_button("s3_go", 10, 244, 380, 24, L("run_barcode"), s3_insert, default=True)

    # ========================================================================
    # STEP 5 (TAB 4): CALC BATCH GENERATOR
    # ========================================================================
    db.set_step(5)
    all_mods = get_all_models()
    db.add_label("s4_h", 10, 34, 380, 12, L("s4_h"), bold=True)
    db.add_label("s4_ml", 10, 54, 66, 12, L("model"))
    s4_mod = db.add_combo("s4_mod", 78, 52, 312, 14, [m.name for m in all_mods], 0)

    db.add_label("s4_cl", 10, 76, 380, 12, L("col_map"), bold=True)
    db.add_label("s4_c1l", 10, 94, 42, 12, L("c_title"))
    s4_c1 = db.add_num("s4_c1", 54, 92, 34, 13, 1, 0, 50, 1, 0)
    db.add_label("s4_c2l", 96, 94, 48, 12, L("c_sub"))
    s4_c2 = db.add_num("s4_c2", 146, 92, 34, 13, 2, 0, 50, 1, 0)
    db.add_label("s4_c3l", 188, 94, 48, 12, L("c_code"))
    s4_c3 = db.add_num("s4_c3", 238, 92, 34, 13, 3, 0, 50, 1, 0)
    db.add_label("s4_c4l", 280, 94, 34, 12, L("c_qty"))
    s4_c4 = db.add_num("s4_c4", 316, 92, 34, 13, 4, 0, 50, 1, 0)

    s4_codes = ["QR", "CODE128", "EAN13", "CODE39", "NONE"]
    db.add_label("s4_ctl", 10, 116, 66, 12, L("code_type"))
    s4_code = db.add_combo("s4_code", 78, 114, 96, 14, s4_codes, 0)
    s4_hdr = db.add_check("s4_hdr", 188, 116, 202, 12, L("hdr_row"), True)

    db.add_label("s4_stl", 10, 140, 60, 12, L("start_no"))
    s4_st = db.add_num("s4_st", 72, 138, 38, 13, 1, 1, 500, 1, 0)
    db.add_label("s4_oxl", 118, 140, 38, 12, L("x_off"))
    s4_ox = db.add_num("s4_ox", 158, 138, 42, 13, 0.0, -30, 30, 0.2, 2)
    db.add_label("s4_oyl", 208, 140, 38, 12, L("y_off"))
    s4_oy = db.add_num("s4_oy", 248, 138, 42, 13, 0.0, -30, 30, 0.2, 2)
    db.add_label("s4_padl", 298, 140, 44, 12, L("padding"))
    s4_pad = db.add_num("s4_pad", 344, 138, 42, 13, 1.5, 0, 20, 0.2, 2)

    db.add_label("s4_a4l", 10, 162, 66, 12, L("a4_mode_lbl"))
    s4_a4mode = db.add_combo("s4_a4mode", 78, 160, 178, 14, [L("a4_modes_0"), L("a4_modes_1"), L("a4_modes_2")], 0)
    s4_brd = db.add_check("s4_brd", 264, 162, 126, 12, L("show_borders"), False)

    db.add_label("s4_note", 10, 184, 380, 28, L("s4_note"), multi=True)

    def s4_open_sample(_e):
        cdoc = create_sample_calc_data_doc(ctx)
        doc_ref["doc"] = cdoc
        set_status("Sample Calc table opened.")

    def s4_run_batch(_e):
        cdoc = _find_open_calc_doc(ctx)
        if cdoc is None:
            msg("LibreTNX", L("open_sample"), WARNINGBOX)
            return
        m = all_mods[max(0, s4_mod.getSelectedItemPos())]
        a4_idx = s4_a4mode.getSelectedItemPos()
        if a4_idx == 1:
            m = m.with_a4_carrier("CENTER")
        elif a4_idx == 2:
            m = m.with_a4_carrier("LEFT")
        ck = s4_codes[max(0, s4_code.getSelectedItemPos())]
        if ck == "NONE":
            ck = "YOK"
        wdoc, count = batch_calc_to_writer(
            ctx,
            cdoc,
            model=m,
            col_title=int(s4_c1.getValue()) - 1,
            col_subtitle=int(s4_c2.getValue()) - 1,
            col_code=int(s4_c3.getValue()) - 1,
            col_copies=int(s4_c4.getValue()) - 1,
            code_kind=ck,
            has_header=bool(s4_hdr.getState()),
            start_slot=int(s4_st.getValue()),
            offset_x=float(s4_ox.getValue()),
            offset_y=float(s4_oy.getValue()),
            padding=float(s4_pad.getValue()),
            show_borders=bool(s4_brd.getState()),
        )
        doc_ref["doc"] = wdoc
        set_status(f"Generated {count} labels.")

    db.add_button("s4_sample", 10, 232, 186, 24, L("open_sample"), s4_open_sample)
    db.add_button("s4_go", 204, 232, 186, 24, L("run_batch"), s4_run_batch, default=True)

    # ========================================================================
    # TAB SWITCHING & LAUNCH
    # ========================================================================
    def switch_tab(tid: int) -> None:
        db.show_step(tid + 1)
        for i, b in enumerate(tab_btns):
            m = b.getModel()
            fd = m.FontDescriptor
            fd.Weight = 150.0 if i == tid else 100.0
            m.FontDescriptor = fd
            m.Label = f"▸ {tab_titles[i]}" if i == tid else tab_titles[i]
        if tid == 1:
            refresh_margin_tab()
        elif tid == 2:
            refresh_clone_tab()

    if t0_state["models"]:
        s0_apply_model(t0_state["models"][0])
    switch_tab(max(0, min(4, initial_tab)))
    db.execute()

    if switch_lang_target["next"] is not None:
        show_hub_dialog(
            ctx,
            current_doc=switch_lang_target["doc"],
            initial_tab=switch_lang_target["tab"],
            lang=switch_lang_target["next"],
        )


def show_studio_dialog(ctx, current_doc=None) -> None:
    show_hub_dialog(ctx, current_doc, initial_tab=0)


def show_tolerance_dialog(ctx, doc=None) -> None:
    show_hub_dialog(ctx, doc, initial_tab=1)


def show_clone_dialog(ctx, doc=None) -> None:
    show_hub_dialog(ctx, doc, initial_tab=2)


def show_barcode_dialog(ctx, doc=None) -> None:
    show_hub_dialog(ctx, doc, initial_tab=3)


def show_calc_batch_dialog(ctx, calc_doc=None) -> None:
    show_hub_dialog(ctx, calc_doc, initial_tab=4)

# ==========================================================================
# MODULE: main.py
# ==========================================================================
"""LibreOffice Python Macro entry points and .oxt UNO JobExecutor component for LibreTNX."""

import uno
import unohelper
from com.sun.star.task import XJobExecutor



def _get_ctx_and_doc():
    ctx = uno.getComponentContext()
    smgr = ctx.ServiceManager
    desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    doc = desktop.getCurrentComponent()
    return ctx, doc


def _toggle_doc_borders(ctx, doc):
    cfg = load_doc_config(doc) if doc else None
    if not cfg or "model" not in cfg:
        show_hub_dialog(ctx, doc, initial_tab=1)
        return
    m = LabelModel.from_dict(cfg["model"])
    new_brd = not bool(cfg.get("show_borders", False))
    ox = float(cfg.get("offset_x", 0.0))
    oy = float(cfg.get("offset_y", 0.0))
    pl = float(cfg.get("pad_l", m.default_padding))
    pr = float(cfg.get("pad_r", m.default_padding))
    pt = float(cfg.get("pad_t", m.default_padding))
    pb = float(cfg.get("pad_b", m.default_padding))
    if doc.supportsService("com.sun.star.text.TextDocument"):
        update_writer_tolerance(doc, ox, oy, pl, pr, pt, pb, new_brd)
    elif doc.supportsService("com.sun.star.sheet.SpreadsheetDocument"):
        update_calc_tolerance(doc, ox, oy, pl, pr, pt, pb, new_brd)


def LibreTNX_Studio(*args):
    """Opens the LibreTNX Hub on the Templates tab."""
    ctx, doc = _get_ctx_and_doc()
    show_studio_dialog(ctx, doc)


def LibreTNX_Margin_Tool(*args):
    """Opens the LibreTNX Margin / Tolerance / Gap calibration tab."""
    ctx, doc = _get_ctx_and_doc()
    show_tolerance_dialog(ctx, doc)


def LibreTNX_Clone(*args):
    """Opens the LibreTNX Label Cloning & Auto-Numbering tab."""
    ctx, doc = _get_ctx_and_doc()
    show_clone_dialog(ctx, doc)


def LibreTNX_QR_Barcode(*args):
    """Opens the LibreTNX Vector QR Code & Barcode Generator tab."""
    ctx, doc = _get_ctx_and_doc()
    show_barcode_dialog(ctx, doc)


def LibreTNX_Calc_Batch(*args):
    """Opens the LibreTNX Calc-to-Writer Batch Label Generator tab."""
    ctx, doc = _get_ctx_and_doc()
    show_calc_batch_dialog(ctx, doc)


def LibreTNX_Toggle_Borders(*args):
    """Toggles cut guide borders in the active document."""
    ctx, doc = _get_ctx_and_doc()
    _toggle_doc_borders(ctx, doc)


g_exportedScripts = (
    LibreTNX_Studio,
    LibreTNX_Margin_Tool,
    LibreTNX_Toggle_Borders,
    LibreTNX_Clone,
    LibreTNX_QR_Barcode,
    LibreTNX_Calc_Batch,
)


