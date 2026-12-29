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


def delivery(c):
    """The key first travels in the opposite direction to the ciphertext."""
    text(c, 116, 13, 'Alice', 18, TEAL, True)
    text(c, 740, 13, 'Bob', 18, TEAL, True)
    node(c, 116, 57, 224, 'Check key ownership')
    node(c, 740, 57, 224, 'Publish public key', fill=COOL)
    arrow(c, (623, 57), (233, 57))
    text(c, 428, 40, 'Bob’s public key', 15, TEAL, True)
    arrow(c, (116, 82), (116, 103))
    node(c, 116, 139, 224, 'Encrypt', 'Use Bob’s public key', TEAL)
    node(c, 740, 139, 224, 'Decrypt', 'Use Bob’s private key', NAVY)
    arrow(c, (233, 139), (623, 139))
    text(c, 428, 121, 'Ciphertext', 16, TEAL, True)
    return 175


def residues(c):
    """CRT grid. The highlighted row and column have one common entry."""
    # The grid shows representatives from 0 to 14 inclusive.
    step = 124
    text(c, 526, 10, 'Remainder modulo 5', 15, TEAL, True)
    text(c, 94, 99, 'Remainder', 15, TEAL, True)
    text(c, 94, 119, 'modulo 3', 15, TEAL, True)
    for col in range(5):
        x = 278 + step * col
        text(c, x, 39, str(col), 16, HOT if col == 3 else INK, True)
    for row in range(3):
        y = 69 + 42 * row
        text(c, 199, y, str(row), 16, HOT if row == 2 else INK, True)
        for col in range(5):
            x = 278 + step * col
            chosen = row == 2 and col == 3
            v = next(i for i in range(15) if i % 3 == row and i % 5 == col)
            box(c, x, y, 120, 38, NAVY if chosen else PEACH if row == 2 or col == 3 else LIGHT, 3)
            text(c, x, y, str(v), 18, WHITE if chosen else INK, chosen)
    return 177


def keys(c):
    """Show the two separate computations for n and the totient."""
    node(c, 99, 92, 192, 'p = 61, q = 53', 'Distinct primes', PEACH, 72)
    arrow(c, (199, 78), (223, 78), (223, 42), (246, 42))
    arrow(c, (199, 106), (223, 106), (223, 142), (246, 142))
    node(c, 353, 42, 206, 'n = 3233', '61 × 53', TEAL, 72)
    node(c, 353, 142, 206, 'φ(n) = 3120', '60 × 52', PEACH, 72)
    arrow(c, (460, 142), (498, 142))
    node(c, 578, 142, 152, 'e = 17', 'Coprime to 3120', COOL, 72)
    arrow(c, (658, 142), (693, 142), color=CORAL)
    node(c, 775, 142, 156, 'd = 2753', '17⁻¹ mod 3120', NAVY, 72)
    arrow(c, (460, 42), (562, 42))
    arrow(c, (578, 102), (578, 83))
    node(c, 709, 42, 286, 'Public key', 'n = 3233, e = 17', TEAL, 72)
    return 185


def roundtrip(c):
    text(c, 428, 15, 'All powers are reduced modulo 3233.', 15, MUTED)
    for x, val, label, fill in [(80, '37', 'Message', LIGHT),
                                 (428, '1350', 'Ciphertext', NAVY),
                                 (776, '37', 'Recovered message', COOL)]:
        node(c, x, 85, 152, val, fill=fill, size=24, h=56)
        text(c, x, 137, label, 14, TEAL, True)
    for a, b, label, exponent, color in [(162, 346, 'Encrypt', 'e = 17', TEAL),
                                          (510, 694, 'Decrypt', 'd = 2753', HOT)]:
        arrow(c, (a, 85), (b, 85), color=color)
        text(c, (a + b) / 2, 63, label, 16, color, True)
        text(c, (a + b) / 2, 107, exponent, 16, INK)
    return 160


def prime(c):
    node(c, 105, 54, 204, 'Secure randomness', 'Library generator', COOL, 76)
    node(c, 335, 54, 182, 'Odd candidate', 'Required bit length', LIGHT, 76)
    node(c, 554, 54, 182, 'Primality tests', 'Library checks', NAVY, 76)
    node(c, 774, 54, 158, 'Accept', 'Probable prime', TEAL, 76)
    arrow(c, (211, 54), (240, 54))
    arrow(c, (430, 54), (459, 54))
    arrow(c, (649, 54), (691, 54))
    text(c, 670, 35, 'Pass', 13, TEAL, True)
    arrow(c, (554, 96), (554, 142), (105, 142), (105, 96), color=HOT)
    text(c, 330, 124, 'If a test fails, draw a fresh candidate.', 14, HOT, True)
    return 160


