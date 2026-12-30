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


def cover(c):
    """A signed lab report, a verification mark and a key."""
    c.saveState()
    c.translate(770, 367)
    c.setLineCap(1)
    c.setLineJoin(1)
    doc = c.beginPath()
    doc.moveTo(-77, -76)
    for x, y in [(28, -76), (28, 49), (0, 77), (-77, 77)]:
        doc.lineTo(x, y)
    doc.close()
    c.setFillColor(DARK)
    c.setStrokeColor(COOL)
    c.setLineWidth(2)
    c.drawPath(doc, fill=1, stroke=1)
    fold = c.beginPath()
    fold.moveTo(0, 77)
    fold.lineTo(0, 49)
    fold.lineTo(28, 49)
    fold.close()
    c.setFillColor(COOL)
    c.drawPath(fold, fill=1, stroke=0)
    for y, x in [(46, -21), (27, 8), (14, -17), (1, -4)]:
        line(c, -59, -y, x, -y, WHITE if y == 46 else COOL, 4 if y == 46 else 2.6)
    # A ring and teeth identify the signing key.
    c.setFillColor(CORAL)
    c.circle(-45, -42, 15, fill=1, stroke=0)
    c.setFillColor(DARK)
    c.circle(-45, -42, 6, fill=1, stroke=0)
    line(c, -32, 42, 6, 42, CORAL, 7)
    line(c, 4, 43, 4, 54, CORAL, 6)
    line(c, -9, 43, -9, 50, CORAL, 6)
    c.setFillColor(TEAL)
    c.setStrokeColor(NAVY)
    c.setLineWidth(5)
    c.circle(47, -13, 40, stroke=1, fill=1)
    line(c, 29, 13, 42, 25, WHITE, 6)
    line(c, 42, 25, 65, 0, WHITE, 6)
    c.restoreState()


def evidence(c):
    """Only the signed record is shared between the two verification paths."""
    node(c, 110, 91, 212, 'Alice signs M', 'Private signing key', PEACH, h=72)
    arrow(c, (220, 91), (281, 91))
    node(c, 388, 91, 206, 'Signed record', '(M, σ)', NAVY, h=72)
    for y, reviewer in [(43, 'Bob'), (137, 'Carol')]:
        arrow(c, (495, 91), (548, 91), (548, y), (595, y))
        node(c, 726, y, 254, f'{reviewer} verifies', 'Alice’s verified public key', TEAL, h=66)
    return 180


def bytes_layout(c):
    """Show the entire twenty-byte record, with leading zeros intact."""
    fields = [(4, 'Domain tag', 'LAB1', '4C 41 42 31'),
              (2, 'Report ID', '74', '00 4A'),
              (2, 'Version', '1', '00 01'),
              (4, 'Length', '8', '00 00 00 08'),
              (8, 'Payload', 'APPROVED', '41 50 50 52 4F 56 45 44')]
    assert bytes.fromhex(' '.join(row[3] for row in fields)) == (
        b'LAB1' + (74).to_bytes(2, 'big') + (1).to_bytes(2, 'big') +
        (8).to_bytes(4, 'big') + b'APPROVED')
    x = 0
    for i, ((n, label, value, octets), w) in enumerate(zip(fields, (165, 123, 122, 165, 281))):
        cx = x + w / 2
        text(c, cx, 14, label, 16, TEAL, True)
        text(c, cx, 41, value, 16)
        box(c, cx, 81, w - 4, 41, NAVY if i in (0, 4) else TEAL, 4)
        text(c, cx, 81, octets, 16, WHITE, True, limit=w-12)
        text(c, cx, 123, f'{n} bytes', 15, MUTED)
        x += w
    line(c, 3, 145, 853, 145, STROKE, 1.5)
    return 156


