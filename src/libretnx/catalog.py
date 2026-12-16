# -*- coding: utf-8 -*-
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
