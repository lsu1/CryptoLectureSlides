"""Vector diagrams for Lecture 07; coordinates are local, measured down from the top.

Primitives and palette match lecture06/hash_diagrams.py: light rounded boxes, teal cipher
boxes and data lines, coral for keys, tags and highlights.
"""
from math import atan2, cos, sin, pi

from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics

NAVY = colors.HexColor('#132B3C'); TEAL = colors.HexColor('#087E83'); CORAL = colors.HexColor('#D85C36')
LIGHT = colors.HexColor('#E5EEED'); INK = colors.HexColor('#183342'); MUTED = colors.HexColor('#536875')
PAPER = colors.HexColor('#F6F4EE'); WHITE = colors.white; PALE = colors.HexColor('#CFDFDE')
PEACH = colors.HexColor('#F6D9CE'); DARKCARD = colors.HexColor('#244657'); COOL = colors.HexColor('#C2DBDC')
GREEN = colors.HexColor('#DDEBD6')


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


def path(c, pts, color=TEAL, width_=1.6):
    for (x1, y1), (x2, y2) in zip(pts[:-2], pts[1:-1]):
        line(c, x1, y1, x2, y2, color, width_)
    arrow(c, *pts[-2], *pts[-1], color, width_)


def box(c, x, y, w, h, fill=LIGHT, radius=7):
    c.setFillColor(fill); c.roundRect(x, -y - h, w, h, radius, fill=1, stroke=0)


def labelled(c, cx, y, label, w=96, h=42, fill=LIGHT, fg=INK, size=15, bold=True, mono=False):
    box(c, cx - w / 2, y, w, h, fill)
    text(c, cx, y + h / 2 + size * .35, label, size, bold, fg, True, mono)


def xor(c, cx, cy, r=9, color=TEAL):
    c.setStrokeColor(color); c.setLineWidth(1.6); c.setFillColor(PAPER)
    c.circle(cx, -cy, r, stroke=1, fill=1)
    line(c, cx - r, cy, cx + r, cy, color); line(c, cx, cy - r, cx, cy + r, color)


def mul(c, cx, cy, r=9, color=CORAL):
    """Multiplication by H: a circle with a cross."""
    c.setStrokeColor(color); c.setLineWidth(1.6); c.setFillColor(PAPER)
    c.circle(cx, -cy, r, stroke=1, fill=1)
    d = r * .62
    line(c, cx - d, cy - d, cx + d, cy + d, color); line(c, cx - d, cy + d, cx + d, cy - d, color)


# ---------------------------------------------------------------- CBC-MAC chains
def chain_row(c, y0, w, o):
    """One CBC-MAC chain at height y0. Returns the height used."""
    blocks = o['blocks']; n = len(blocks)
    left = o.get('left', 40); right = o.get('right', 30)
    step = (w - left - right) / n
    xs = [left + step * (i + .5) for i in range(n)]
    small = o.get('compact', False)
    bh, bw = (22 if small else 26), min(step - 14, 112)
    xy, ey, eh = (y0 + 38, y0 + 52, 28) if small else (y0 + 46, y0 + 64, 34)
    hi = set(o.get('hi', ()))
    for i, (label, cx) in enumerate(zip(blocks, xs)):
        labelled(c, cx, y0, label, bw, bh, PEACH if i in hi else LIGHT, CORAL if i in hi else INK, 13)
        arrow(c, cx, y0 + bh, cx, xy - 9)
        xor(c, cx, xy)
        arrow(c, cx, xy + 9, cx, ey)
        labelled(c, cx, ey, o.get('cipher', 'Eₖ'), 54, eh, TEAL, WHITE, 14)
        if i < n - 1:
            nx = xs[i + 1]
            path(c, [(cx, ey + eh), (cx, ey + eh + 10), ((cx + nx) / 2, ey + eh + 10), ((cx + nx) / 2, xy), (nx - 9, xy)])
        if i in o.get('taps', {}):
            text(c, cx + 8, ey + eh + 26, o['taps'][i], 13, True, CORAL)
    # IV into the first XOR
    text(c, xs[0] - 34, xy + 5, o.get('iv', '0'), 14, True, INK, True)
    arrow(c, xs[0] - 26, xy, xs[0] - 9, xy)
    # subkey into the last XOR (CMAC)
    if o.get('subkey'):
        kx = xs[-1] + 40
        labelled(c, kx, xy - 12, o['subkey'], 34, 24, CORAL, WHITE, 12)
        arrow(c, kx - 17, xy, xs[-1] + 9, xy, CORAL)
    # tag
    drop = 12 if small else 18
    arrow(c, xs[-1], ey + eh, xs[-1], ey + eh + drop, CORAL)
    text(c, xs[-1] + (22 if small else 0), ey + eh + drop + (2 if small else 16), o.get('tag', 'tag'), 14, True, CORAL,
         True)
    if o.get('caption'):
        text(c, 0, y0 + 16, o['caption'], 13, True, TEAL)
    return ey + eh + (24 if small else 40) - y0