def rsa(c):
    assert pow(7, 27, 55) == 28 and pow(28, 3, 55) == 7
    text(c, 215, 17, 'Alice signs', 17, HOT, True)
    text(c, 641, 17, 'Carol verifies', 17, TEAL, True)
    node(c, 97, 84, 185, 'a = 7', 'Representative', COOL, h=69, size=18)
    arrow(c, (193, 84), (341, 84))
    text(c, 267, 63, '7²⁷ mod 55', 16, HOT, True)
    text(c, 267, 108, 'Private d = 27', 15)
    node(c, 428, 84, 166, 's = 28', 'RSA result', NAVY, h=69, size=18)
    arrow(c, (515, 84), (662, 84))
    text(c, 589, 63, '28³ mod 55', 16, TEAL, True)
    text(c, 589, 108, 'Public e = 3', 15)
    node(c, 759, 84, 185, '7', 'Matches a', TEAL, h=69, size=18)
    text(c, 428, 148, 'All three integers lie between 0 and 54.', 15, MUTED)
    return 165


def pss(c):
    """The two rows count the fields of EM and DB respectively."""
    def row(y, widths, labels):
        x = 0
        for w, (label, detail, color) in zip(widths, labels):
            node(c, x + w / 2, y, w - 4, label, detail, color, h=53)
            x += w
        assert x == 856
    text(c, 428, 12, 'Encoded message EM  ·  256 bytes', 16, TEAL, True)
    row(55, (539, 191, 126), [('maskedDB', '223 bytes', NAVY),
                             ('H', '32 bytes', TEAL), ('BC', '1 byte', COOL)])
    text(c, 428, 109, 'Data block DB before masking  ·  223 bytes', 16, TEAL, True)
    row(151, (539, 125, 192), [('Zero padding PS', '190 bytes', LIGHT),
                              ('01', '1 byte', COOL), ('Salt', '32 bytes', PEACH)])
    return 182


def verify(c):
    """The message hash and recovered encoded message meet at the PSS check."""
    for y, left, proc, detail, color in [
        (44, 'Message M', 'SHA-256', 'Compute the digest', COOL),
        (140, 'Signature σ', 'RSA public operation', 'Use Alice’s public key', PEACH)
    ]:
        node(c, 81, y, 155, left, fill=color, h=49)
        arrow(c, (162, y), (196, y))
        node(c, 311, y, 222, proc, detail, NAVY)
        arrow(c, (426, y), (466, y), (466, y+ (31 if y==44 else -31)), (501, y+ (31 if y==44 else -31)))
    node(c, 599, 92, 188, 'PSS checks', 'Digest and EM', TEAL, h=85)
    for y, label, fill in [(44, 'Accept', COOL), (140, 'Reject', PEACH)]:
        mid = 76 if y == 44 else 108
        arrow(c, (697, mid), (720, mid), (720, y), (743, y), color=TEAL if y==44 else HOT)
        node(c, 800, y, 106, label, fill=fill)
    return 184


def elg_sign(c):
    """The signing calculation uses two distinct moduli."""
    assert pow(5, 7, 23) == 17 and pow(7, -1, 22) == 19
    assert (13 - 6*17)*19 % 22 == 3
    node(c, 98, 92, 188, 'Secret k = 7', 'One message', PEACH, h=65)
    for y, label, detail in [(43, 'r = 17', '5⁷ mod 23'),
                             (141, 'Inverse of k = 19', '7 × 19 ≡ 1 mod 22')]:
        mid = 78 if y == 43 else 106
        arrow(c, (196, mid), (220, mid), (220, y), (245, y))
        node(c, 347, y, 196, label, detail, COOL, h=60)
    arrow(c, (449, 43), (682, 43))
    node(c, 769, 43, 166, 'r = 17', 'First component', TEAL, h=60)
    arrow(c, (449, 141), (479, 141))
    arrow(c, (568, 43), (568, 106))
    node(c, 613, 141, 260, 's ≡ (h − xr) × 19 mod 22', '(13 − 6 × 17) × 19 mod 22', LIGHT, h=62)
    arrow(c, (747, 141), (775, 141))
    node(c, 816, 141, 74, 's = 3', fill=NAVY, h=60)
    return 185


