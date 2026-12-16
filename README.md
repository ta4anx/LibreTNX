# LibreTNX

**LibreTNX** is a bilingual (**English / Turkish**) **LibreOffice Writer & Calc** extension and template suite built for **Tanex A6/Pocket (OFC series)** and **Tanex A4 Laser (TW series)** sticker sheets — featuring laser printer feed tolerance calibration, inter-label gap & margin tuning, A4 carrier mode for small A6 sheets, one-click label cloning with auto-numbering, zero-dependency vector SVG QR/barcode generation, and batch label generation from Calc spreadsheets.

> [Türkçe Dokümantasyon için tıklayın (README.tr.md)](README.tr.md)

---

## Key Features

1. **5-Tab Unified Control Hub (`LibreTNX` Menu & Icon Toolbar)**
   * Works seamlessly in both **LibreOffice Writer** and **LibreOffice Calc**.
   * Auto-detects LibreOffice UI language (`EN` / `TR`) with a live **`EN / TR`** language toggle button.

2. **Laser Printer Margin, Offset & Gap Calibration (`2. Margin / Offset`)**
   * **Live Nudge Controls (`▲ ▼ ◄ ►`):** Shift the entire label grid in `0.1 / 0.2 / 0.5 / 1.0 mm` steps without closing the dialog.
   * **Outer Margins & Inter-Label Gaps:** Fine-tune `Left Ext`, `Top Ext`, `Col Gap (X)`, and `Row Gap (Y)` live on open documents (essential for pocket sticker sheets such as `OFC-116` where row spacing is `3.1 mm`).
   * **Safe Inner Padding & Laser Margin Guard (`>= 4.5 mm`):** Keeps text, QR codes, and barcodes clear of die-cut edges and unprintable laser printer zones.
   * **A4 Carrier Mode (`Bypass Tray`):** Embeds small ISO A6 (`105 × 148 mm`) sheets onto a standard **A4 Portrait (`210 × 297 mm`)** page (`Top Center` or `Top Left`) so laser printer drivers that refuse or auto-rotate A6 sheets always print upright.
   * **Plain-Paper Calibration Test Sheet:** Generates centered `+ #No +` and `(X, Y)` markers to verify alignment against light before printing on sticker sheets.
   * **Saved Printer Profiles:** Persist custom dimensions, offsets, and padding in JSON (`libretnx_profiles.json`).

3. **One-Click Label Cloning & Auto-Numbering (`3. Clone`)**
   * Duplicates formatted text, fonts, colors, alignment, and embedded vector QR/barcode graphics across the entire sheet, from any start slot (great for partially used sheets), or across auto-created extra pages.
   * Supports `{NO}` and `{NO:001}` placeholders for sequential numbering (`001, 002, 003...`).

4. **Zero-Dependency Vector SVG QR Code & Barcode Generator (`4. QR & Barcode`)**
   * **QR Code** (ISO/IEC 18004, UTF-8 support, ECC levels `L / M / Q / H`)
   * **Code 128** (Auto Set B/C switching)
   * **EAN-13** (Auto-computes 13th check digit if 12 digits are entered)
   * **Code 39**
   * Embedded as crisp vector **SVG** (no external Python packages required).
   * In Calc, supports batch-generating codes from a selected column into the adjacent column.

5. **Calc-to-Writer Batch Printing (`5. Calc Batch`)**
   * Reads `Title | Subtitle | QR/Barcode Data | Qty` columns from an open Calc spreadsheet and generates a multi-page Writer label document repeating each item by its quantity (with optional `Start #` for partially used sheets).

---

## Supported Tanex Label Catalog

### A6 / Pocket Series (ISO `105 × 148 mm` & A4 Carrier Compatible)
| Model | Label Size (W × H) | Layout | Sheet Total | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **OFC-116** | `32.0 × 22.0 mm` | `3 × 6` | 18 | Photo-calibrated (`left: 4.3, top: 0.4, h_gap: 1.9, v_gap: 3.1 mm`) |
| **OFC-104 / OFV-104** | `8.0 × 12.0 mm` | `10 × 11` | 110 | Micro office/inventory labels |
| **OFC-106** | `12.0 × 17.0 mm` | `7 × 8` | 56 | Small price/office labels |
| **OFC-110** | `22.0 × 16.0 mm` | `4 × 8` | 32 | Compact product/barcode labels |
| **OFC-118** | `50.0 × 23.0 mm` | `2 × 6` | 12 | Wide shelf/file labels |
| **OFC-120** | `52.0 × 34.0 mm` | `2 × 4` | 8 | Medium utility labels |
| **A6-TEK** | `105.0 × 148.0 mm` | `1 × 1` | 1 | Full A6 shipping/parcel label |
| **A6-4LU** | `52.5 × 74.0 mm` | `2 × 2` | 4 | Quartered A6 labels |

