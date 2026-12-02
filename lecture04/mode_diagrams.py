"""Vector diagrams for Lecture 04; coordinates are local, measured down from the top.

The primitives and palette match lecture02/diagrams.py: light rounded boxes,
teal cipher boxes, teal XOR circles and data lines, coral for key inputs.
"""
from reportlab.lib import colors
from reportlab.pdfbase.pdfmetrics import stringWidth

NAVY = colors.HexColor('#132B3C'); TEAL = colors.HexColor('#087E83'); CORAL = colors.HexColor('#D85C36')
LIGHT = colors.HexColor('#E5EEED'); INK = colors.HexColor('#183342'); MUTED = colors.HexColor('#536875')
PAPER = colors.HexColor('#F6F4EE'); WHITE = colors.white; PALE = colors.HexColor('#CFDFDE')


def text(c, x, y, s, size=15, bold=False, color=INK, center=False, mono=False, right=False):
    c.setFont('Mono' if mono else 'Bold' if bold else 'Sans', size); c.setFillColor(color)
    (c.drawCentredString if center else c.drawRightString if right else c.drawString)(x, -y, s)


def line(c, x1, y1, x2, y2, color=TEAL, width=1.6, dash=None):
    c.setStrokeColor(color); c.setLineWidth(width)
    c.setDash(*(dash or [])) if dash else c.setDash()
    c.line(x1, -y1, x2, -y2); c.setDash()


def arrow(c, x1, y1, x2, y2, color=TEAL, width=1.6):
    from math import atan2, cos, sin, pi
    line(c, x1, y1, x2, y2, color, width); a = atan2(y2 - y1, x2 - x1)
    for side in [-1, 1]:
        line(c, x2, y2, x2 - 7 * cos(a + side * pi / 6), y2 - 7 * sin(a + side * pi / 6), color, width)


def path(c, pts, color=TEAL, width=1.6, end_arrow=True):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:-1]):
        line(c, x1, y1, x2, y2, color, width)
    (arrow if end_arrow else line)(c, *pts[-2], *pts[-1], color, width)


def xor(c, x, y, r=12):
    c.setFillColor(PAPER); c.circle(x, -y, r, stroke=0, fill=1)
    c.setStrokeColor(TEAL); c.setLineWidth(1.7); c.circle(x, -y, r, stroke=1, fill=0)
    line(c, x - r + 4, y, x + r - 4, y); line(c, x, y - r + 4, x, y + r - 4)


def vbox(c, cx, y, label, value='', w=128, h=46, accent=False, dashed=False):
    """A data box centred at cx: label above, optional hexadecimal value below."""
    x = cx - w / 2
    c.setFillColor(TEAL if accent else LIGHT); c.roundRect(x, -y - h, w, h, 7, fill=1, stroke=0)
    if dashed:
        c.setStrokeColor(MUTED); c.setDash(3, 3); c.setLineWidth(1); c.roundRect(x, -y - h, w, h, 7, fill=0, stroke=1); c.setDash()
    fg = WHITE if accent else INK
    if value:
        text(c, cx, y + 19, label, 14, True, fg, True)
        text(c, cx, y + 37, value, 15, False, WHITE if accent else TEAL, True, mono=True)
    else:
        text(c, cx, y + h / 2 + 5, label, 15, True, fg, True)


def cipher(c, cx, y, label='Eₖ', w=120, h=44):
    c.setFillColor(TEAL); c.roundRect(cx - w / 2, -y - h, w, h, 7, fill=1, stroke=0)
    text(c, cx, y + h / 2 + 6, label, 17, True, WHITE, True)


def side_value(c, x, y, s):
    if s:
        text(c, x, y, s, 13, False, MUTED, mono=True)


# ----------------------------------------------------------------- mode chains
COLS = [195, 445, 695]
SPAN = 250


def _vals(options, key, i, default):
    v = options.get(key)
    return (v[i] if v else ''), default.format(i=i + 1, p=i)


SUB = '₀₁₂₃₄₅₆₇₈₉'


def sub(n):
    return ''.join(SUB[int(d)] for d in str(n))