def elg_check(c):
    """Verify the classroom signature by comparing both residues."""
    assert pow(5,13,23) == 21 and pow(8,17,23)==13 and pow(17,3,23)==14
    assert (13*14)%23==21
    text(c, 181, 14, 'From the message', 16, TEAL, True)
    text(c, 660, 14, 'From the public key and signature', 16, TEAL, True)
    node(c, 181, 65, 257, '5¹³ mod 23', 'Use h = 13', COOL)
    for x, expr, val in [(557, '8¹⁷ mod 23', '13'),(761, '17³ mod 23', '14')]:
        node(c, x, 65, 181, expr, val, COOL)
        arrow(c, (x, 100), (x, 113), (600 if x==557 else 716, 113), (600 if x==557 else 716,123))
    node(c, 659, 149, 287, '13 × 14 mod 23 = 21', fill=NAVY, h=44)
    arrow(c, (181, 100), (181, 122))
    node(c, 181, 149, 151, '21', fill=NAVY, h=45, size=18)
    arrow(c, (261, 149), (353, 149))
    arrow(c, (512, 149), (451, 149))
    node(c, 402, 149, 90, 'Match', fill=TEAL, h=44)
    return 185


def authority(c):
    """Two signatures answer distinct questions for Carol."""
    node(c, 130, 41, 250, 'University CA', 'Signs Alice’s certificate', NAVY)
    arrow(c, (259, 41), (305, 41))
    node(c, 429, 41, 239, 'Certificate', 'Alice and her public key', COOL)
    arrow(c, (553, 41), (598, 41))
    node(c, 728, 41, 252, 'Carol validates', 'CA trust, identity and use', TEAL)
    arrow(c, (728, 76), (728, 108))
    text(c, 615, 92, 'Alice’s public key', 15, TEAL, True)
    node(c, 130, 143, 250, 'Alice', 'Signs approval record', NAVY)
    arrow(c, (259, 143), (305, 143))
    node(c, 429, 143, 239, 'Approval for 074', 'Record and signature', COOL)
    arrow(c, (553, 143), (598, 143))
    node(c, 728, 143, 252, 'Carol verifies', 'Record signature', TEAL)
    return 185


def passport(c):
    """Chip data are hashed separately from the signed security object."""
    node(c, 118, 41, 228, 'Chip data groups', 'Identity and portrait', LIGHT)
    node(c, 118, 143, 228, 'Security object', 'Signed data group hashes', LIGHT)
    arrow(c, (236, 41), (274, 41))
    arrow(c, (236, 143), (274, 143))
    node(c, 410, 41, 263, 'Hash each group', 'Compute the digests', NAVY)
    node(c, 410, 143, 263, 'Check signer and signature', 'Read the trusted digests', NAVY, size=15)
    for y, mid in [(41, 75), (143, 109)]:
        arrow(c, (546, y), (588, y), (588, mid), (622, mid))
    node(c, 739, 92, 225, 'Compare digests', 'One check per group', TEAL, h=80)
    return 185


def update(c):
    """A signed release description is checked alongside the file and local policy."""
    node(c, 123, 45, 238, 'Signed manifest', 'Version, target and digest', COOL)
    node(c, 123, 139, 238, 'Downloaded update', 'Exact file bytes', LIGHT)
    arrow(c, (246, 45), (276, 45))
    node(c, 379, 45, 198, 'Verify signature', 'Trusted release key', NAVY)
    arrow(c, (246, 139), (276, 139))
    node(c, 379, 139, 198, 'Hash the file', 'Compute digest', NAVY)
    arrow(c, (482, 45), (670, 45))
    arrow(c, (482, 139), (670, 139))
    node(c, 764, 45, 179, 'Check policy', 'Version and target', TEAL)
    node(c, 764, 139, 179, 'Match digests', 'File and manifest', TEAL)
    arrow(c, (622, 45), (622, 135))
    text(c, 570, 78, 'Expected', 14, TEAL, True)
    text(c, 570, 98, 'digest', 14, TEAL, True)
    return 185


def entropy(c):
    """Entropy acquisition and subsequent expansion are separate stages."""
    text(c, 266, 16, 'Entropy collection and preparation', 16, TEAL, True)
    text(c, 692, 16, 'Generation and use', 16, TEAL, True)
    line(c, 5, 37, 527, 37, STROKE, 1.4)
    line(c, 548, 37, 850, 37, STROKE, 1.4)
    stages = [(78, 148, 'Noise source', 'Raw samples', LIGHT),
              (266, 162, 'Conditioning', 'Reduce bias', COOL),
              (454, 146, 'Seed material', 'For the DRBG', PEACH),
              (624, 130, 'DRBG', 'Random bits', NAVY),
              (786, 134, 'Library', 'Key generation', TEAL)]
    prev=None
    for x, w, label, detail, fill in stages:
        if prev is not None:
            arrow(c, (prev + 4, 92), (x-w/2-4, 92))
        node(c, x, 92, w, label, detail, fill, h=72, size=15)
        prev=x+w/2
    text(c, 428, 156, 'The generator can receive new entropy when it reseeds.', 15, MUTED)
    return 176


