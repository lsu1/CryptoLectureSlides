"""Vector diagrams for Lecture 06; coordinates are local, measured down from the top.

The primitives and palette match lecture05/attack_diagrams.py: light rounded boxes,
teal function boxes and data lines, coral for keys, padding and highlights.
"""
from math import atan2, cos, sin, pi

from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics

NAVY = colors.HexColor('#132B3C'); TEAL = colors.HexColor('#087E83'); CORAL = colors.HexColor('#D85C36')
LIGHT = colors.HexColor('#E5EEED'); INK = colors.HexColor('#183342'); MUTED = colors.HexColor('#536875')
PAPER = colors.HexColor('#F6F4EE'); WHITE = colors.white; PALE = colors.HexColor('#CFDFDE')
PEACH = colors.HexColor('#F6D9CE'); DARKCARD = colors.HexColor('#244657'); COOL = colors.HexColor('#C2DBDC')


def text(c, x, y, s, size=15, bold=False, color=INK, center=False, mono=False, right=False):
    c.setFont('Mono' if mono else 'Bold' if bold else 'Sans', size); c.setFillColor(color)
    (c.drawCentredString if center else c.drawRightString if right else c.drawString)(x, -y, s)


def width(s, size=15, bold=False, mono=False):
    return pdfmetrics.stringWidth(s, 'Mono' if mono else 'Bold' if bold else 'Sans', size)


def line(c, x1, y1, x2, y2, color=TEAL, width_=1.6, dash=None):
    c.setStrokeColor(color); c.setLineWidth(width_)
    if dash:
        c.setDash(*dash)
    c.line(x1, -y1, x2, -y2); c.setDash()


def arrow(c, x1, y1, x2, y2, color=TEAL, width_=1.6):
    line(c, x1, y1, x2, y2, color, width_); a = atan2(y2 - y1, x2 - x1)
    for side in (-1, 1):
        line(c, x2, y2, x2 - 7 * cos(a + side * pi / 6), y2 - 7 * sin(a + side * pi / 6), color, width_)


def box(c, x, y, w, h, fill=LIGHT, radius=7):
    c.setFillColor(fill); c.roundRect(x, -y - h, w, h, radius, fill=1, stroke=0)


def labelled(c, cx, y, label, w=96, h=42, fill=LIGHT, fg=INK, size=15, bold=True, mono=False):
    box(c, cx - w / 2, y, w, h, fill)
    text(c, cx, y + h / 2 + size * .35, label, size, bold, fg, True, mono)


def xor(c, cx, cy, r=10, color=TEAL):
    c.setStrokeColor(color); c.setLineWidth(1.6); c.setFillColor(PAPER)
    c.circle(cx, -cy, r, stroke=1, fill=1)
    line(c, cx - r, cy, cx + r, cy, color); line(c, cx, cy - r, cx, cy + r, color)


def add_box(c, cx, cy, r=10, color=CORAL):
    """Addition modulo 2^w: a small square with a plus."""
    c.setStrokeColor(color); c.setLineWidth(1.6); c.setFillColor(PAPER)
    c.rect(cx - r, -cy - r, 2 * r, 2 * r, stroke=1, fill=1)
    line(c, cx - r + 3, cy, cx + r - 3, cy, color); line(c, cx, cy - r + 3, cx, cy + r - 3, color)


# ---------------------------------------------------------------- iterative structure
def chain(c, o, w):
    """IV -> f -> f -> ... -> f [-> finalization] -> digest, with message blocks above each f.
    A block labelled '…' draws a dotted gap instead of a compression function."""
    blocks = o.get('blocks', ['m₁', 'm₂', 'm₃'])
    final = o.get('final', True)
    last_label = o.get('last')
    n = len(blocks)
    ivw, fw, finw, dw = 62, 54, 112 if final else 0, 92
    gap = (w - ivw - n * fw - finw - dw) / (n + (2 if final else 1))
    y = 64
    x = 0
    labelled(c, x + ivw / 2, y, o.get('iv', 'IV'), ivw, 40, CORAL, WHITE, 15)
    x += ivw
    for i, m in enumerate(blocks):
        x0 = x; x += gap; cx = x + fw / 2
        if m == '…':
            line(c, x0, y + 20, x + fw, y + 20, TEAL, 1.6, (2, 4))
            text(c, cx, y + 26, '…', 20, True, TEAL, True)
            x += fw
            continue
        arrow(c, x0, y + 20, x, y + 20)
        labelled(c, cx, y, o.get('f', 'f'), fw, 40, TEAL, WHITE, 17)
        pad = last_label and i == n - 1
        bw = min(fw + gap * .8, 124)
        labelled(c, cx, 0, m, bw, 32, PEACH if pad else LIGHT, CORAL if pad else INK, 14, bold=True)
        arrow(c, cx, 32, cx, y)
        x += fw
    x0 = x; x += gap
    arrow(c, x0, y + 20, x, y + 20)
    if final:
        labelled(c, x + finw / 2, y, 'finalization', finw, 40, LIGHT, INK, 13)
        x += finw; x0 = x; x += gap; arrow(c, x0, y + 20, x, y + 20)
    labelled(c, x + dw / 2, y, 'digest', dw, 40, NAVY, WHITE, 14)
    return y + 46


