# -*- coding: utf-8 -*-
"""LibreOffice Calc için Tanex etiket ızgarası, tolerans ayarı, hücre klonlama, QR/barkod ve toplu Writer aktarımı."""

import json
import re
from typing import Dict, List, Optional, Tuple

import uno

from .barcode_qr import generate_code_svg
from .catalog import LabelModel
from .writer_engine import (
    CONFIG_PROP_NAME,
    apply_printer_orientation_and_size,
    create_label_document,
    get_sorted_label_frames,
    load_doc_config,
    load_svg_graphic,
    mm_to_100mm,
    save_doc_config,
    _svg_aspect_ratio,
)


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