def chain(c, mode, options, w):
    iv_label = options.get('iv_label', 'IV')
    iv_value = options.get('iv', '')
    P = options.get('p'); C = options.get('c'); O = options.get('o'); T = options.get('t')
    n = 3
    if mode == 'ecb_enc':
        for i, cx in enumerate(COLS):
            vbox(c, cx, 0, f'P{sub(i+1)}', P[i] if P else ''); arrow(c, cx, 46, cx, 78)
            cipher(c, cx, 78); arrow(c, cx, 122, cx, 154)
            vbox(c, cx, 154, f'C{sub(i+1)}', C[i] if C else '')
        text(c, 20, 106, 'Same key K', 13, color=CORAL)
        return 204
    if mode == 'ecb_dec':
        for i, cx in enumerate(COLS):
            vbox(c, cx, 0, f'C{sub(i+1)}', C[i] if C else ''); arrow(c, cx, 46, cx, 78)
            cipher(c, cx, 78, 'Dₖ'); arrow(c, cx, 122, cx, 154)
            vbox(c, cx, 154, f'P{sub(i+1)}', P[i] if P else '')
        text(c, 20, 106, 'Same key K', 13, color=CORAL)
        return 204
    if mode == 'cbc_enc':
        vbox(c, 62, 55, iv_label, iv_value, w=112)
        for i, cx in enumerate(COLS):
            vbox(c, cx, 0, f'P{sub(i+1)}', P[i] if P else ''); arrow(c, cx, 46, cx, 66)
            xor(c, cx, 78); arrow(c, cx, 90, cx, 106)
            cipher(c, cx, 106); arrow(c, cx, 150, cx, 182)
            vbox(c, cx, 182, f'C{sub(i+1)}', C[i] if C else '')
            if i == 0:
                arrow(c, 118, 78, cx - 12, 78)
            if i < n - 1:
                path(c, [(cx, 166), (cx + 110, 166), (cx + 110, 78), (cx + SPAN - 12, 78)])
            side_value(c, cx + 8, 102, options.get('x', [''] * 3)[i])
        return 232
    if mode == 'cbc_dec':
        vbox(c, 62, 133, iv_label, iv_value, w=112)
        for i, cx in enumerate(COLS):
            vbox(c, cx, 0, f'C{sub(i+1)}', C[i] if C else ''); arrow(c, cx, 46, cx, 78)
            cipher(c, cx, 78, 'Dₖ'); arrow(c, cx, 122, cx, 144)
            xor(c, cx, 156); arrow(c, cx, 168, cx, 190)
            vbox(c, cx, 190, f'P{sub(i+1)}', P[i] if P else '')
            if i == 0:
                arrow(c, 118, 156, cx - 12, 156)
            if i < n - 1:
                path(c, [(cx, 62), (cx + 110, 62), (cx + 110, 156), (cx + SPAN - 12, 156)])
            side_value(c, cx + 8, 138, options.get('x', [''] * 3)[i])
        return 240
    if mode in ('cfb_enc', 'ofb', 'cfb_dec'):
        dec = mode == 'cfb_dec'
        vbox(c, 62, 0, iv_label, iv_value, w=112, h=44)
        for i, cx in enumerate(COLS):
            cipher(c, cx, 0); arrow(c, cx, 44, cx, 92)
            xor(c, cx, 104)
            side_value(c, cx + 8, 74, O[i] if O else '')
            if mode == 'ofb':
                text(c, cx - 8, 74, f'O{sub(i+1)}', 13, True, INK, right=True)
            inx = cx + 101 if dec else cx - 101
            vbox(c, inx, 81, f'C{sub(i+1)}' if dec else f'P{sub(i+1)}', (C if dec else P)[i] if (C if dec else P) else '', w=110)
            if dec:
                arrow(c, inx - 55, 104, cx + 12, 104)
            else:
                arrow(c, inx + 55, 104, cx - 12, 104)
            arrow(c, cx, 116, cx, 156)
            vbox(c, cx, 156, f'P{sub(i+1)}' if dec else f'C{sub(i+1)}', (P if dec else C)[i] if (P if dec else C) else '')
            if i == 0:
                arrow(c, 118, 22, cx - 60, 22)
            if i < n - 1:
                nxt = cx + SPAN - 60
                if mode == 'ofb':
                    path(c, [(cx, 58), (cx + 92, 58), (cx + 92, 22), (nxt, 22)])
                elif dec:
                    path(c, [(inx, 81), (inx, 68), (cx + 168, 68), (cx + 168, 22), (nxt, 22)])
                else:
                    path(c, [(cx, 138), (cx + 78, 138), (cx + 78, 22), (nxt, 22)])
        return 206
    if mode == 'ctr':
        for i, cx in enumerate(COLS):
            vbox(c, cx, 0, f'IV ∥ {i}' if not T else f'T{sub(i+1)}', T[i] if T else '', w=128)
            arrow(c, cx, 46, cx, 70); cipher(c, cx, 70); arrow(c, cx, 114, cx, 146)
            side_value(c, cx + 8, 134, O[i] if O else '')
            xor(c, cx, 158)
            vbox(c, cx - 101, 135, f'P{sub(i+1)}', P[i] if P else '', w=110)
            arrow(c, cx - 46, 158, cx - 12, 158)
            arrow(c, cx, 170, cx, 194)
            vbox(c, cx, 194, f'C{sub(i+1)}', C[i] if C else '')
        text(c, 20, 30, 'Counter', 13, True, TEAL)
        text(c, 20, 47, 'blocks', 13, True, TEAL)
        return 244
    raise ValueError(mode)