def bits(c, o, w):
    """A row of bit strings: segments (text, kind, caption); kind in msg, one, zero, len, pad."""
    rows = o['rows']; size = o.get('size', 16); y = 0
    fills = {'msg': LIGHT, 'one': PEACH, 'zero': colors.HexColor('#EFF2EF'), 'len': COOL, 'pad': PEACH}
    label_w = o.get('label_w', 0)
    for label, segs in rows:
        x = label_w
        if label:
            text(c, 0, y + 22, label, 14, True, INK)
        for s, kind, cap in segs:
            sw = max(width(s, size, mono=True) + 14, 24)
            box(c, x, y, sw, 32, fills[kind], 4)
            text(c, x + sw / 2, y + 22, s, size, False, CORAL if kind in ('one', 'pad') else INK, True, mono=True)
            if cap:
                text(c, x + sw / 2, y + 48, cap, 12, False, MUTED, True)
            x += sw + 3
        y += 64 if any(cap for _, _, cap in segs) else 44
    return y - 6


# ---------------------------------------------------------------- compression functions
def compression(c, o, w):
    """Davies–Meyer (dm) or Matyas–Meyer–Oseas (mmo), drawn top to bottom."""
    kind = o.get('kind', 'dm'); add = o.get('add', False)
    cx = o.get('cx', w / 2 + 30); top = 8
    data_in, key_in = ('Hᵢ₋₁', 'mᵢ') if kind == 'dm' else ('mᵢ', 'Hᵢ₋₁')
    text(c, cx, top + 10, data_in, 17, True, INK, True)
    line(c, cx, top + 18, cx, top + 50)
    labelled(c, cx, top + 50, 'E', 74, 46, TEAL, WHITE, 19)
    ky = top + 73
    text(c, cx - 128, ky - 10, key_in, 17, True, CORAL, True)
    if kind == 'mmo':
        labelled(c, cx - 85, ky - 15, 'g', 34, 30, CORAL, WHITE, 16)
        arrow(c, cx - 146, ky, cx - 102, ky, CORAL)
        arrow(c, cx - 68, ky, cx - 37, ky, CORAL)
    else:
        arrow(c, cx - 146, ky, cx - 37, ky, CORAL)
    fx = cx + 92
    line(c, cx, top + 34, fx, top + 34); line(c, fx, top + 34, fx, top + 140); arrow(c, fx, top + 140, cx + 12, top + 140)
    line(c, cx, top + 96, cx, top + 128)
    (add_box if add else xor)(c, cx, top + 140)
    arrow(c, cx, top + 150, cx, top + 186)
    text(c, cx, top + 204, 'Hᵢ', 17, True, INK, True)
    if add:
        text(c, cx + 20, top + 163, o.get('add_note', 'addition modulo 2³²'), 12, False, CORAL)
    return top + 212


