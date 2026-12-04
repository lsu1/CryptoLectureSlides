"""Vector diagrams for Lecture 05; coordinates are local, measured down from the top.

The primitives and palette match lecture04/mode_diagrams.py: light rounded boxes,
teal cipher boxes and data lines, coral for keys and highlights.
"""
from math import atan2, cos, sin, pi, exp

from reportlab.lib import colors

NAVY = colors.HexColor('#132B3C'); TEAL = colors.HexColor('#087E83'); CORAL = colors.HexColor('#D85C36')
LIGHT = colors.HexColor('#E5EEED'); INK = colors.HexColor('#183342'); MUTED = colors.HexColor('#536875')
PAPER = colors.HexColor('#F6F4EE'); WHITE = colors.white; PALE = colors.HexColor('#CFDFDE')
DARKCARD = colors.HexColor('#244657'); COOL = colors.HexColor('#C2DBDC')
SUB = '₀₁₂₃₄₅₆₇₈₉'


def sub(n):
    return ''.join(SUB[int(d)] for d in str(n))


def text(c, x, y, s, size=15, bold=False, color=INK, center=False, mono=False, right=False):
    c.setFont('Mono' if mono else 'Bold' if bold else 'Sans', size); c.setFillColor(color)
    (c.drawCentredString if center else c.drawRightString if right else c.drawString)(x, -y, s)


def line(c, x1, y1, x2, y2, color=TEAL, width=1.6, dash=None):
    c.setStrokeColor(color); c.setLineWidth(width)
    if dash:
        c.setDash(*dash)
    c.line(x1, -y1, x2, -y2); c.setDash()


def arrow(c, x1, y1, x2, y2, color=TEAL, width=1.6):
    line(c, x1, y1, x2, y2, color, width); a = atan2(y2 - y1, x2 - x1)
    for side in (-1, 1):
        line(c, x2, y2, x2 - 7 * cos(a + side * pi / 6), y2 - 7 * sin(a + side * pi / 6), color, width)


def vbox(c, cx, y, label, value='', w=118, h=46, accent=False):
    x = cx - w / 2
    c.setFillColor(TEAL if accent else LIGHT); c.roundRect(x, -y - h, w, h, 7, fill=1, stroke=0)
    fg = WHITE if accent else INK
    if value:
        text(c, cx, y + 19, label, 14, True, fg, True)
        text(c, cx, y + 37, value, 15, False, WHITE if accent else TEAL, True, mono=True)
    else:
        text(c, cx, y + h / 2 + 5, label, 15, True, fg, True)


def cipher(c, cx, y, label='E', w=96, h=44):
    c.setFillColor(TEAL); c.roundRect(cx - w / 2, -y - h, w, h, 7, fill=1, stroke=0)
    text(c, cx, y + h / 2 + 6, label, 17, True, WHITE, True)


def key_label(c, cx, y, s):
    text(c, cx, y, s, 13, True, CORAL, True)


# ------------------------------------------------------------------ block-cipher attacks
def double(c, o, w):
    """P -> E(K1) -> E(K2) -> C, left to right."""
    y = 22
    xs = [70, 250, 430, 610, 790]
    vbox(c, xs[0], y, 'P', o.get('p', ''))
    cipher(c, xs[1], y + 1, 'E'); key_label(c, xs[1], y - 8, 'K₁')
    vbox(c, xs[2], y, 'middle', o.get('m', ''), w=124)
    cipher(c, xs[3], y + 1, 'E'); key_label(c, xs[3], y - 8, 'K₂')
    vbox(c, xs[4], y, 'C', o.get('c', ''))
    for a, b in zip(xs, xs[1:]):
        arrow(c, a + 60, y + 23, b - 60, y + 23)
    return 82


def mitm(c, o, w):
    """P -> E(K1) -> A  =?  B <- E^-1(K2) <- C, with the two tables named underneath."""
    y = 24
    xs = [66, 226, 382, 474, 630, 790]
    vbox(c, xs[0], y, 'P', o.get('p', ''), w=104)
    cipher(c, xs[1], y + 1, 'E'); key_label(c, xs[1], y - 9, 'guess K₁')
    vbox(c, xs[2], y, 'A', o.get('a', ''), w=84)
    vbox(c, xs[3], y, 'B', o.get('b', ''), w=84)
    cipher(c, xs[4], y + 1, 'E⁻¹'); key_label(c, xs[4], y - 9, 'guess K₂')
    vbox(c, xs[5], y, 'C', o.get('c', ''), w=104)
    arrow(c, xs[0] + 52, y + 23, xs[1] - 48, y + 23); arrow(c, xs[1] + 48, y + 23, xs[2] - 42, y + 23)
    arrow(c, xs[5] - 52, y + 23, xs[4] + 48, y + 23); arrow(c, xs[4] - 48, y + 23, xs[3] + 42, y + 23)
    text(c, (xs[2] + xs[3]) / 2, y + 30, '=?', 18, True, CORAL, True)
    line(c, (xs[2] + xs[3]) / 2, y + 54, (xs[2] + xs[3]) / 2, y + 86, CORAL, 1.6, dash=(4, 3))
    text(c, (xs[0] + xs[2]) / 2, y + 80, 'Table T₁: A for every guess of K₁', 14, False, MUTED, True)
    text(c, (xs[3] + xs[5]) / 2, y + 80, 'Table T₂: B for every guess of K₂', 14, False, MUTED, True)
    text(c, (xs[2] + xs[3]) / 2, y + 104, 'meet in the middle', 13, True, CORAL, True)
    return 136


