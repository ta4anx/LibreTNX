# -*- coding: utf-8 -*-
"""Builds LibreTNX.oxt, standalone LibreTNX.py macro, icons, and Writer/Calc templates."""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_PKG = os.path.join(ROOT, "src", "libretnx")
OXT_META = os.path.join(ROOT, "src", "oxt_meta")
ICONS_DIR = os.path.join(OXT_META, "icons")

sys.path.insert(0, os.path.join(ROOT, "src"))


def build_icons() -> None:
    """Generates crisp 16x16 and 26x26 PNG toolbar/menu icons using Cairo."""
    import cairo

    os.makedirs(ICONS_DIR, exist_ok=True)
    names = ("studio", "margin", "borders", "clone", "barcode", "batch")

    for name in names:
        for size in (16, 26):
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
            cr = cairo.Context(surf)
            s = size / 26.0
            cr.scale(s, s)

            cr.set_line_width(1.6)
            if name == "studio":
                cr.set_source_rgb(0.12, 0.38, 0.72)
                for r in range(2):
                    for c in range(2):
                        cr.rectangle(3 + c * 11, 3 + r * 11, 9, 9)
                cr.fill()
            elif name == "margin":
                cr.set_source_rgb(0.20, 0.25, 0.33)
                cr.rectangle(2, 2, 22, 22)
                cr.stroke()
                cr.set_source_rgb(0.88, 0.42, 0.08)
                cr.set_dash([2.2, 1.5])
                cr.rectangle(6, 6, 14, 14)
                cr.stroke()
                cr.set_dash([])
                cr.set_source_rgb(0.10, 0.45, 0.80)
                cr.move_to(13, 8); cr.line_to(13, 18)
                cr.move_to(8, 13); cr.line_to(18, 13)
                cr.stroke()
            elif name == "borders":
                cr.set_source_rgb(0.25, 0.30, 0.38)
                cr.set_dash([3.0, 2.0])
                cr.set_line_width(2.0)
                cr.rectangle(3, 3, 20, 20)
                cr.stroke()
                cr.set_dash([])
                cr.set_source_rgb(0.15, 0.55, 0.30)
                cr.move_to(8, 13); cr.line_to(12, 17); cr.line_to(18, 9)
                cr.stroke()
            elif name == "clone":
                cr.set_source_rgb(0.45, 0.52, 0.62)
                cr.rectangle(3, 3, 14, 14)
                cr.stroke()
                cr.set_source_rgb(0.12, 0.45, 0.78)
                cr.rectangle(9, 9, 14, 14)
                cr.fill()
                cr.set_source_rgb(1, 1, 1)
                cr.move_to(13, 16); cr.line_to(19, 16)
                cr.move_to(16, 13); cr.line_to(16, 19)
                cr.stroke()
            elif name == "barcode":
                cr.set_source_rgb(0.10, 0.10, 0.12)
                cr.rectangle(3, 3, 8, 8); cr.fill()
                cr.rectangle(15, 3, 8, 8); cr.fill()
                cr.rectangle(3, 15, 8, 8); cr.fill()
                cr.rectangle(15, 15, 3, 8); cr.fill()
                cr.rectangle(20, 15, 3, 8); cr.fill()
                cr.set_source_rgb(1, 1, 1)
                cr.rectangle(5, 5, 4, 4); cr.fill()
                cr.rectangle(17, 5, 4, 4); cr.fill()
                cr.rectangle(5, 17, 4, 4); cr.fill()
            elif name == "batch":
                cr.set_source_rgb(0.13, 0.55, 0.27)
                cr.rectangle(2, 4, 10, 18); cr.fill()
                cr.set_source_rgb(0.12, 0.38, 0.72)
                cr.rectangle(15, 4, 9, 8); cr.fill()
                cr.rectangle(15, 14, 9, 8); cr.fill()

            surf.write_to_png(os.path.join(ICONS_DIR, f"{name}_{size}.png"))
    print(f"[OK] Built {len(names) * 2} extension icons in {ICONS_DIR}")


