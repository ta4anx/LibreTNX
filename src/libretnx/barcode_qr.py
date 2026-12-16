# -*- coding: utf-8 -*-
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