def pair(c, o, w):
    """Two plaintexts with a fixed difference, encrypted under the same key."""
    left, right = 300, 560
    for cx, p, cc in ((left, 'Pᵢ', 'Cᵢ'), (right, 'Pᵢ′', 'Cᵢ′')):
        vbox(c, cx, 0, p, w=96, h=40)
        arrow(c, cx, 40, cx, 62); cipher(c, cx, 62, 'E', w=96, h=40); arrow(c, cx, 102, cx, 124)
        vbox(c, cx, 124, cc, w=96, h=40)
    key_label(c, (left + right) / 2, 87, 'same key K')
    text(c, (left + right) / 2, 26, 'ΔP = Pᵢ ⊕ Pᵢ′', 15, True, TEAL, True)
    text(c, (left + right) / 2, 150, 'ΔCᵢ = Cᵢ ⊕ Cᵢ′', 15, True, TEAL, True)
    text(c, 640, 26, 'ΔP is a fixed value; Pᵢ is random', 13, False, MUTED)
    text(c, 640, 150, 'Strong cipher: each ΔCᵢ has', 13, False, MUTED)
    text(c, 640, 167, 'probability about 2⁻ⁿ', 13, False, MUTED)
    return 176


# ----------------------------------------------------------------------- rho picture
def rho_geometry(n_tail, n_cycle, x0, y0, step, radius, angle=-45):
    """Tail nodes run from (x0, y0) in the given direction; cycle nodes sit on a circle beyond the last one."""
    ang = angle * pi / 180                          # local y grows downward, so -45 is up and to the right
    tail = [(x0 + i * step * cos(ang), y0 + i * step * sin(ang)) for i in range(n_tail)]
    ex = x0 + n_tail * step * cos(ang); ey = y0 + n_tail * step * sin(ang)   # cycle entry
    cx, cy = ex + radius * cos(ang), ey + radius * sin(ang)                  # circle centre beyond the entry
    start = atan2(ey - cy, ex - cx)
    cyc = [(cx + radius * cos(start + 2 * pi * j / n_cycle), cy + radius * sin(start + 2 * pi * j / n_cycle))
           for j in range(n_cycle)]
    return tail, cyc


def node(c, x, y, label, r=17, fill=LIGHT, fg=INK, ring=None, font=15):
    c.setFillColor(fill); c.circle(x, -y, r, stroke=0, fill=1)
    if ring:
        c.setStrokeColor(ring); c.setLineWidth(2.4); c.circle(x, -y, r + 3, stroke=1, fill=0)
    if label:
        text(c, x, y + font * .36, label, font, False, fg, True, mono=True)


def link(c, a, b, r=17, color=TEAL, width=1.6):
    (x1, y1), (x2, y2) = a, b
    d = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    arrow(c, x1 + ux * (r + 2), y1 + uy * (r + 2), x2 - ux * (r + 5), y2 - uy * (r + 5), color, width)