# ---------------------------------------------------------------- SHA step function
def steps(c, o, w):
    """Inside a SHA compression function: expanded words feed a chain of steps, then the feed-forward addition."""
    labels = o.get('steps', ['step 0', 'step 1', '…', 'step 63'])
    words = o.get('words', ['W₀', 'W₁', '', 'W₆₃'])
    hw, sw, dotw, aw, ow = 86, 84, 60, 20, 70
    total = hw + sw * (len(labels) - 1) + dotw + aw + ow
    gap = (w - total) / (len(labels) + 2)
    y, bh = 62, 40; mid = y + bh / 2
    labelled(c, hw / 2, y, 'Hᵢ₋₁', hw, bh, LIGHT, INK, 15)
    x = hw; xs = []
    for lab, word in zip(labels, words):
        x0 = x; x += gap
        bwid = dotw if lab == '…' else sw
        cx = x + bwid / 2; xs.append((x, x + bwid))
        if lab == '…':
            line(c, x0, mid, x + bwid, mid, TEAL, 1.6, (2, 4))
            text(c, cx, mid + 6, '…', 20, True, TEAL, True)
        else:
            arrow(c, x0, mid, x, mid)
            labelled(c, cx, y, lab, sw, bh, TEAL, WHITE, 14)
            arrow(c, cx, 34, cx, y)
            text(c, cx + 6, 52, word, 13, True, CORAL)
        x += bwid
    left, right = xs[0][0], xs[-1][1]
    labelled(c, (left + right) / 2, 0, o.get('expand', 'expand the 16 words of block mᵢ into W₀, W₁, …, W₆₃'),
             right - left, 34, PEACH, CORAL, 13)
    x0 = x; x += gap; ax = x + aw / 2
    arrow(c, x0, mid, x, mid)
    add_box(c, ax, mid)
    x += aw; x0 = x; x += gap
    arrow(c, x0, mid, x, mid)
    labelled(c, x + ow / 2, y, 'Hᵢ', ow, bh, NAVY, WHITE, 15)
    ff = y + bh + 22
    line(c, hw / 2, y + bh, hw / 2, ff, CORAL); line(c, hw / 2, ff, ax, ff, CORAL); arrow(c, ax, ff, ax, mid + 11, CORAL)
    text(c, (hw / 2 + ax) / 2, ff + 17, o.get('ff', 'feed-forward: add Hᵢ₋₁ back, word by word, modulo 2³²'), 12,
         False, CORAL, True)
    return ff + 22


def registers(c, o, w):
    """One step as a shift register: top row = old words, bottom row = their new contents."""
    names = o['names']; new = o['new']
    n = len(names); bw = min(92, (w - 20) / n - 12); gap = (w - n * bw) / (n - 1)
    xs = [i * (bw + gap) + bw / 2 for i in range(n)]
    y1, y2 = 0, o.get('height', 96)
    for i, nm in enumerate(names):
        labelled(c, xs[i], y1, nm, bw, 32, LIGHT, INK, 16)
        special = new[i] != names[i - 1] if i else True
        labelled(c, xs[i], y2, new[i], bw, 32, PEACH if special else LIGHT, CORAL if special else INK,
                 13 if len(new[i]) > 3 else 16)
        if i:
            arrow(c, xs[i - 1] + 6, y1 + 32, xs[i] - 6, y2, CORAL if special else TEAL)
    if o.get('caption'):
        text(c, w / 2, y2 + 52, o['caption'], 13, False, MUTED, True)
    return y2 + (58 if o.get('caption') else 36)


# ---------------------------------------------------------------- sponge
def state(c, x, y, sw, rh, ch, label='', dark=False, r_text='r', c_text='c'):
    box(c, x, y, sw, rh, COOL if not dark else colors.HexColor('#3E6A79'), 4)
    box(c, x, y + rh, sw, ch, PALE if not dark else DARKCARD, 4)
    text(c, x + sw / 2, y + rh / 2 + 5, r_text, 14, True, INK if not dark else WHITE, True)
    text(c, x + sw / 2, y + rh + ch / 2 + 5, c_text, 13, False, MUTED if not dark else COOL, True)
    if label:
        text(c, x + sw / 2, y + rh + ch + 18, label, 13, True, TEAL, True)