def build_oxt() -> str:
    build_icons()
    out_oxt = os.path.join(ROOT, "LibreTNX.oxt")
    with zipfile.ZipFile(out_oxt, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fn in ("description.xml", "Addons.xcu", "libretnx_component.py"):
            zf.write(os.path.join(OXT_META, fn), fn)
        zf.write(os.path.join(OXT_META, "META-INF", "manifest.xml"), "META-INF/manifest.xml")
        for fn in sorted(os.listdir(ICONS_DIR)):
            if fn.endswith(".png"):
                zf.write(os.path.join(ICONS_DIR, fn), f"icons/{fn}")
        for fn in sorted(os.listdir(SRC_PKG)):
            if fn.endswith(".py"):
                zf.write(os.path.join(SRC_PKG, fn), f"pythonpath/libretnx/{fn}")
    print(f"[OK] Built extension: {out_oxt}")
    return out_oxt


def _strip_relative_imports(code: str) -> str:
    code = re.sub(r"^from \.[a-zA-Z0-9_]+ import \([\s\S]*?\)\n", "", code, flags=re.MULTILINE)
    code = re.sub(r"^from \.[a-zA-Z0-9_]+ import .*\n", "", code, flags=re.MULTILINE)
    return code


def build_standalone_macro() -> str:
    out_dir = os.path.join(ROOT, "macros", "python")
    os.makedirs(out_dir, exist_ok=True)
    out_py = os.path.join(out_dir, "LibreTNX.py")

    order = ["i18n.py", "catalog.py", "barcode_qr.py", "writer_engine.py", "calc_engine.py", "ui_dialogs.py", "main.py"]
    parts = [
        "# -*- coding: utf-8 -*-\n",
        '"""LibreTNX — Standalone Single-File LibreOffice Writer & Calc Python Macro."""\n\n',
    ]
    for mod in order:
        with open(os.path.join(SRC_PKG, mod), "r", encoding="utf-8") as f:
            raw = f.read()
        raw = re.sub(r"^# -\*- coding: utf-8 -\*-\s*\n", "", raw)
        cleaned = _strip_relative_imports(raw)
        if mod == "main.py":
            cleaned = cleaned.split("class LibreTNXDispatcher")[0]
        parts.append(f"\n# {'=' * 74}\n# MODULE: {mod}\n# {'=' * 74}\n")
        parts.append(cleaned)

    with open(out_py, "w", encoding="utf-8") as f:
        f.write("".join(parts))

    with open(out_py, "r", encoding="utf-8") as f:
        compile(f.read(), out_py, "exec")
    print(f"[OK] Built standalone macro: {out_py}")
    return out_py


def build_templates() -> None:
    import uno
    from libretnx.catalog import get_model_by_code

    w_dir = os.path.join(ROOT, "templates", "writer")
    c_dir = os.path.join(ROOT, "templates", "calc")
    os.makedirs(w_dir, exist_ok=True)
    os.makedirs(c_dir, exist_ok=True)

    lo_home = tempfile.mkdtemp(prefix="lo_build_")
    proc = subprocess.Popen(
        [
            "libreoffice",
            "--headless",
            "--norestore",
            "--nodefault",
            "--nolockcheck",
            "--accept=socket,host=localhost,port=2098;urp;",
        ],
        env={**os.environ, "HOME": lo_home},
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        local_ctx = uno.getComponentContext()
        resolver = local_ctx.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local_ctx)
        ctx = None
        for _ in range(40):
            try:
                ctx = resolver.resolve("uno:socket,host=localhost,port=2098;urp;StarOffice.ComponentContext")
                break
            except Exception:
                time.sleep(0.25)
        if ctx is None:
            raise RuntimeError("Failed to start headless LibreOffice.")

        from libretnx.writer_engine import create_label_document
        from libretnx.calc_engine import create_calc_label_sheet, create_sample_calc_data_doc

        def save_as(doc, path: str, filter_name: str):
            pv = uno.createUnoStruct("com.sun.star.beans.PropertyValue")
            pv.Name = "FilterName"
            pv.Value = filter_name
            pv_ow = uno.createUnoStruct("com.sun.star.beans.PropertyValue")
            pv_ow.Name = "Overwrite"
            pv_ow.Value = True
            doc.storeToURL(uno.systemPathToFileUrl(path), (pv, pv_ow))

        writer_specs = [
            ("OFC-116", "CENTER", "Tanex_OFC-116_A4_Center_Carrier.ott"),
            ("OFC-116", None, "Tanex_OFC-116_32x22_18li_A6.ott"),
            ("OFC-104", None, "Tanex_OFC-104_OFV-104_8x12_110lu_A6.ott"),
            ("OFC-106", None, "Tanex_OFC-106_12x17_56li_A6.ott"),
            ("OFC-110", None, "Tanex_OFC-110_22x16_32li_A6.ott"),
            ("OFC-118", None, "Tanex_OFC-118_50x23_12li_A6.ott"),
            ("OFC-120", None, "Tanex_OFC-120_52x34_8li_A6.ott"),
            ("A6-TEK",  None, "Tanex_A6-Tekli_105x148_Kargo.ott"),
            ("A6-4LU",  None, "Tanex_A6-4lu_52x74.ott"),
            ("TW-2204", None, "Tanex_TW-2204_105x148.5_4lu_A6_on_A4.ott"),
            ("TW-2004", None, "Tanex_TW-2004_99.1x139_4lu_A4.ott"),
            ("TW-2008", None, "Tanex_TW-2008_99.1x67.7_8li_A4.ott"),
            ("TW-2010", None, "Tanex_TW-2010_99.1x57_10lu_A4.ott"),
            ("TW-2014", None, "Tanex_TW-2014_99.1x38.1_14lu_A4.ott"),
            ("TW-2021", None, "Tanex_TW-2021_63.5x38.1_21li_A4.ott"),
            ("TW-2024", None, "Tanex_TW-2024_64x33.9_24lu_A4.ott"),
            ("TW-2040", None, "Tanex_TW-2040_52.5x29.7_40li_A4.ott"),
            ("TW-2065", None, "Tanex_TW-2065_38.1x21.2_65li_A4.ott"),
        ]

        for code, carrier, fname in writer_specs:
            m = get_model_by_code(code)
            if carrier:
                m = m.with_a4_carrier(carrier)
            doc = create_label_document(ctx, m, show_borders=True)
            save_as(doc, os.path.join(w_dir, fname), "writer8_template")
            doc.close(True)

        calc_grid_specs = [
            ("OFC-116", "CENTER", "Tanex_OFC-116_A4_Center_Carrier.ots"),
            ("OFC-116", None, "Tanex_OFC-116_Izgara.ots"),
            ("OFC-104", None, "Tanex_OFC-104_OFV-104_Izgara.ots"),
            ("TW-2021", None, "Tanex_TW-2021_Izgara.ots"),
            ("TW-2204", None, "Tanex_TW-2204_4xA6_Izgara.ots"),
            ("TW-2014", None, "Tanex_TW-2014_Izgara.ots"),
            ("TW-2065", None, "Tanex_TW-2065_Izgara.ots"),
        ]
        for code, carrier, fname in calc_grid_specs:
            m = get_model_by_code(code)
            if carrier:
                m = m.with_a4_carrier(carrier)
            doc = create_calc_label_sheet(ctx, m, show_borders=True)
            save_as(doc, os.path.join(c_dir, fname), "calc8_template")
            doc.close(True)

        batch_doc = create_sample_calc_data_doc(ctx)
        save_as(batch_doc, os.path.join(c_dir, "Tanex_Toplu_Veri_Sablonu.ots"), "calc8_template")
        batch_doc.close(True)
        print(f"[OK] Built {len(writer_specs)} Writer (.ott) and {len(calc_grid_specs) + 1} Calc (.ots) templates.")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        shutil.rmtree(lo_home, ignore_errors=True)


if __name__ == "__main__":
    build_oxt()
    build_standalone_macro()
    build_templates()