### A4 Laser Series (`210 × 297 mm`)
| Model | Label Size (W × H) | Layout | Sheet Total | Equivalent |
| :--- | :--- | :--- | :--- | :--- |
| **TW-2000** | `210.0 × 297.0 mm` | `1 × 1` | 1 | Full A4 sheet |
| **TW-2001** | `199.6 × 289.1 mm` | `1 × 1` | 1 | Avery L7167 |
| **TW-2002** | `199.6 × 143.5 mm` | `1 × 2` | 2 | Avery L7168 |
| **TW-2003** | `210.0 × 99.0 mm` | `1 × 3` | 3 | Spine / carton |
| **TW-2204** | `105.0 × 148.5 mm` | `2 × 2` | 4 | 4× A6 logistics on A4 |
| **TW-2004** | `99.1 × 139.0 mm` | `2 × 2` | 4 | Avery L7169 |
| **TW-2006** | `99.1 × 93.1 mm` | `2 × 3` | 6 | Avery L7166 |
| **TW-2106** | `70.0 × 148.5 mm` | `3 × 2` | 6 | Tall logistics strip |
| **TW-2008** | `99.1 × 67.7 mm` | `2 × 4` | 8 | Avery L7165 |
| **TW-2010** | `99.1 × 57.0 mm` | `2 × 5` | 10 | Avery L7173 |
| **TW-2012** | `63.5 × 72.0 mm` | `3 × 4` | 12 | Portrait product |
| **TW-2014** | `99.1 × 38.1 mm` | `2 × 7` | 14 | Avery L7163 |
| **TW-2016** | `99.1 × 33.9 mm` | `2 × 8` | 16 | Avery L7162 |
| **TW-2021** | `63.5 × 38.1 mm` | `3 × 7` | 21 | Avery L7160 |
| **TW-2024** | `64.0 × 33.9 mm` | `3 × 8` | 24 | Avery L7159 |
| **TW-2037** | `70.0 × 37.1 mm` | `3 × 8` | 24 | Edge-to-edge |
| **TW-2027** | `70.0 × 32.1 mm` | `3 × 9` | 27 | Narrow shelf/barcode |
| **TW-2040** | `52.5 × 29.7 mm` | `4 × 10` | 40 | Edge-to-edge |
| **TW-2044** | `48.5 × 25.4 mm` | `4 × 11` | 44 | Inventory/barcode |
| **TW-2065** | `38.1 × 21.2 mm` | `5 × 13` | 65 | Avery L7651 |

---

## Installation

### Method 1: LibreOffice Extension (`.oxt`) — *Recommended*
1. Open LibreOffice Writer or Calc.
2. Go to **Tools → Extension Manager** (`Ctrl+Alt+E`).
3. Click **Add...**, select `LibreTNX.oxt`, and confirm installation.
4. Restart LibreOffice. The **LibreTNX** menu and icon toolbar will appear in both Writer and Calc.

CLI alternative:
```bash
unopkg add --force LibreTNX.oxt
```

### Method 2: Standalone Python Macro (`LibreTNX.py`)
1. Copy `macros/python/LibreTNX.py` to your LibreOffice user Python scripts directory:
   * **Linux:** `~/.config/libreoffice/4/user/Scripts/python/LibreTNX.py`
   * **Windows:** `%APPDATA%\LibreOffice\4\user\Scripts\python\LibreTNX.py`
2. Run via **Tools → Macros → Run Macro... → My Macros → LibreTNX**.

### Method 3: Ready-to-Use Templates (`.ott` / `.ots`)
Open any template directly from `templates/writer/` or `templates/calc/` (including `Tanex_OFC-116_A4_Center_Carrier.ott` and `Tanex_Toplu_Veri_Sablonu.ots`).

---

## Printing Tips
* Always keep print scaling at **100% (Actual Size)** — disable *Fit to Page*.
* If your laser printer rotates A6 sheets sideways or rejects `105 × 148 mm`, select **A4 Carrier — Top Center (Bypass Tray)** in Tab 1 (or open `Tanex_OFC-116_A4_Center_Carrier.ott`), keep your printer driver on **A4 Portrait**, and center the A6 label sheet in the manual feed tray.

---

## Building & Testing from Source
Requires LibreOffice 7.0+ (tested on LibreOffice 26.2) with `python3-uno` and `python3-cairo`:
```bash
python3 src/build.py
python3 tests/test_libretnx_suite.py
```

## License
[GNU General Public License v3.0](LICENSE)