def drbg(c):
    """Expand a seeded state into 256-bit blocks under the same HMAC key."""
    text(c, 428, 13, 'K stays fixed while these output blocks are generated.', 15, TEAL, True)
    for x, label in ((50,'V₀'),(383,'V₁'),(716,'V₂')):
        node(c, x, 66, 88, label, fill=PEACH if x==50 else COOL, size=18, h=45)
    for x in (216,549):
        arrow(c,(x-118,66),(x-85,66))
        node(c,x,66,162,'HMAC-SHA-256', 'Use K', NAVY, h=57, size=15)
        arrow(c,(x+85,66),(x+118,66))
    arrow(c,(764,66),(808,66))
    text(c,832,61,'…',24,TEAL,True)
    for x in (383,716):
        arrow(c,(x,92),(x,118))
    node(c,550,147,431,'V₁ ∥ V₂ ∥ …',fill=TEAL,h=48,size=19)
    text(c,166,147,'Concatenate the blocks',16,INK,True)
    return 185


def state(c):
    """State transition after generation, assuming no additional input."""
    node(c,102,93,195,'Current state', 'K and final V',PEACH, h=65)
    arrow(c,(203,93),(254,93))
    node(c,375,93,232,'HMAC with K','Input V ∥ 00',NAVY,h=70)
    arrow(c,(495,93),(612,93),color=CORAL)
    text(c,553,74,'New K′',15,HOT,True)
    node(c,734,93,234,'HMAC with K′','Input V',TEAL,h=70)
    text(c,375,25,'1. Update K',16,TEAL,True)
    text(c,734,25,'2. Update V',16,TEAL,True)
    arrow(c,(734,132),(734,159),(636,159))
    node(c,500,159,263,'Next state  (K′, V′)',fill=COOL,h=40)
    text(c,165,159,'00 denotes one zero byte.',15,MUTED)
    return 185


def keygen(c):
    node(c,106,92,204,'System CSPRNG','Random bytes',COOL,h=74)
    for y, label, action, output, detail, colour in [
        (42,'AES-256 key generator','Request 32 bytes','Symmetric key','32 secret bytes',PEACH),
        (142,'RSA key generator','Follow the key profile','Key pair','Private and public keys',TEAL)
    ]:
        m = 77 if y==42 else 107
        arrow(c,(212,m),(252,m),(252,y),(299,y))
        node(c,431,y,255,label,action,NAVY,h=66)
        arrow(c,(562,y),(608,y))
        node(c,732,y,239,output,detail,colour,h=66)
    return 185


def blocks(c):
    """A 384-bit request takes 256 bits from V1 and 128 bits from V2."""
    text(c,221,15,'V₁   ·   256 bits',16,TEAL,True)
    text(c,635,15,'V₂   ·   256 bits',16,TEAL,True)
    line(c,16,34,426,34,STROKE,1.4)
    line(c,430,34,840,34,STROKE,1.4)
    node(c,221,69,410,'Return all 256 bits',fill=NAVY,h=46)
    node(c,531,69,202,'First 128 bits',fill=TEAL,h=46)
    node(c,737,69,203,'Update only',fill=LIGHT,h=46)
    line(c,16,101,16,113)
    line(c,16,113,632,113)
    line(c,632,101,632,113)
    text(c,324,139,'384 bits returned  =  48 bytes',17,TEAL,True)
    text(c,636,168,'The state update uses all of V₂.',15,INK)
    return 184


FIGURES = {'evidence':evidence, 'bytes':bytes_layout, 'rsa':rsa, 'pss':pss, 'verify':verify,
           'elg_sign':elg_sign, 'elg_check':elg_check, 'authority':authority, 'passport':passport,
           'update':update, 'entropy':entropy, 'drbg':drbg, 'state':state, 'keygen':keygen, 'blocks':blocks}
