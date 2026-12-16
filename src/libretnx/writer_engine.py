# -*- coding: utf-8 -*-
"""LibreOffice Writer için Tanex etiket şablonu, tolerans kalibrasyonu, klonlama ve QR/barkod motoru."""

import json
import re
from typing import Dict, List, Optional, Tuple

import uno

from .barcode_qr import generate_code_svg
from .catalog import LabelModel, get_model_by_code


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