def cbc_rows(c, o, w):
    y = 0
    for row in o['rows']:
        y += chain_row(c, y, w, row) + o.get('gap', 8)
    return y - o.get('gap', 8)


# ---------------------------------------------------------------- flows
def flow(c, o, w):
    """A row of boxes joined by arrows: items = [(title, detail)], accent = indices in coral."""
    items = o['items']; n = len(items); gap = o.get('gap', 30)
    bw = (w - gap * (n - 1)) / n; bh = o.get('h', 74)
    for i, (title, detail) in enumerate(items):
        x = i * (bw + gap)
        hi = i in o.get('accent', ()); dark = i in o.get('dark', ())
        box(c, x, 0, bw, bh, NAVY if dark else PEACH if hi else LIGHT)
        fg = WHITE if dark else CORAL if hi else INK
        text(c, x + bw / 2, 26 if detail else bh / 2 + 5, title, 14, True, fg, True)
        for j, d in enumerate(detail.split('\n') if detail else []):
            text(c, x + bw / 2, 48 + j * 17, d, 13, False, WHITE if dark else INK, True, mono=o.get('mono', False))
        if i < n - 1:
            arrow(c, x + bw + 4, bh / 2, x + bw + gap - 4, bh / 2)
    return bh + 4


def segments(c, o, w):
    """A bar of labelled segments: [(label, weight, kind)] with captions below."""
    segs = o['segs']; total = sum(s[1] for s in segs); h = o.get('h', 40)
    fills = {'ad': COOL, 'ct': PEACH, 'pad': colors.HexColor('#EFF2EF'), 'len': PALE, 'tag': CORAL, 'hdr': COOL,
             'msg': LIGHT}
    x = 0
    for label, weight, kind, *cap in segs:
        sw = w * weight / total
        box(c, x + 1, 0, sw - 2, h, fills[kind], 4)
        text(c, x + sw / 2, h / 2 + 5, label, 13, True, WHITE if kind == 'tag' else INK, True)
        if cap and cap[0]:
            text(c, x + sw / 2, h + 18, cap[0], 12, False, MUTED, True)
        x += sw
    return h + (24 if any(len(s) > 3 and s[3] for s in segs) else 4)


def mac_flow(c, o, w):
    """Sender computes the tag; receiver recomputes and compares."""
    bw, bh = 150, 52
    text(c, 0, 12, 'Sender', 13, True, TEAL)
    text(c, w, 12, 'Receiver', 13, True, TEAL, right=True)
    # sender
    labelled(c, 50, 30, 'M', 64, 34, LIGHT, INK, 15)
    labelled(c, 50, 84, 'K', 64, 34, CORAL, WHITE, 15)
    labelled(c, 200, 44, 'MAC', 100, bh, TEAL, WHITE, 16)
    arrow(c, 82, 47, 150, 60); arrow(c, 82, 101, 150, 84, CORAL)
    arrow(c, 250, 70, 300, 70, CORAL)
    labelled(c, 340, 53, 'tag', 76, 34, PEACH, CORAL, 15)
    # channel
    mid = w / 2 + 40
    arrow(c, 380, 70, mid + 16, 70)
    text(c, (380 + mid) / 2 + 8, 60, 'send (M, tag)', 13, False, MUTED, True)
    # receiver
    rx = mid + 16
    labelled(c, rx + 70, 44, 'MAC with K', 136, bh, TEAL, WHITE, 14)
    arrow(c, rx + 138, 70, rx + 168, 70)
    labelled(c, rx + 222, 44, 'equal?', 104, bh, PEACH, CORAL, 15)
    text(c, rx + 222, 120, 'accept if the', 12, False, MUTED, True)
    text(c, rx + 222, 136, 'tags match', 12, False, MUTED, True)
    return 140


def hmac_diagram(c, o, w):
    """Inner and outer hash of HMAC."""
    rows = [('K′ ⊕ ipad', 'M', 'w'), ('K′ ⊕ opad', 'w', 'HMAC tag')]
    y = 0
    for i, (k, m, out) in enumerate(rows):
        box(c, 0, y, 150, 38, PEACH); text(c, 75, y + 25, k, 14, True, CORAL, True)
        box(c, 152, y, 150 if i == 0 else 90, 38, LIGHT); text(c, 152 + (75 if i == 0 else 45), y + 25, m, 14, True, INK, True)
        end = 152 + (150 if i == 0 else 90)
        arrow(c, end + 6, y + 19, end + 46, y + 19)
        labelled(c, end + 104, y - 2, 'Hash', 116, 42, TEAL, WHITE, 15)
        arrow(c, end + 162, y + 19, end + 202, y + 19, CORAL)
        text(c, end + 210, y + 25, out, 15, True, CORAL)
        y += 62
    # w feeds the second row
    path(c, [(394 + 210 + 10, 30), (394 + 210 + 10, 46), (152 + 45, 46), (152 + 45, 62)], CORAL)
    return y - 18