# --------------------------------------------------------------- other figures
def bar(c, x, y, segs, h=40, dashed_tail=0):
    """Segmented block: segs = [(label, width, colour)], left to right."""
    xx = x
    for label, ww, col in segs:
        c.setFillColor(col); c.rect(xx, -y - h, ww, h, fill=1, stroke=0)
        c.setStrokeColor(WHITE); c.setLineWidth(2); c.rect(xx, -y - h, ww, h, fill=0, stroke=1)
        fg = WHITE if col in (TEAL, NAVY, CORAL) else INK
        size = 15 if stringWidth(label, 'Bold', 15) < ww - 8 else 12
        text(c, xx + ww / 2, y + h / 2 + 5, label, size, True, fg, True)
        xx += ww
    if dashed_tail:
        c.setStrokeColor(MUTED); c.setDash(4, 3); c.setLineWidth(1.2)
        c.rect(xx, -y - h, dashed_tail, h, fill=0, stroke=1); c.setDash()
    return xx + dashed_tail


def chip(c, x, y, s='Eₖ'):
    c.setFillColor(TEAL); c.roundRect(x - 26, -y - 13, 52, 26, 6, fill=1, stroke=0)
    text(c, x, y + 5, s, 13, True, WHITE, True)


def mid_chip(c, x1, y1, x2, y2, s='Eₖ'):
    chip(c, (x1 + x2) / 2, (y1 + y2) / 2, s)


def row_label(c, y, s):
    text(c, 0, y, s, 13, True, MUTED)


def cts_ecb(c, o, w):
    full, m = 240, 150
    L, R = 120, 560
    row_label(c, 31, 'Plaintext'); row_label(c, 131, 'Step'); row_label(c, 239, 'Ciphertext')
    bar(c, L, 6, [('Pₙ₋₁', full, LIGHT)])
    bar(c, R, 6, [('Pₙ  (M bits)', m, LIGHT)], dashed_tail=full - m)
    arrow(c, L + full / 2, 46, L + full / 2, 106); chip(c, L + full / 2, 76)
    bar(c, L, 106, [('Head  (M bits)', m, PALE), ('Tail', full - m, CORAL)])
    arrow(c, R + m / 2, 46, R + m / 2, 106)
    tl, tr = L + m + (full - m) / 2, R + m + (full - m) / 2
    path(c, [(tl, 106), (tl, 88), (tr, 88), (tr, 106)], CORAL)
    bar(c, R, 106, [('Pₙ', m, LIGHT), ('Tail', full - m, CORAL)])
    text(c, R + full + 12, 131, 'Dₙ', 15, True)
    arrow(c, R + full / 2, 146, L + full / 2, 214); mid_chip(c, R + full / 2, 146, L + full / 2, 214)
    arrow(c, L + m / 2, 146, R + m / 2, 214, MUTED)
    bar(c, L, 214, [('Cₙ₋₁ = Eₖ(Dₙ)', full, TEAL)])
    bar(c, R, 214, [('Cₙ = Head', m, PALE)])
    return 262


