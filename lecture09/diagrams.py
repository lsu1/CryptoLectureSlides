"""Vector teaching diagrams for the MH6003 PDF renderer.

Coordinates are in points from a diagram’s top left, with y increasing downwards.
The public draw() interface follows the Lecture 07 renderer. Each diagram is
self-contained so a single lecture can be built from its own source bundle.
"""
from math import atan2, cos, sin, pi
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics

NAVY, TEAL, CORAL, INK, PAPER, LIGHT, COOL, PEACH, MUTED, STROKE, DARK = (
    colors.HexColor('#' + s) for s in
    ('132B3C', '087E83', 'D85C36', '183342', 'F6F4EE', 'E5EEED', 'C2DBDC',
     'F6D9CE', '536875', 'ADC6C6', '244657')
)
WHITE = colors.white
HOT = colors.HexColor('#A83F1C')


def text(c, x, y, s, size=15, color=INK, bold=False, limit=None):
    """Write centred type and catch unintended overflow during the build."""
    face = 'Bold' if bold else 'Sans'
    if limit is not None and pdfmetrics.stringWidth(s, face, size) > limit:
        raise ValueError(f'{s!r} exceeds {limit} pt')
    c.setFont(face, size)
    c.setFillColor(color)
    c.drawCentredString(x, -y - size * .34, s)


def line(c, x1, y1, x2, y2, color=TEAL, weight=1.8):
    c.setStrokeColor(color)
    c.setLineWidth(weight)
    c.line(x1, -y1, x2, -y2)


def arrow(c, *pts, color=TEAL, weight=1.8):
    for a, b in zip(pts, pts[1:]):
        line(c, *a, *b, color, weight)
    (x0, y0), (x, y) = pts[-2:]
    angle = atan2(y - y0, x - x0)
    for side in (-1, 1):
        theta = angle + side * pi / 6
        line(c, x, y, x - 7 * cos(theta), y - 7 * sin(theta), color, weight)


def box(c, x, y, w, h, fill, r=6):
    c.setFillColor(fill)
    c.roundRect(x - w / 2, -y - h / 2, w, h, r, stroke=0, fill=1)


def node(c, x, y, w, label, detail=None, fill=LIGHT, h=None, size=16):
    """One computational node with an optional secondary line."""
    h = h or (62 if detail else 42)
    box(c, x, y, w, h, fill)
    dark = fill in (TEAL, NAVY, DARK, CORAL)
    text(c, x, y - (11 if detail else 0), label, size,
         WHITE if dark else INK, True, limit=w - 12)
    if detail:
        text(c, x, y + 12, detail, 14, WHITE if dark else INK, limit=w - 12)


def draw(c, name, options, x, y, w):
    c.saveState()
    try:
        c.translate(x, y)
        c.scale(w / 856, w / 856)
        c.setLineCap(1)
        c.setLineJoin(1)
        return FIGURES[name](c, **options) * w / 856
    finally:
        c.restoreState()


def cycle(c, vals, cx, cy, r, title, dark=False):
    """Clockwise powers, always starting at the identity."""
    points = [(cx + r * sin(i * 2 * pi / len(vals)), cy - r * cos(i * 2 * pi / len(vals)))
              for i in range(len(vals))]
    for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
        a = atan2(y1 - y0, x1 - x0)
        dx, dy = 22 * cos(a), 22 * sin(a)
        arrow(c, (x0 + dx, y0 + dy), (x1 - dx, y1 - dy), color=COOL if dark else TEAL, weight=2)
    for (x, y), value in zip(points, vals):
        c.setFillColor(CORAL if value == 1 else DARK if dark else TEAL)
        c.circle(x, -y, 18, fill=1, stroke=0)
        text(c, x, y, str(value), 17, WHITE, True)
    text(c, cx, cy, title, 19, WHITE if dark else INK, True)


def cycles(c):
    cycle(c, [1, 2, 4], 118, 116, 80, '× 2')
    cycle(c, [1, 3, 2, 6, 4, 5], 551, 102, 78, '× 3')
    line(c, 428, 18, 428, 187, STROKE, 1.2)
    for x, size, label in [(302, 3, 'Three residues'), (755, 6, 'All six residues')]:
        text(c, x, 87, f'Order {size}', 20, TEAL, True)
        text(c, x, 116, label, 16)
    return 205