def sponge(c, o, w):
    """S0 -> (xor P0) -> f -> S1 -> (xor P1) -> f -> S2 ... S_final -> digest from the rate."""
    blocks = o.get('blocks', ['P₀', 'P₁'])
    sw, rh, ch, fw = 56, 44, 26, 92
    # Share spare width across the XOR and permutation connections.
    spacing = ((w - 2 * sw - 70 - 146) / len(blocks) - sw - fw - 20) / 2
    top = 42; mid = top + rh / 2
    cap_mid = top + rh + ch / 2
    x = 0
    state(c, x, top, sw, rh, ch, 'S₀')
    for i, p in enumerate(blocks):
        sx = x + sw; xc = sx + spacing
        arrow(c, sx, mid, xc - 10, mid)
        xor(c, xc, mid)
        labelled(c, xc, 0, p, 44, 28, PEACH, CORAL, 14)
        arrow(c, xc, 28, xc, mid - 10, CORAL)
        fx = xc + spacing
        arrow(c, xc + 10, mid, fx, mid)
        # Capacity bypasses the XOR, but enters the same 1600-bit permutation.
        arrow(c, sx, cap_mid, fx, cap_mid)
        box(c, fx, top, fw, rh + ch, TEAL)
        text(c, fx + fw / 2, top + 30, 'KECCAK-p', 13, True, WHITE, True)
        text(c, fx + fw / 2, top + 48, '[1600,24]', 12, False, WHITE, True)
        x = fx + fw + 20
        arrow(c, fx + fw, mid, x, mid)
        arrow(c, fx + fw, cap_mid, x, cap_mid)
        state(c, x, top, sw, rh, ch, 'S' + '₁₂₃₄₅'[i])
    # dotted continuation, then the final state
    x0 = x + sw; x = x0 + 70
    for y in (mid, cap_mid):
        line(c, x0 + 4, y, x - 4, y, TEAL, 1.6, (2, 4))
    text(c, (x0 + x) / 2, top - 6, 'more blocks', 12, False, MUTED, True)
    state(c, x, top, sw, rh, ch, o.get('final_label', 'S_final'))
    ex = x + sw
    arrow(c, ex, mid, ex + 30, mid, CORAL)
    labelled(c, ex + 30 + 58, mid - 20, o.get('digest_label', 'first d bits'), 116, 40, NAVY, WHITE, 13)
    text(c, 0, top + rh + ch + 34, 'absorbing', 13, True, TEAL)
    text(c, ex + 88, top + rh + ch + 34, 'squeezing', 13, True, CORAL, True)
    return top + rh + ch + 36


def rate_capacity(c, o, w):
    """One 1600-bit state drawn as a bar: rate r and capacity c with their sizes."""
    r, cap = o.get('r', 1088), o.get('c', 512)
    bw = w; rw = bw * r / (r + cap)
    box(c, 0, 0, rw, 44, COOL, 4); box(c, rw, 0, bw - rw, 44, PALE, 4)
    text(c, rw / 2, 28, f'rate r = {r} bits', 15, True, INK, True)
    text(c, rw + (bw - rw) / 2, 28, f'capacity c = {cap} bits', 14, False, INK, True)
    text(c, 0, 66, 'Message blocks are XORed in here, and the digest is read here.', 13, False, MUTED)
    text(c, bw, 66, 'Never read or written directly.', 13, False, MUTED, right=True)
    return 72


# ---------------------------------------------------------------- Keccak state
def grid(c, x0, y0, cell, marks=None, star=False, cols_hi=(), axis=True, dark=False, row_hi=()):
    marks = dict(marks or {})
    if star and not dark:
        marks.setdefault((0, 0), '')
    if axis:
        text(c, x0 + 2.5 * cell, y0 - 22, 'x →', 12, False, MUTED if not dark else COOL, True)
        for i in range(5):
            text(c, x0 + i * cell + cell / 2, y0 - 6, str(i), 12, False, MUTED if not dark else COOL, True)
            text(c, x0 - 10, y0 + i * cell + cell / 2 + 4, str(i), 12, False, MUTED if not dark else COOL, True)
        text(c, x0 - 30, y0 + 2.5 * cell + 4, 'y ↓', 12, False, MUTED if not dark else COOL, True)
    for xx in range(5):
        for yy in range(5):
            fill = LIGHT if not dark else DARKCARD
            if xx in cols_hi or yy in row_hi:
                fill = COOL if not dark else colors.HexColor('#3E6A79')
            if (xx, yy) in marks:
                fill = PEACH if not dark else CORAL
            c.setFillColor(fill); c.setStrokeColor(PAPER if not dark else NAVY); c.setLineWidth(1.5)
            c.rect(x0 + xx * cell, -(y0 + yy * cell) - cell, cell, cell, fill=1, stroke=1)
            if (xx, yy) in marks:
                text(c, x0 + xx * cell + cell / 2, y0 + yy * cell + cell / 2 + 5, marks[(xx, yy)], 13, True,
                     CORAL if not dark else WHITE, True)
    if star:
        text(c, x0 + cell / 2, y0 + cell / 2 + 6, '★', 15, False, CORAL if not dark else WHITE, True)


