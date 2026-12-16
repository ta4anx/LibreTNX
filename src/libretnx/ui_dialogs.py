# -*- coding: utf-8 -*-
"""LibreTNX — Bilingual (EN/TR) Step-tabbed UNO AWT UI for Writer & Calc."""

import traceback
from typing import Callable, Dict, List, Optional

import uno
from com.sun.star.awt import XActionListener, XItemListener
from com.sun.star.awt.MessageBoxButtons import BUTTONS_OK
from com.sun.star.awt.MessageBoxType import ERRORBOX, INFOBOX, WARNINGBOX
import unohelper

from .catalog import (
    LabelModel,
    delete_user_profile,
    get_all_models,
    load_user_profiles,
    save_user_profile,
)
from .i18n import detect_ui_language, tr
from .writer_engine import (
    apply_writer_safe_laser_margins,
    clear_writer_labels,
    clone_writer_label,
    create_label_document,
    detect_active_label_index,
    get_sorted_label_frames,
    insert_code_into_writer_label,
    load_doc_config,
    parse_index_spec,
    set_writer_label_alignment,
    update_writer_tolerance,
)
from .calc_engine import (
    apply_calc_safe_laser_margins,
    batch_calc_to_writer,
    clear_calc_labels,
    clone_calc_label,
    create_calc_label_sheet,
    create_sample_calc_data_doc,
    detect_active_calc_slot,
    insert_code_into_calc_cell,
    set_calc_label_alignment,
    update_calc_tolerance,
)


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