def extension(c, o, w):
    """Length extension: the tag of K‖M‖p is a chaining value; continue with x."""
    y = 52
    labelled(c, 30, y, 'IV', 56, 36, CORAL, WHITE, 14)
    xs = [190, 470]
    labels = ['K ∥ M ∥ p', 'x ∥ p′']
    prev = 58
    for i, (cx, lab) in enumerate(zip(xs, labels)):
        arrow(c, prev, y + 18, cx - 30, y + 18)
        labelled(c, cx, y, 'f', 60, 36, TEAL, WHITE, 16)
        labelled(c, cx, 0, lab, 150 if i == 0 else 110, 30, LIGHT if i == 0 else PEACH, INK if i == 0 else CORAL, 14)
        arrow(c, cx, 30, cx, y)
        prev = cx + 30
    # first tag
    text(c, 330, y + 12, 'tag = Hash(K ∥ M)', 13, True, CORAL, True)
    text(c, 330, y + 30, 'known to the attacker', 12, False, MUTED, True)
    arrow(c, 500, y + 18, 560, y + 18, CORAL)
    text(c, 566, y + 24, 'forged tag = Hash(K ∥ M ∥ p ∥ x)', 14, True, CORAL)
    text(c, 0, y + 64, 'The attacker never needs K: the known tag is the chaining value from which the hash continues.', 13,
         False, MUTED)
    return y + 70


def aead_io(c, o, w):
    ins = [('Key K', CORAL, WHITE), ('Nonce N', LIGHT, INK), ('Associated data A', COOL, INK), ('Plaintext P', LIGHT, INK)]
    y = 0
    for lab, fill, fg in ins:
        labelled(c, 100, y, lab, 200, 34, fill, fg, 14)
        arrow(c, 204, y + 17, 300, 78 + (y - 63) * .25)
        y += 42
    labelled(c, 380, 46, 'AEAD.Enc', 150, 70, NAVY, WHITE, 17)
    arrow(c, 460, 66, 540, 40); arrow(c, 460, 96, 540, 112, CORAL)
    labelled(c, 620, 22, 'Ciphertext C', 160, 36, LIGHT, INK, 14)
    labelled(c, 620, 96, 'Tag T', 160, 36, PEACH, CORAL, 14)
    return 170


def ctr(c, o, w):
    """GCM counter-mode encryption columns."""
    cols = o.get('cols', [('CTR₁', 'P₁', 'C₁'), ('CTR₂', 'P₂', 'C₂'), ('CTRₘ', 'Pₘ*', 'Cₘ*')])
    n = len(cols); step = w / n
    k = .8 if o.get('compact') else 1
    for i, (ctr_l, p, cc) in enumerate(cols):
        cx = step * (i + .5)
        labelled(c, cx, 0, ctr_l, 90, 30 * k, LIGHT, INK, 14)
        arrow(c, cx, 30 * k, cx, 44 * k)
        labelled(c, cx, 44 * k, 'AESₖ', 90, 32 * k, TEAL, WHITE, 14)
        arrow(c, cx, 76 * k, cx, 92 * k)
        xor(c, cx, 101 * k)
        labelled(c, cx + 80, 101 * k - 14, p, 56, 28, LIGHT, INK, 13)
        arrow(c, cx + 52, 101 * k, cx + 9, 101 * k)
        arrow(c, cx, 101 * k + 9, cx, 128 * k)
        labelled(c, cx, 128 * k, cc, 70, 30 * k, PEACH, CORAL, 14)
        if i == n - 2:
            text(c, (cx + step * (i + 1.5)) / 2 + 20, 106 * k, '…', 20, True, TEAL, True)
    return 162 * k