def keccak_state(c, o, w):
    """Use coral for a selected lane or row, and blue for related lanes."""
    cell = o.get('cell', 34)
    x0 = o.get('x0', max(40, (w - 5 * cell) / 2)); y0 = 30
    marks = dict(o.get('marks', {}))
    if 'row' in o:
        for x in range(5):
            marks.setdefault((x, o['row']), '')
    if 'lane' in o:
        marks[o['lane']] = 'L'
    grid(c, x0, y0, cell, marks, o.get('star', False), o.get('cols', ()), row_hi=o.get('rows', ()))
    if o.get('caption'):
        text(c, x0 + 2.5 * cell, y0 + 5 * cell + 22, o['caption'], 13, False, MUTED, True)
    return y0 + 5 * cell + (28 if o.get('caption') else 6)


def keccak_box(c, o, w):
    """The 1600-bit state as a 5 x 5 x 64 box in oblique projection: x across, y down, z into the page.
    Highlights the front slice (z = 0) and one lane on the top layer, running back along z."""
    s = o.get('cell', 30); depth = o.get('depth', 150); ang = pi / 6
    dx, dy = depth * cos(ang), -depth * sin(ang)
    x0 = o.get('x0', 44); y0 = 22 - dy
    lane_x = o.get('lane_x', 3)
    segs = 8                                    # depth drawn as 8 segments of 8 bits

    def poly(pts, fill, stroke=PAPER, lw=1.2):
        c.setFillColor(fill); c.setStrokeColor(stroke); c.setLineWidth(lw)
        p = c.beginPath(); p.moveTo(pts[0][0], -pts[0][1])
        for px, py in pts[1:]:
            p.lineTo(px, -py)
        p.close(); c.drawPath(p, fill=1, stroke=1)

    def back(px, py, f):                        # move a front point back by fraction f of the depth
        return px + dx * f, py + dy * f

    # top face: five strips, one per x (the lanes with y = 0), split along z
    for x in range(5):
        for k in range(segs):
            a0, a1 = k / segs, (k + 1) / segs
            pts = [back(x0 + x * s, y0, a0), back(x0 + (x + 1) * s, y0, a0),
                   back(x0 + (x + 1) * s, y0, a1), back(x0 + x * s, y0, a1)]
            poly(pts, PEACH if x == lane_x else COOL)
    # right face: five strips, one per y (the lanes with x = 4)
    for y in range(5):
        for k in range(segs):
            a0, a1 = k / segs, (k + 1) / segs
            xr = x0 + 5 * s
            pts = [back(xr, y0 + y * s, a0), back(xr, y0 + y * s, a1),
                   back(xr, y0 + (y + 1) * s, a1), back(xr, y0 + (y + 1) * s, a0)]
            poly(pts, PALE)
    # front face: the slice z = 0, 25 bits, one per lane
    for y in range(5):
        for x in range(5):
            poly([(x0 + x * s, y0 + y * s), (x0 + (x + 1) * s, y0 + y * s),
                  (x0 + (x + 1) * s, y0 + (y + 1) * s), (x0 + x * s, y0 + (y + 1) * s)],
                 PEACH if (x, y) == (lane_x, 0) else LIGHT, TEAL, 1.0)
    # coordinate labels and axes
    for i in range(5):
        text(c, x0 + (i + .5) * s, y0 + 5 * s + 16, str(i), 12, False, MUTED, True)
        text(c, x0 - 9, y0 + (i + .5) * s + 4, str(i), 12, False, MUTED, True)
    arrow(c, x0, y0 + 5 * s + 26, x0 + 5 * s, y0 + 5 * s + 26, TEAL)
    text(c, x0 + 2.5 * s, y0 + 5 * s + 42, 'x = 0 … 4', 13, True, TEAL, True)
    arrow(c, x0 - 22, y0, x0 - 22, y0 + 5 * s, TEAL)
    text(c, x0 - 26, y0 + 2.5 * s + 4, 'y', 13, True, TEAL, right=True)
    zb = (x0 + 5 * s + 8, y0 + 5 * s + 8)
    arrow(c, zb[0], zb[1], zb[0] + dx * .8, zb[1] + dy * .8, TEAL)
    text(c, zb[0] + 18, zb[1] + 26, 'z = 0 … 63', 13, True, TEAL)
    text(c, zb[0] + 18, zb[1] + 40, 'into the page', 12, False, TEAL)
    # outline the highlighted lane: its front cell and its strip on the top face
    c.setStrokeColor(CORAL); c.setLineWidth(2); c.setFillColor(PAPER)
    p = c.beginPath()
    for i, (px, py) in enumerate([(x0 + lane_x * s, y0 + s), (x0 + lane_x * s, y0), back(x0 + lane_x * s, y0, 1),
                                  back(x0 + (lane_x + 1) * s, y0, 1), (x0 + (lane_x + 1) * s, y0),
                                  (x0 + (lane_x + 1) * s, y0 + s)]):
        (p.moveTo if i == 0 else p.lineTo)(px, -py)
    p.close(); c.drawPath(p, fill=0, stroke=1)
    line(c, x0 + lane_x * s, y0, x0 + (lane_x + 1) * s, y0, CORAL, 2)
    # callouts
    lx, ly = back(x0 + (lane_x + .5) * s, y0, .6)
    lab = (x0 + 5 * s + dx + 12, y0 + dy + 10)
    line(c, lx, ly, lab[0] - 6, lab[1] - 4, CORAL, 1.2)
    text(c, lab[0], lab[1], f'lane A[{lane_x}, 0]', 13, True, CORAL)
    text(c, lab[0], lab[1] + 16, '64 bits along z', 12, False, CORAL)
    text(c, x0 - 30, y0 + 5 * s + 66, 'Front face: the slice z = 0, one bit from each lane.', 12, False, MUTED)
    return y0 + 5 * s + 72