def cts_cbc(c, o, w):
    full, m = 240, 150
    L, R = 120, 560
    row_label(c, 31, 'Plaintext'); row_label(c, 271, 'Ciphertext')
    bar(c, L, 6, [('Pₙ₋₁', full, LIGHT)])
    bar(c, R, 6, [('A  (M bits)', m, LIGHT), ('0…0', full - m, PAPER)])
    text(c, R + m + (full - m) / 2, 62, 'zero padding', 12, color=MUTED, center=True)
    arrow(c, L + full / 2, 46, L + full / 2, 66); xor(c, L + full / 2, 78)
    arrow(c, L + 20, 78, L + full / 2 - 12, 78); text(c, L + 14, 83, 'Cₙ₋₂', 13, True, MUTED, right=True)
    arrow(c, L + full / 2, 90, L + full / 2, 138); chip(c, L + full / 2, 114)
    bar(c, L, 138, [('B  (M bits)', m, PALE), ('C', full - m, CORAL)])
    text(c, L + full + 10, 163, 'X', 15, True)
    arrow(c, R + full / 2, 46, R + full / 2, 98); xor(c, R + full / 2, 110)
    path(c, [(L + full, 150), (R + 40, 150), (R + 40, 110), (R + full / 2 - 12, 110)])
    arrow(c, R + full / 2, 122, R + full / 2, 170); chip(c, R + full / 2, 146)
    bar(c, R, 170, [('Y', full, TEAL)])
    arrow(c, R + full / 2, 210, L + full / 2, 246)
    arrow(c, L + m / 2, 178, R + m / 2, 246, MUTED)
    bar(c, L, 246, [('Cₙ₋₁ = Y', full, TEAL)])
    bar(c, R, 246, [('Cₙ = B', m, PALE)])
    return 292


def partial(c, o, w):
    bw, x0 = 160, 70
    for i in range(4):
        x = x0 + i * (bw + 16)
        if i < 3:
            bar(c, x, 20, [(f'm{sub(i+1)}', bw, LIGHT)], h=48)
        else:
            bar(c, x, 20, [('m₄', 92, LIGHT)], h=48, dashed_tail=bw - 92)
            c.setStrokeColor(CORAL); c.setLineWidth(2.2); c.ellipse(x - 14, -88, x + bw + 14, -0, stroke=1, fill=0)
            text(c, x + bw + 30, 18, '?', 30, True, CORAL)
    text(c, x0, 106, 'Full blocks', 13, True, MUTED)
    text(c, x0 + 3 * (bw + 16), 106, 'Partial block', 13, True, CORAL)
    return 118


def cpa(c, o, w):
    """Chosen-plaintext access: Eve chooses inputs, the key holder encrypts."""
    ex, sx, bw, bh = 40, 556, 260, 92
    for x, title, sub, accent in [(ex, 'Attacker (Eve)', 'knows the algorithm, not K', False),
                                  (sx, 'Sender (encryptor)', 'holds K · encrypts', True)]:
        c.setFillColor(TEAL if accent else LIGHT); c.roundRect(x, -bh, bw, bh, 8, fill=1, stroke=0)
        text(c, x + bw / 2, 38, title, 17, True, WHITE if accent else INK, True)
        text(c, x + bw / 2, 64, sub, 14, False, WHITE if accent else MUTED, True)
    arrow(c, ex + bw + 8, 26, sx - 8, 26)
    text(c, (ex + bw + sx) / 2, 16, '1  chosen plaintext P′', 14, True, TEAL, True)
    arrow(c, sx - 8, 70, ex + bw + 8, 70, CORAL)
    text(c, (ex + bw + sx) / 2, 90, '2  its ciphertext C′ (under K)', 14, True, CORAL, True)
    return bh + 8


def mini_box(c, cx, y, label, w=60, h=22, accent=False):
    c.setFillColor(TEAL if accent else LIGHT); c.roundRect(cx - w / 2, -y - h, w, h, 5, fill=1, stroke=0)
    text(c, cx, y + h / 2 + 5, label, 13, True, WHITE if accent else INK, True)


def mini_xor(c, x, y):
    xor(c, x, y, r=9)