def orbit(c):
    """Powers run in exponent order, with all other units listed below."""
    powers = [pow(2, i, 23) for i in range(11)]
    other = sorted(set(range(1, 23)) - set(powers))
    text(c, 428, 11, 'Multiply by 2 modulo 23 to move one place right.', 15, TEAL, True)
    for i, v in enumerate(powers):
        x = 48 + 76 * i
        node(c, x, 58, 48, str(v), fill=TEAL if i else NAVY, size=17, h=39)
        if i < 10:
            arrow(c, (x + 27, 58), (x + 49, 58))
        node(c, x, 159, 48, str(other[i]), fill=LIGHT, size=16, h=36)
    arrow(c, (808, 81), (808, 98), (48, 98), (48, 81))
    text(c, 428, 120, 'The other 11 nonzero residues lie outside this subgroup.', 15, MUTED)
    return 180


def public(c):
    node(c, 115, 39, 222, 'Public parameters', 'p = 23, q = 11, g = 2', COOL)
    node(c, 115, 121, 222, 'Bob’s private key', 'x = 6', PEACH)
    arrow(c, (230, 39), (262, 39), (262, 63), (297, 63))
    arrow(c, (230, 121), (262, 121), (262, 97), (297, 97), color=CORAL)
    node(c, 411, 80, 220, 'Compute y', '2⁶ mod 23 = 18', NAVY, 80, 18)
    arrow(c, (525, 80), (603, 80))
    node(c, 730, 80, 246, 'Bob publishes y = 18', 'x stays with Bob', TEAL, 80)
    return 160


def shared(c, numeric=False):
    """Sender and recipient compute a common factor without transmitting it."""
    text(c, 162, 14, 'Alice', 18, TEAL, True)
    text(c, 694, 14, 'Bob', 18, TEAL, True)
    node(c, 162, 63, 310, 'y = 18, k = 3' if numeric else 'Public y and fresh secret k',
         '18³ mod 23' if numeric else 'Compute yᵏ', COOL)
    node(c, 694, 63, 310, 'c₁ = 8, x = 6' if numeric else 'Received c₁ and private x',
         '8⁶ mod 23' if numeric else 'Compute c₁ˣ', COOL)
    arrow(c, (162, 98), (162, 143), (313, 143))
    arrow(c, (694, 98), (694, 143), (543, 143))
    node(c, 428, 143, 222, 's = 13' if numeric else 's = yᵏ = c₁ˣ', 'Same group element', NAVY, 69, 18)
    return 184


def cipher(c, symbolic=False):
    """Two paths from k produce the two ciphertext components."""
    node(c, 105, 92, 202, 'Fresh secret k' if symbolic else 'Fresh k = 3',
         'One message only', PEACH, 76)
    arrow(c, (210, 73), (239, 73), (239, 41), (281, 41))
    arrow(c, (210, 111), (239, 111), (239, 143), (281, 143))
    node(c, 391, 41, 212, 'Use the generator g', 'Compute gᵏ' if symbolic else '2³ mod 23 = 8', COOL)
    node(c, 391, 143, 212, 'Use Bob’s public y', 'Compute s = yᵏ' if symbolic else '18³ mod 23 = 13', COOL)
    arrow(c, (501, 41), (634, 41))
    arrow(c, (501, 143), (634, 143))
    text(c, 568, 125, '× m' if symbolic else '× 9 mod 23', 15, HOT, True)
    node(c, 746, 41, 216, 'c₁ = gᵏ' if symbolic else 'c₁ = 8', 'First component', TEAL, 66, 18)
    node(c, 746, 143, 216, 'c₂ = m · s' if symbolic else 'c₂ = 2', 'Second component', NAVY, 66, 18)
    return 184