def oaep(c):
    """Field lengths describe the exact 2048-bit OAEP encoding for a 32-byte key."""
    text(c, 428, 13, 'Encoded message EM  ·  256 bytes', 16, TEAL, True)
    def fields(y, cols):
        x = 0
        for w, name, length, fill in cols:
            node(c, x + w / 2, y, w - 4, name, length, fill, 57)
            x += w
    fields(59, [(112, '00', '1 byte', COOL), (212, 'maskedSeed', '32 bytes', TEAL),
                (532, 'maskedDB', '223 bytes', NAVY)])
    text(c, 428, 114, 'Data block DB before masking  ·  223 bytes', 16, TEAL, True)
    fields(160, [(200, 'lHash', '32 bytes', COOL), (345, 'PS', '158 zero bytes', LIGHT),
                 (110, '01', '1 byte', COOL), (201, 'Key K', '32 bytes', PEACH)])
    return 195


def send(c):
    node(c, 116, 42, 224, 'File P', 'Nonce N and context A')
    node(c, 116, 146, 224, 'Bob’s public key', 'Verified by Alice', COOL)
    node(c, 373, 94, 180, 'Fresh AES key K', fill=PEACH, h=44)
    node(c, 561, 42, 164, 'AES-GCM', fill=TEAL, h=48)
    node(c, 561, 146, 164, 'RSA-OAEP', fill=NAVY, h=48)
    arrow(c, (232, 42), (475, 42))
    arrow(c, (232, 146), (475, 146))
    arrow(c, (373, 68), (373, 58), (475, 58), color=CORAL)
    arrow(c, (373, 120), (373, 130), (475, 130), color=CORAL)
    arrow(c, (647, 42), (677, 42))
    arrow(c, (647, 146), (677, 146))
    node(c, 767, 42, 172, 'C and T', 'Ciphertext and tag', COOL)
    node(c, 767, 146, 172, 'W', 'Wrapped key', COOL)
    return 190


def open_message(c):
    node(c, 112, 39, 218, 'Wrapped key W', fill=COOL, h=48)
    node(c, 112, 150, 218, 'N, A, C and T', 'Use agreed context A')
    node(c, 336, 39, 156, 'RSA-OAEP', 'Bob’s private key', NAVY, h=58)
    node(c, 565, 150, 198, 'AES-GCM', 'Check the tag', TEAL)
    arrow(c, (225, 39), (254, 39))
    arrow(c, (418, 39), (565, 39), (565, 115), color=CORAL)
    text(c, 493, 19, 'Recovered K', 14, HOT, True)
    arrow(c, (336, 72), (336, 89), color=HOT)
    text(c, 336, 107, 'If decoding fails, return FAIL.', 14, HOT, True)
    arrow(c, (225, 150), (462, 150))
    arrow(c, (668, 150), (740, 150))
    text(c, 704, 134, 'Valid', 14, TEAL, True)
    node(c, 799, 150, 110, 'File P', fill=COOL, h=44)
    arrow(c, (636, 115), (636, 75), (740, 75), color=HOT)
    text(c, 692, 57, 'Invalid', 14, HOT, True)
    node(c, 799, 75, 110, 'FAIL', fill=PEACH, h=44)
    return 190


def wire(c):
    text(c, 428, 14, 'Transmitted fields in order  ·  sizes in bytes', 15, TEAL, True)
    x = 0
    for name, detail, fill, w in [
        ('W', '256', COOL, 180), ('N', '12', LIGHT, 114),
        ('C', '1,048,576', NAVY, 442), ('T', '16', PEACH, 120)
    ]:
        node(c, x + w / 2, 73, w - 4, name, detail, fill, 70, 19)
        x += w
    text(c, 428, 134, 'Both parties already know A. Field widths are schematic.', 15, MUTED)
    return 150


def cover(c):
    """A round trip between the two numerical representatives."""
    c.saveState()
    c.translate(775, 368)
    c.setLineJoin(1)
    c.setLineCap(1)
    node(c, -78, 0, 80, '37', fill=TEAL, h=51, size=20)
    node(c, 78, 0, 88, '1350', fill=DARK, h=51, size=19)
    arrow(c, (-78, -29), (-78, -56), (78, -56), (78, -29), color=COOL, weight=2.2)
    arrow(c, (78, 29), (78, 56), (-78, 56), (-78, 29), color=CORAL, weight=2.2)
    text(c, 0, -74, 'e = 17', 15, COOL, True)
    text(c, 0, 74, 'd = 2753', 15, WHITE, True)
    c.restoreState()


FIGURES = {'delivery': delivery, 'residues': residues, 'keys': keys, 'roundtrip': roundtrip,
           'prime': prime, 'oaep': oaep, 'send': send, 'open': open_message, 'wire': wire}