def ghash_chain(c, o, w):
    """Y0 -> xor X1 -> xH -> Y1 -> xor X2 -> xH -> ... -> S."""
    xs = o.get('xs', ['X₁', 'X₂', 'Xₘ'])
    sub = xs[-1][-1]
    y = 46
    labelled(c, 26, y - 16, 'Y₀ = 0', 70, 32, LIGHT, INK, 13)
    x = 62
    unit = (w - 160) / len(xs)
    lead = unit * .25
    for i, lab in enumerate(xs):
        xc = x + (30 if i == 0 else lead)
        arrow(c, x, y, xc - 9, y)
        if i:
            text(c, x + lead / 2 - 4, y - 8, 'Y₁' if i == 1 else f'Y{sub}₋₁', 13, True, TEAL, True)
        xor(c, xc, y)
        labelled(c, xc, 0, lab, 46, 26, PEACH if i == len(xs) - 1 and o.get('last_len') else LIGHT, INK, 13)
        arrow(c, xc, 26, xc, y - 9)
        mx = xc + unit * .32
        arrow(c, xc + 9, y, mx - 9, y)
        mul(c, mx, y)
        text(c, mx, y + 28, '· H', 13, True, CORAL, True)
        x = mx + 9
    arrow(c, x, y, x + 40, y)
    labelled(c, x + 76, y - 18, f'S = Y{sub}', 70, 36, NAVY, WHITE, 13)
    return y + 40


def branch(c, o, w):
    """Authenticated decryption: compute T', compare; valid -> P, invalid -> FAIL."""
    items = [('Receive', 'N, A, C, T'), ('Recompute', 'T′ from N, A, C'), ('Compare', 'T′ and T')]
    bw, gap = 150, 30
    for i, (t, d) in enumerate(items):
        x = i * (bw + gap)
        box(c, x, 0, bw, 66, LIGHT)
        text(c, x + bw / 2, 26, t, 14, True, INK, True); text(c, x + bw / 2, 48, d, 13, False, INK, True)
        arrow(c, x + bw + 4, 33, x + bw + gap - 4, 33)
    x = 3 * (bw + gap)
    labelled(c, x + 60, 12, 'Valid?', 120, 42, PEACH, CORAL, 15)
    arrow(c, x + 124, 33, x + 160, 33, TEAL)
    labelled(c, x + 230, 12, 'return P', 130, 42, GREEN, INK, 14)
    text(c, x + 142, 26, 'yes', 12, True, TEAL, True)
    arrow(c, x + 60, 54, x + 60, 84, CORAL)
    text(c, x + 76, 74, 'no', 12, True, CORAL)
    labelled(c, x + 60, 84, 'FAIL', 100, 34, CORAL, WHITE, 15)
    return 122


def gcm_flow(c, o, w):
    """The complete AES-GCM data flow: counter-mode columns above, the GHASH chain below."""
    h1 = ctr(c, {'compact': True}, w)
    text(c, w, 20, 'parallel', 13, True, TEAL, right=True)
    top = h1 + 8
    c.saveState(); c.translate(0, -top)
    h2 = ghash_chain(c, {'xs': ['X₁', 'X₂', 'Xₙ'], 'last_len': True}, w)
    c.restoreState()
    text(c, w, top + 50, 'sequential', 13, True, TEAL, right=True)
    return top + h2


def draw(c, name, options, x, y, w):
    c.saveState(); c.translate(x, y)
    try:
        fn = {'cbc_rows': cbc_rows, 'flow': flow, 'segments': segments, 'mac_flow': mac_flow, 'hmac': hmac_diagram,
              'extension': extension, 'aead': aead_io, 'ctr': ctr, 'ghash': ghash_chain, 'branch': branch,
              'gcm_flow': gcm_flow}[name]
        return fn(c, options, w)
    finally:
        c.restoreState()


def cover_art(c, x, y, scale=1.0):
    """A dark CBC-MAC chain ending in a coral tag, for the cover."""
    c.saveState(); c.translate(x, y); c.scale(scale, scale)
    for i in range(3):
        cx = 30 + i * 96
        c.setFillColor(DARKCARD); c.roundRect(cx - 26, -(20) - 26, 52, 26, 5, fill=1, stroke=0)
        line(c, cx, 46, cx, 74, COOL)
        c.setStrokeColor(COOL); c.setLineWidth(1.6); c.setFillColor(NAVY); c.circle(cx, -84, 9, stroke=1, fill=1)
        line(c, cx - 9, 84, cx + 9, 84, COOL); line(c, cx, 75, cx, 93, COOL)
        line(c, cx, 93, cx, 108, COOL)
        c.setFillColor(TEAL); c.roundRect(cx - 28, -108 - 38, 56, 38, 6, fill=1, stroke=0)
        text(c, cx, 133, 'Eₖ', 15, True, WHITE, True)
        if i < 2:
            nx = cx + 96
            line(c, cx, 146, cx, 160, COOL); line(c, cx, 160, cx + 48, 160, COOL)
            line(c, cx + 48, 160, cx + 48, 84, COOL); line(c, cx + 48, 84, nx - 9, 84, COOL)
    line(c, 222, 146, 222, 176, CORAL)
    c.setFillColor(CORAL); c.roundRect(186, -176 - 34, 72, 34, 6, fill=1, stroke=0)
    text(c, 222, 198, 'tag', 16, True, WHITE, True)
    c.restoreState()