def rho(c, o, w, dark=False):
    """Tail-then-cycle picture. o: tail, cycle (node labels), index (draw x_i labels), side (index -> label),
    mark (ring the two collision inputs), r (node radius), notes (entry/start captions)."""
    tail_vals, cyc_vals = o['tail'], o['cycle']
    step = o.get('step', 52); radius = o.get('radius', 70); r = o.get('r', 17)
    x0 = o.get('x0', 90); y0 = o.get('y0', 250)
    angle = o.get('angle', -45)
    tail, cyc = rho_geometry(len(tail_vals), len(cyc_vals), x0, y0, step, radius, angle)
    pts = tail + cyc
    line_col = CORAL if dark else TEAL
    for a, b in zip(pts, pts[1:]):
        link(c, a, b, r=r, color=line_col)
    link(c, cyc[-1], cyc[0], r=r, color=CORAL if (o.get('mark') or dark) else TEAL, width=2 if o.get('mark') else 1.6)
    ccx = sum(p[0] for p in cyc) / len(cyc); ccy = sum(p[1] for p in cyc) / len(cyc)
    labels = dict(o.get('side', {}))
    if o.get('index', True) and not dark:
        labels.update({i: f'x{sub(i)}' for i in range(len(pts)) if i not in labels})
    nt = len(tail_vals)
    for i, ((x, y), v) in enumerate(zip(pts, tail_vals + cyc_vals)):
        entry = i == nt
        ring = CORAL if o.get('mark') and i in (nt - 1, len(pts) - 1) else None
        if dark:
            node(c, x, y, v, r=r, fill=TEAL if entry else DARKCARD, fg=WHITE)
        else:
            node(c, x, y, v, r=r, fill=TEAL if entry else (PALE if i >= nt else LIGHT), fg=WHITE if entry else INK,
                 ring=ring)
        if i in labels and not dark:
            if i < nt and angle == 0:
                text(c, x, y + r + 16, labels[i], 12, False, MUTED, True)
            elif i < nt:
                text(c, x - r - 6, y + 5, labels[i], 12, False, MUTED, right=True)
            elif i == nt and angle != 0:
                text(c, x - r - 8, y - 2, labels[i], 12, False, MUTED, right=True)
            elif i == nt:
                pass                                # the caption under the entry names it
            else:
                dx, dy = x - ccx, y - ccy; d = (dx * dx + dy * dy) ** .5
                text(c, x + dx / d * (r + 20), y + dy / d * (r + 20) + 5, labels[i], 12, False, MUTED, True)
    if o.get('notes', True) and not dark:
        ex, ey = cyc[0]
        if angle == 0:
            text(c, ex, ey + r + 34, o.get('entry_label', 'cycle entry'), 13, True, TEAL, True)
            tx, ty = tail[0]
            text(c, tx, ty + r + 34, o.get('start_label', 'start x₀'), 13, False, MUTED, True)
        else:
            text(c, ex + r + 10, ey + r + 22, o.get('entry_label', 'cycle entry'), 13, True, TEAL)
            tx, ty = tail[0]
            text(c, tx - 10, ty + r + 22, o.get('start_label', 'start x₀'), 13, False, MUTED)
    return o.get('height', 290)


# ------------------------------------------------------------------- birthday curve
def birthday_curve(c, o, w):
    m = o.get('m', 365); qmax = o.get('qmax', 100)
    left, top, pw, ph = 62, 10, w - 90, o.get('height', 250) - 58

    def pt(q, p):
        return left + q / qmax * pw, top + (1 - p) * ph

    def prob(q):
        r = 1.0
        for i in range(1, q):
            r *= 1 - i / m
        return 1 - r
    c.setFillColor(WHITE); c.rect(left, -top - ph, pw, ph, stroke=0, fill=1)
    for p in (0, .25, .5, .75, 1):
        x1, y = pt(0, p); x2, _ = pt(qmax, p)
        line(c, x1, y, x2, y, PALE, 1)
        text(c, left - 8, y + 4, f'{p:.2f}', 12, False, MUTED, right=True)
    for q in range(0, qmax + 1, 20):
        x, y = pt(q, 0)
        text(c, x, y + 16, str(q), 12, False, MUTED, True)
    line(c, left, top + ph, left + pw, top + ph, MUTED, 1); line(c, left, top, left, top + ph, MUTED, 1)
    prev = None
    for q in range(1, qmax + 1):
        cur = pt(q, prob(q))
        if prev:
            line(c, *prev, *cur, TEAL, 2.4)
        prev = cur
    for q in o.get('marks', (23, 57)):
        x, y = pt(q, prob(q)); xb, yb = pt(q, 0); xl, _ = pt(0, prob(q))
        line(c, x, y, xb, yb, CORAL, 1.2, dash=(3, 3)); line(c, xl, y, x, y, CORAL, 1.2, dash=(3, 3))
        c.setFillColor(CORAL); c.circle(x, -y, 4, stroke=0, fill=1)
        text(c, x + 8, y + 16, f'Q = {q}: {100 * prob(q):.1f}%', 12, True, CORAL)
    text(c, left + pw / 2, top + ph + 34, 'Q, number of people', 12, False, MUTED, True)
    c.saveState(); c.translate(left - 46, -(top + ph / 2)); c.rotate(90)
    c.setFont('Sans', 12); c.setFillColor(MUTED); c.drawCentredString(0, 0, 'probability p'); c.restoreState()
    return o.get('height', 250)


def draw(c, name, options, x, y, w):
    c.saveState(); c.translate(x, y)
    try:
        fn = {'double': double, 'mitm': mitm, 'pair': pair, 'rho': rho, 'birthday_curve': birthday_curve}[name]
        return fn(c, options, w)
    finally:
        c.restoreState()