def recover(c, symbolic=False):
    node(c, 103, 42, 196, 'c₁' if symbolic else 'c₁ = 8', 'First component', TEAL)
    node(c, 103, 142, 196, 'c₂' if symbolic else 'c₂ = 2', 'Second component', NAVY)
    arrow(c, (205, 42), (299, 42))
    text(c, 252, 19, 'Use x' if symbolic else 'Use x = 6', 15, HOT, True)
    node(c, 411, 42, 216, 's = c₁ˣ' if symbolic else '8⁶ mod 23 = 13', 'Shared factor', COOL)
    arrow(c, (523, 42), (614, 42))
    text(c, 569, 19, 'Invert', 15, TEAL, True)
    node(c, 735, 42, 234, 's⁻¹' if symbolic else '13⁻¹ mod 23 = 16', 'Multiplicative inverse', PEACH)
    arrow(c, (735, 77), (735, 106), color=CORAL)
    arrow(c, (205, 142), (614, 142))
    text(c, 410, 122, 'Multiply by s⁻¹' if symbolic else 'Multiply by 16 modulo 23', 15, TEAL, True)
    node(c, 735, 142, 234, 'm = c₂ · s⁻¹' if symbolic else 'm = 9',
         'Recovered message', TEAL, 64, 18)
    return 184


def repeat(c):
    node(c, 94, 90, 180, 'Message m = 9', 'Public key y = 18', LIGHT, 74)
    for y, k, first, s, second, mid in [(42, 3, 8, 13, 2, 73), (138, 4, 16, 4, 13, 107)]:
        assert pow(2, k, 23) == first and pow(18, k, 23) == s and s * 9 % 23 == second
        arrow(c, (188, mid), (210, mid), (210, y), (232, y))
        node(c, 294, y, 116, f'k = {k}', fill=PEACH)
        arrow(c, (356, y), (408, y))
        node(c, 500, y, 176, f's = {s}', f'9 × {s} mod 23 = {second}', COOL)
        arrow(c, (592, y), (651, y))
        node(c, 754, y, 198, f'({first}, {second})', 'Ciphertext', TEAL, 66, 19)
    return 180


def hybrid(c):
    """One-shot HPKE in Base mode, using parallel sender and receiver lanes."""
    for y, party, action, operation, out in [
        (42, 'Alice', 'Encapsulate', 'Seal', 'Ciphertext and tag'),
        (148, 'Bob', 'Decapsulate', 'Open', 'File or FAIL')
    ]:
        text(c, 45, y, party, 17, TEAL, True)
        node(c, 187, y, 178, 'KEM', action, NAVY, 66)
        arrow(c, (280, y), (389, y))
        text(c, 334, y - 17, 'Secret', 14, HOT, True)
        node(c, 485, y, 184, 'KDF', 'Key schedule', COOL, 66)
        arrow(c, (581, y), (680, y))
        text(c, 631, y - 17, 'Key, nonce', 14, HOT, True)
        node(c, 769, y, 170, f'AEAD {operation}', out, TEAL, 66)
    arrow(c, (187, 79), (187, 111))
    text(c, 220, 94, 'enc', 14, TEAL, True)
    arrow(c, (769, 79), (769, 111))
    text(c, 696, 95, 'Ciphertext', 14, TEAL, True)
    return 190


def curve(c):
    for y, label, names, step, fill in [
        (40, 'Multiplication', ['g', 'g²', 'g³', 'g⁴'], '× g', TEAL),
        (137, 'Point addition', ['G', '2G', '3G', '4G'], '+ G', NAVY)
    ]:
        text(c, 89, y, label, 18, INK, True)
        for i, name in enumerate(names):
            x = 242 + i * 186
            node(c, x, y, 108, name, fill=fill, h=51, size=20)
            if i < 3:
                arrow(c, (x + 58, y), (x + 128, y))
                text(c, x + 93, y - 19, step, 16, HOT, True)
    return 177


def cover(c):
    """The opening cycle returns in the section on generators."""
    c.saveState()
    c.translate(775, 368)
    c.setLineCap(1)
    cycle(c, [1, 3, 2, 6, 4, 5], 0, 0, 69, '× 3', dark=True)
    text(c, 0, 20, 'mod 7', 13, COOL, True)
    c.restoreState()


FIGURES = {'cycles': cycles, 'orbit': orbit, 'public': public, 'shared': shared,
           'cipher': cipher, 'recover': recover, 'repeat': repeat, 'hybrid': hybrid,
           'curve': curve}