def cbc_cfb_mini(c, o, w):
    """Compact CBC and CFB encryption chains side by side (two blocks each), for comparison."""
    half, T = (w - 28) / 2, 17
    line(c, half + 14, 4, half + 14, T + 104, PALE, 1.2)
    # ---- CBC: Ci = Ek(Pi xor Ci-1)
    x0 = 0
    text(c, x0, 12, 'CBC encryption', 13, True, TEAL)
    mini_box(c, x0 + 26, T + 25, 'IV', w=52)
    cols = [x0 + 125, x0 + 275]
    for i, cx in enumerate(cols):
        mini_box(c, cx, T, f'P{sub(i + 1)}'); arrow(c, cx, T + 22, cx, T + 27)
        mini_xor(c, cx, T + 36); arrow(c, cx, T + 45, cx, T + 52)
        mini_box(c, cx, T + 52, 'Eₖ', w=64, accent=True); arrow(c, cx, T + 74, cx, T + 82)
        mini_box(c, cx, T + 82, f'C{sub(i + 1)}')
        if i == 0:
            arrow(c, x0 + 52, T + 36, cx - 9, T + 36)
            path(c, [(cx, T + 78), (cx + 72, T + 78), (cx + 72, T + 36), (cols[1] - 9, T + 36)])
        else:
            path(c, [(cx, T + 78), (cx + 72, T + 78), (cx + 72, T + 36), (cx + 100, T + 36)])
            text(c, cx + 106, T + 41, '…', 14, True, MUTED)
    # ---- CFB: Ci = Ek(Ci-1) xor Pi
    x0 = half + 28
    text(c, x0, 12, 'CFB encryption', 13, True, TEAL)
    mini_box(c, x0 + 26, T, 'IV', w=52)
    cols = [x0 + 150, x0 + 300]
    for i, cx in enumerate(cols):
        mini_box(c, cx, T, 'Eₖ', w=64, accent=True); arrow(c, cx, T + 22, cx, T + 40)
        mini_xor(c, cx, T + 49)
        mini_box(c, cx - 62, T + 38, f'P{sub(i + 1)}', w=52); arrow(c, cx - 36, T + 49, cx - 9, T + 49)
        arrow(c, cx, T + 58, cx, T + 76); mini_box(c, cx, T + 76, f'C{sub(i + 1)}')
        if i == 0:
            arrow(c, x0 + 52, T + 11, cx - 32, T + 11)
            path(c, [(cx, T + 67), (cx + 52, T + 67), (cx + 52, T + 11), (cols[1] - 32, T + 11)])
        else:
            path(c, [(cx, T + 67), (cx + 50, T + 67), (cx + 50, T + 40)], end_arrow=False)
            text(c, cx + 44, T + 34, '…', 14, True, MUTED)
    return T + 104


def strip(c, o, w):
    """CTR counter-block layout, scaled (64 || 64) and toy (8 || 8)."""
    bar(c, 0, 4, [('IV (nonce) · 64 bits', 300, TEAL), ('Counter · 64 bits', 300, PALE)], h=42)
    text(c, 620, 31, 'AES-CTR', 14, True, MUTED)
    bar(c, 0, 66, [('Nonce 7C', 150, TEAL), ('Counter 00', 150, PALE)], h=42)
    text(c, 320, 93, 'Toy: 8 bits ∥ 8 bits  →  7C00, 7C01, 7C02, …', 14, color=MUTED)
    return 112


def images(c, o, w):
    items = o['items']; size = o.get('size', 220); gap = (w - len(items) * size) / (len(items) - 1)
    for i, (path_, cap) in enumerate(items):
        x = i * (size + gap); hh = size * 0.75
        c.drawImage(path_, x, -hh, size, hh)
        text(c, x + size / 2, hh + 22, cap, 15, True, INK, True)
    return size * 0.75 + 32


def draw(c, name, options, x, y, w):
    c.saveState(); c.translate(x, y)
    if name == 'chain':
        h = chain(c, options['mode'], options, w)
    else:
        h = {'cts_ecb': cts_ecb, 'cts_cbc': cts_cbc, 'partial': partial, 'cpa': cpa, 'cbc_cfb_mini': cbc_cfb_mini,
             'ctr_format': strip, 'images': images}[name](c, options, w)
    c.restoreState()
    return h