def lane_roles(c, o, w):
    """The 5 x 5 lane grid coloured by role in the sponge: rate lanes, capacity lanes, digest lanes outlined."""
    cell = o.get('cell', 46); x0 = o.get('x0', 40); y0 = 26
    rate, cap, digest = set(o['rate']), set(o['cap']), set(o['digest'])
    for x in range(5):
        text(c, x0 + (x + .5) * cell, y0 - 8, str(x), 12, False, MUTED, True)
    text(c, x0 + 2.5 * cell, y0 - 22, 'x →', 12, True, TEAL, True)
    for y in range(5):
        text(c, x0 - 10, y0 + (y + .5) * cell + 4, str(y), 12, False, MUTED, True)
        for x in range(5):
            i = 5 * y + x; cx, cy = x0 + x * cell, y0 + y * cell
            fill, fg = (COOL, INK) if (x, y) in rate else (DARKCARD, WHITE)
            box(c, cx + 2, cy + 2, cell - 4, cell - 4, fill, 4)
            text(c, cx + cell / 2, cy + cell / 2 + 5, str(i), 13, True, fg, True)
            if (x, y) in digest:
                c.setStrokeColor(CORAL); c.setLineWidth(2.4)
                c.roundRect(cx + 2, -(cy + cell - 2), cell - 4, cell - 4, 4, fill=0, stroke=1)
    text(c, x0 - 24, y0 + 2.5 * cell + 4, 'y', 12, True, TEAL, right=True)
    ly = y0 + 5 * cell + 22
    for k, (fill, stroke, label) in enumerate([(COOL, None, 'rate'), (DARKCARD, None, 'capacity'),
                                                (PAPER, CORAL, 'digest')]):
        lx = x0 + k * 82
        box(c, lx, ly - 11, 14, 14, fill, 3)
        if stroke:
            c.setStrokeColor(stroke); c.setLineWidth(2); c.roundRect(lx, -(ly + 3), 14, 14, 3, fill=0, stroke=1)
        text(c, lx + 20, ly, label, 12, False, INK)
    return ly + 10


def pi_move(c, o, w):
    cell = o.get('cell', 28)
    src, dst = o['src'], o['dst']
    x1, x2 = w * .25 - 2.5 * cell, w * .75 - 2.5 * cell
    y = 52
    text(c, x1 + 2.5 * cell, 13, f'Before π   A[{src[0]},{src[1]}]', 14, True, INK, True)
    text(c, x2 + 2.5 * cell, 13, f'After π   B[{dst[0]},{dst[1]}]', 14, True, INK, True)
    grid(c, x1, y, cell, {src: 'L'})
    grid(c, x2, y, cell, {dst: 'L'})
    arrow(c, x1 + 5 * cell + 22, y + (src[1] + .5) * cell,
          x2 - 60, y + (dst[1] + .5) * cell, TEAL, 2.4)
    return y + 5 * cell + 6


