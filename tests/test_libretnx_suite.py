# -*- coding: utf-8 -*-
"""Comprehensive unit and headless LibreOffice UNO integration tests for LibreTNX."""

import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from libretnx.barcode_qr import (
    compute_ean13_check_digit,
    encode_code128_values,
    generate_code128_svg,
    generate_code39_svg,
    generate_code_svg,
    generate_ean13_svg,
    generate_qr_matrix,
    generate_qr_svg,
)
from libretnx.catalog import (
    BUILTIN_MODELS,
    delete_user_profile,
    get_all_models,
    get_model_by_code,
    load_user_profiles,
    save_user_profile,
)


class TestCatalog(unittest.TestCase):
    def test_builtin_models_geometry_and_iso_a6(self):
        self.assertGreaterEqual(len(BUILTIN_MODELS), 20)
        for m in BUILTIN_MODELS:
            self.assertGreater(m.page_w, 0)
            self.assertGreater(m.page_h, 0)
            self.assertGreater(m.label_w, 0)
            self.assertGreater(m.label_h, 0)
            self.assertGreaterEqual(m.cols, 1)
            self.assertGreaterEqual(m.rows, 1)
            # All A6 sheets must match standard ISO A6 (105x148 mm) to avoid printer auto-rotation
            if m.category == "A6":
                self.assertEqual(m.page_w, 105.0, f"{m.code} page_w != 105.0")
                self.assertEqual(m.page_h, 148.0, f"{m.code} page_h != 148.0")
            last_x, last_y, lw, lh = m.label_rect(m.per_page - 1)
            self.assertLessEqual(last_x + lw, m.page_w + 0.5, f"{m.code} width exceeds page")
            self.assertLessEqual(last_y + lh, m.page_h + 0.5, f"{m.code} height exceeds page")

    def test_a4_carrier_and_alias(self):
        ofc116 = get_model_by_code("OFC-116")
        self.assertIsNotNone(ofc116)
        self.assertEqual(ofc116.per_page, 18)
        centered = ofc116.with_a4_carrier("CENTER")
        self.assertEqual(centered.page_w, 210.0)
        self.assertEqual(centered.page_h, 297.0)
        self.assertAlmostEqual(centered.left_margin, ofc116.left_margin + 52.5, places=2)

        ofv104 = get_model_by_code("OFV-104")
        ofc104 = get_model_by_code("OFC-104")
        self.assertIsNotNone(ofv104)
        self.assertEqual(ofv104.code, ofc104.code)
        self.assertEqual(ofc104.per_page, 110)

    def test_profile_persistence(self):
        tmp = tempfile.mkdtemp()
        try:
            pfile = os.path.join(tmp, "profiles.json")
            m = get_model_by_code("OFC-116")
            save_user_profile("TestLaser", m, offset_x=1.25, offset_y=-0.75, padding=2.0, show_borders=True, path=pfile)
            loaded = load_user_profiles(pfile)
            self.assertIn("TestLaser", loaded)
            self.assertAlmostEqual(loaded["TestLaser"]["offset_x"], 1.25)
            self.assertTrue(delete_user_profile("TestLaser", pfile))
            self.assertNotIn("TestLaser", load_user_profiles(pfile))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TestBarcodeQR(unittest.TestCase):
    def test_qr_matrix_finder_and_utf8(self):
        for ecc in ("L", "M", "Q", "H"):
            mat = generate_qr_matrix("LibreTNX OFC-116 Türkçe: ğüşiöçĞÜŞİÖÇ", ecc=ecc)
            n = len(mat)
            self.assertGreaterEqual(n, 21)
            for dr in range(2, 5):
                for dc in range(2, 5):
                    self.assertEqual(mat[dr][dc], 1)
                    self.assertEqual(mat[dr][n - 7 + dc], 1)
                    self.assertEqual(mat[n - 7 + dr][dc], 1)
        svg = generate_qr_svg("https://github.com/ta4anx/LibreTNX", ecc="M")
        self.assertTrue(ET.fromstring(svg).tag.endswith("svg"))

    def test_code128_ean13_code39(self):
        vals = encode_code128_values("ABC-12345678")
        self.assertEqual(vals[0], 104)
        self.assertEqual(vals[-1], 106)
        ET.fromstring(generate_code128_svg("TNX-2026-0099", show_text=True))
        chk = compute_ean13_check_digit("869000000001")
        ET.fromstring(generate_ean13_svg("869000000001"))
        with self.assertRaises(ValueError):
            generate_ean13_svg("869000000001" + str((int(chk) + 1) % 10))
        ET.fromstring(generate_code39_svg("OFC-116"))
        ET.fromstring(generate_code_svg("QR", "TEST"))


class TestLibreOfficeUNOIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import uno

        cls.uno = uno
        cls.lo_home = tempfile.mkdtemp(prefix="lo_test_ltnx_")
        cls.proc = subprocess.Popen(
            [
                "libreoffice",
                "--headless",
                "--norestore",
                "--nodefault",
                "--nolockcheck",
                "--accept=socket,host=localhost,port=2099;urp;",
            ],
            env={**os.environ, "HOME": cls.lo_home},
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        local_ctx = uno.getComponentContext()
        resolver = local_ctx.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local_ctx)
        cls.ctx = None
        for _ in range(40):
            try:
                cls.ctx = resolver.resolve("uno:socket,host=localhost,port=2099;urp;StarOffice.ComponentContext")
                break
            except Exception:
                time.sleep(0.25)
        if cls.ctx is None:
            raise RuntimeError("Failed to start headless LibreOffice.")

    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate()
        try:
            cls.proc.wait(timeout=5)
        except Exception:
            cls.proc.kill()
        shutil.rmtree(cls.lo_home, ignore_errors=True)

    def test_writer_orientation_tolerance_qr_clone_multipage(self):
        from libretnx.writer_engine import (
            apply_writer_safe_laser_margins,
            clear_writer_labels,
            clone_writer_label,
            create_label_document,
            get_sorted_label_frames,
            insert_code_into_writer_label,
            set_writer_label_alignment,
            update_writer_tolerance,
        )

        # Verify portrait orientation is enforced even if doc PageStyle started out Landscape
        smgr = self.ctx.ServiceManager
        desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", self.ctx)
        pre_doc = desktop.loadComponentFromURL("private:factory/swriter", "_blank", 0, ())
        ps = pre_doc.StyleFamilies.getByName("PageStyles").getByName("Standard")
        ps.IsLandscape = True
        ps.Width = 29700
        ps.Height = 21000

        m = get_model_by_code("OFC-116")
        doc = create_label_document(
            self.ctx, m, offset_x=0.0, offset_y=0.0, pad_l=1.5, pad_r=1.5, pad_t=1.5, pad_b=1.5,
            show_borders=True, existing_doc=pre_doc,
        )
        try:
            self.assertFalse(ps.IsLandscape)
            self.assertAlmostEqual(ps.Width, 10500, delta=10)
            self.assertAlmostEqual(ps.Height, 14800, delta=10)

            frames = get_sorted_label_frames(doc)
            self.assertEqual(len(frames), 18)
            f1 = frames[0]
            self.assertAlmostEqual(f1.Width, 3200, delta=2)
            self.assertAlmostEqual(f1.Height, 2200, delta=2)
            self.assertAlmostEqual(f1.HoriOrientPosition, 430, delta=2)
            self.assertAlmostEqual(f1.VertOrientPosition, 40, delta=2)
            f18 = frames[17]
            self.assertAlmostEqual(f18.HoriOrientPosition, 7210, delta=2)
            self.assertAlmostEqual(f18.VertOrientPosition, 12590, delta=2)

            update_writer_tolerance(
                doc, offset_x=1.5, offset_y=-0.8, pad_l=2.2, pad_r=2.2, pad_t=2.0, pad_b=2.0,
                show_borders=False, left_margin=4.3, top_margin=0.4, h_gap=1.9, v_gap=3.1,
            )
            frames = get_sorted_label_frames(doc)
            self.assertAlmostEqual(frames[0].HoriOrientPosition, 580, delta=2)
            self.assertAlmostEqual(frames[0].VertOrientPosition, -40, delta=3)

            ft = frames[0].getText()
            ft.insertString(ft.createTextCursor(), "Item #{NO:001}", False)
            cnt = insert_code_into_writer_label(self.ctx, doc, "QR", "https://github.com/ta4anx/LibreTNX", [1])
            self.assertEqual(cnt, 1)
            self.assertEqual(doc.GraphicObjects.getCount(), 1)

            cloned = clone_writer_label(doc, source_index=1, target_indices=list(range(2, 23)), sequential_start=2)
            self.assertEqual(cloned, 21)
            frames_after = get_sorted_label_frames(doc)
            self.assertEqual(len(frames_after), 36)
            self.assertIn("Item #002", frames_after[1].getText().getString())
            self.assertIn("Item #022", frames_after[21].getText().getString())

            apply_writer_safe_laser_margins(doc, min_edge_mm=4.5, base_pad_mm=1.5)
            set_writer_label_alignment(doc, vert_align="CENTER", horiz_align="CENTER")
            self.assertEqual(clear_writer_labels(doc, [22]), 1)
            self.assertEqual(frames_after[21].getText().getString(), "")
        finally:
            doc.close(True)

    def test_calc_grid_and_batch_to_writer(self):
        from libretnx.calc_engine import (
            apply_calc_safe_laser_margins,
            batch_calc_to_writer,
            clear_calc_labels,
            clone_calc_label,
            create_calc_label_sheet,
            insert_code_into_calc_cell,
            set_calc_label_alignment,
            update_calc_tolerance,
        )
        from libretnx.writer_engine import get_sorted_label_frames

        m = get_model_by_code("TW-2021")
        calc = create_calc_label_sheet(self.ctx, m, offset_x=1.0, offset_y=0.5, pad_l=2.0, pad_r=2.0, pad_t=2.0, pad_b=2.0, show_borders=True)
        try:
            sheet = calc.Sheets.getByIndex(0)
            pstyle = calc.StyleFamilies.getByName("PageStyles").getByName(sheet.PageStyle)
            self.assertFalse(pstyle.IsLandscape)
            self.assertEqual(pstyle.PageScale, 100)
            update_calc_tolerance(calc, offset_x=-0.5, offset_y=1.0, pad_l=2.5, pad_r=2.5, pad_t=2.5, pad_b=2.5, show_borders=False)
            c0 = sheet.getCellByPosition(0, 0)
            c0.String = "SKU #{NO}"
            insert_code_into_calc_cell(self.ctx, calc, "CODE128", "TNX-2021", c0)
            clone_calc_label(calc, source_slot=1, target_slots=[2, 3, 4], sequential_start=2)
            self.assertEqual(sheet.getDrawPage().getCount(), 4)
            apply_calc_safe_laser_margins(calc)
            set_calc_label_alignment(calc, vert_align="CENTER", horiz_align="CENTER")
            clear_calc_labels(calc, [4])
            self.assertEqual(sheet.getDrawPage().getCount(), 3)
        finally:
            calc.close(True)

        smgr = self.ctx.ServiceManager
        desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", self.ctx)
        data_calc = desktop.loadComponentFromURL("private:factory/scalc", "_blank", 0, ())
        try:
            sh = data_calc.Sheets.getByIndex(0)
            rows = [
                ["Product", "Price", "Barcode", "Qty"],
                ["Pen", "$2", "869000000001", 2],
                ["Notebook", "$5", "869000000002", 3],
            ]
            for r_i, row in enumerate(rows):
                for c_i, v in enumerate(row):
                    cell = sh.getCellByPosition(c_i, r_i)
                    if isinstance(v, int):
                        cell.Value = v
                    else:
                        cell.String = v
            w_doc, total_cnt = batch_calc_to_writer(
                self.ctx, data_calc, model=get_model_by_code("OFC-116").with_a4_carrier("CENTER"),
                code_kind="EAN13", has_header=True, start_slot=4,
            )
            try:
                self.assertEqual(total_cnt, 5)
                frames = get_sorted_label_frames(w_doc)
                self.assertAlmostEqual(frames[0].HoriOrientPosition, 5680, delta=5)  # 4.3 + 52.5 = 56.8 mm
                self.assertIn("Pen", frames[3].getText().getString())
                self.assertEqual(w_doc.GraphicObjects.getCount(), 5)
            finally:
                w_doc.close(True)
        finally:
            data_calc.close(True)

    def test_ui_bilingual_steps_no_overlap(self):
        from libretnx import ui_dialogs
        from libretnx.writer_engine import create_label_document

        m = get_model_by_code("OFC-116")
        doc = create_label_document(self.ctx, m, show_borders=True)
        orig_exec = ui_dialogs.DialogBuilder.execute

        def fake_exec(builder_self):
            names = builder_self.model.getElementNames()
            controls = [builder_self.model.getByName(n) for n in names]
            for step in range(1, 6):
                vis = [c for c in controls if c.Step in (0, step) and not c.Name.endswith("_sep")]
                for i in range(len(vis)):
                    for j in range(i + 1, len(vis)):
                        a, b = vis[i], vis[j]
                        ox = min(a.PositionX + a.Width, b.PositionX + b.Width) - max(a.PositionX, b.PositionX)
                        oy = min(a.PositionY + a.Height, b.PositionY + b.Height) - max(a.PositionY, b.PositionY)
                        if ox > 0 and oy > 0:
                            self.fail(f"Step {step} overlap: {a.Name} vs {b.Name}")
            tk = builder_self.smgr.createInstanceWithContext("com.sun.star.awt.Toolkit", builder_self.ctx)
            desktop = builder_self.smgr.createInstanceWithContext("com.sun.star.frame.Desktop", builder_self.ctx)
            parent = desktop.getCurrentFrame().getContainerWindow()
            builder_self.dialog.createPeer(tk, parent)
            ret = builder_self.dialog.execute()
            self.assertNotEqual(ret, -1)
            builder_self.dialog.dispose()
            return ret

        ui_dialogs.DialogBuilder.execute = fake_exec
        try:
            for lang in ("en", "tr"):
                ui_dialogs.show_hub_dialog(self.ctx, doc, initial_tab=1, lang=lang)
        finally:
            ui_dialogs.DialogBuilder.execute = orig_exec
            doc.close(True)

    def test_templates_and_oxt_extension(self):
        oxt_path = os.path.join(ROOT, "LibreTNX.oxt")
        self.assertTrue(os.path.isfile(oxt_path))
        with zipfile.ZipFile(oxt_path, "r") as zf:
            names = zf.namelist()
            self.assertIn("icons/studio_16.png", names)
            self.assertIn("icons/margin_26.png", names)
            self.assertIn("libretnx_component.py", names)
            self.assertIn("pythonpath/libretnx/i18n.py", names)

        ext_home = tempfile.mkdtemp(prefix="lo_oxt_ltnx_")
        try:
            res = subprocess.run(["unopkg", "add", "--force", oxt_path], env={**os.environ, "HOME": ext_home}, capture_output=True, text=True, timeout=30)
            self.assertEqual(res.returncode, 0, res.stderr)
            lst = subprocess.run(["unopkg", "list"], env={**os.environ, "HOME": ext_home}, capture_output=True, text=True, timeout=30)
            self.assertIn("io.github.ta4anx.libretnx", lst.stdout)

            proc = subprocess.Popen(
                ["libreoffice", "--headless", "--norestore", "--nodefault", "--nolockcheck", "--accept=socket,host=localhost,port=2101;urp;"],
                env={**os.environ, "HOME": ext_home},
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                lctx = self.uno.getComponentContext()
                resolver = lctx.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", lctx)
                ext_ctx = None
                for _ in range(40):
                    try:
                        ext_ctx = resolver.resolve("uno:socket,host=localhost,port=2101;urp;StarOffice.ComponentContext")
                        break
                    except Exception:
                        time.sleep(0.25)
                self.assertIsNotNone(ext_ctx)
                disp = ext_ctx.ServiceManager.createInstanceWithContext("io.github.ta4anx.libretnx.Dispatcher", ext_ctx)
                self.assertIsNotNone(disp)
            finally:
                proc.terminate()
                proc.wait(timeout=5)
        finally:
            shutil.rmtree(ext_home, ignore_errors=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
