# -*- coding: utf-8 -*-
"""LibreOffice Python Macro entry points and .oxt UNO JobExecutor component for LibreTNX."""

import uno
import unohelper
from com.sun.star.task import XJobExecutor

from .catalog import LabelModel
from .calc_engine import update_calc_tolerance
from .ui_dialogs import (
    show_barcode_dialog,
    show_calc_batch_dialog,
    show_clone_dialog,
    show_hub_dialog,
    show_studio_dialog,
    show_tolerance_dialog,
)
from .writer_engine import load_doc_config, update_writer_tolerance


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


class LibreTNXDispatcher(unohelper.Base, XJobExecutor):
    """UNO JobExecutor service handling LibreTNX menu and toolbar commands."""

    def __init__(self, ctx):
        self.ctx = ctx

    def trigger(self, args: str):
        smgr = self.ctx.ServiceManager
        desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", self.ctx)
        doc = desktop.getCurrentComponent()
        cmd = (args or "").strip().lower()
        if cmd == "studio":
            show_studio_dialog(self.ctx, doc)
        elif cmd == "tolerance":
            show_tolerance_dialog(self.ctx, doc)
        elif cmd == "clone":
            show_clone_dialog(self.ctx, doc)
        elif cmd == "barcode":
            show_barcode_dialog(self.ctx, doc)
        elif cmd == "batch":
            show_calc_batch_dialog(self.ctx, doc)
        elif cmd == "toggle_borders":
            _toggle_doc_borders(self.ctx, doc)
        else:
            show_hub_dialog(self.ctx, doc, initial_tab=0)


g_ImplementationHelper = unohelper.ImplementationHelper()
g_ImplementationHelper.addImplementation(
    LibreTNXDispatcher,
    "io.github.ta4anx.libretnx.Dispatcher",
    ("com.sun.star.task.JobExecutor",),
)