def columns(c, o, w):
    """theta: five column parities with the updated column and its two neighbours marked."""
    target = o.get('x', 2)
    left, right = (target - 1) % 5, (target + 1) % 5
    cell = min(28, (w - 44) / 5)
    x0 = o.get('x0', 0) + (w - 5 * cell) / 2
    grid(c, x0, 30, cell, {(target, y): '' for y in range(5)}, cols_hi=(left, right))
    y = 30 + 5 * cell + 18
    legend(c, w / 2, y, [(COOL, f'Parities C[{left}] and C[{right}]')])
    legend(c, w / 2, y + 22, [(PEACH, f'XOR D[{target}] into column {target}')])
    return y + 30


def legend(c, cx, y, items, size=13):
    """Centred key with one square per label."""
    swatch, gap = 13, 18
    widths = [swatch + 7 + width(label, size) for _, label in items]
    x = cx - (sum(widths) + gap * (len(items) - 1)) / 2
    for (color, label), item_width in zip(items, widths):
        box(c, x, y - 11, swatch, swatch, color, radius=0)
        text(c, x + swatch + 7, y, label, size)
        x += item_width + gap


def avalanche(c, o, w):
    """Two SHA-256 digests and their XOR in display order, high bit first."""
    from hash_examples import CHECK_A, CHECK_B, CHECK_DIGESTS, CHECK_BITS

    a, b = (int(digest, 16) for digest in CHECK_DIGESTS)
    panels = [(CHECK_A, a, TEAL, ('0', '1')),
              (CHECK_B, b, TEAL, ('0', '1')),
              (f'{CHECK_BITS} bits changed ({CHECK_BITS / 256:.2%})', a ^ b, CORAL, ('Same', 'Changed'))]
    cell = 13
    top = 30
    for j, (heading, value, ink, labels) in enumerate(panels):
        cx = w * (j + .5) / 3
        text(c, cx, 17, heading, 16, True, INK, True)
        for i, bit in enumerate(f'{value:0256b}'):
            row, col = divmod(i, 16)
            x = cx + (col - 8) * cell
            box(c, x, top + row * cell, cell - 1, cell - 1, ink if bit == '1' else PALE, radius=0)
        legend(c, cx, 260, [(PALE, labels[0]), (ink, labels[1])], size=14)
    return 268


def flow(c, o, w):
    """A row of boxes joined by arrows: items = [(title, detail)], accent = index to colour."""
    items = o['items']; n = len(items); gap = 34
    bw = (w - gap * (n - 1)) / n; bh = o.get('h', 74)
    for i, (title, detail) in enumerate(items):
        x = i * (bw + gap)
        hi = i in o.get('accent', ())
        box(c, x, 0, bw, bh, PEACH if hi else LIGHT)
        text(c, x + bw / 2, 26, title, 14, True, CORAL if hi else INK, True)
        for j, d in enumerate(detail.split('\n') if detail else []):
            text(c, x + bw / 2, 48 + j * 17, d, 13, False, INK, True, mono=o.get('mono', False))
        if i < n - 1:
            arrow(c, x + bw + 4, bh / 2, x + bw + gap - 4, bh / 2)
    return bh + 4


def draw(c, name, options, x, y, w):
    c.saveState(); c.translate(x, y)
    try:
        fn = {'chain': chain, 'bits': bits, 'compression': compression, 'registers': registers, 'sponge': sponge,
              'rate_capacity': rate_capacity, 'keccak_state': keccak_state, 'pi_move': pi_move, 'columns': columns,
              'flow': flow, 'avalanche': avalanche, 'steps': steps,
              'keccak_box': keccak_box, 'lane_roles': lane_roles}[name]
        return fn(c, options, w)
    finally:
        c.restoreState()


def cover_art(c, x, y, cell=40):
    """A dark 5 x 5 Keccak state with the lane A[0,0] starred and one column lit, for the cover."""
    c.saveState(); c.translate(x, y)
    grid(c, 0, 0, cell, {(2, 3): ''}, True, cols_hi=(1,), axis=False, dark=True)
    c.restoreState()
