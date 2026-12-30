"""Plots for MH6003 Lecture 12. All plotted points follow the displayed equations.

The real-number illustrations use y² = x³ − x + 1. The prime-field example
is a different curve, y² = x³ + x + 1 over F_23. Coordinates below follow
the top-left convention of the course slide renderer.
"""
from math import sqrt
from reportlab.pdfbase import pdfmetrics
from reportlab.lib import colors


def _projection(xmin, xmax, ymax, left, top, width, height):
    def project(x, y):
        return (left + (x - xmin) * width / (xmax - xmin),
                top + (ymax - y) * height / (2 * ymax))
    return project


def _real_path(c, project, ymax, color, weight):
    """Trace both branches continuously, with denser samples at the left turn."""
    def f(x):
        return x**3 - x + 1

    def root(a, b, target):
        for _ in range(55):
            mid = (a + b) / 2
            if f(mid) < target:
                a = mid
            else:
                b = mid
        return (a + b) / 2

    lo = root(-2, -1, 0)
    hi = root(1, 4, ymax**2)
    path = c.beginPath()
    steps = 230
    for i in range(-steps, steps + 1):
        x = lo + (hi - lo) * (i / steps)**2
        y = sqrt(max(0, f(x))) * (-1 if i < 0 else 1)
        u, v = project(x, y)
        (path.moveTo if i == -steps else path.lineTo)(u, -v)
    c.setStrokeColor(color)
    c.setLineWidth(weight)
    c.drawPath(path, stroke=1, fill=0)


def _dot(c, pos, color, size=5, border=None):
    u, v = pos
    c.setFillColor(color)
    if border is not None:
        c.setLineWidth(1.5)
        c.setStrokeColor(border)
    c.circle(u, -v, size, fill=1, stroke=int(border is not None))


def _guide(c, rows):
    """Explain the specific values in the plot from top to bottom."""
    for i, (label, value) in enumerate(rows):
        y = 26 + 75 * i
        if i:
            line(c, 450, y - 21, 846, y - 21, STROKE, .8)
        for string, offset, face, size, color in (
                (label, 0, 'Sans', 16, MUTED),
                (value, 28, 'Bold', 19, TEAL if i == 2 else NAVY)):
            if pdfmetrics.stringWidth(string, face, size) > 400:
                raise ValueError(f'Plot annotation too wide: {string}')
            c.setFillColor(color)
            c.setFont(face, size)
            c.drawString(450, -y - offset - size * .34, string)


def _real_axes(c, project, xticks, yticks):
    left, right, top, bottom = 42, 393, 11, 207
    for x in xticks:
        u, _ = project(x, 0)
        line(c, u, top, u, bottom, STROKE, .6)
        text(c, u, bottom + 15, str(x).replace('-', '−'), 13, MUTED)
    for y in yticks:
        _, v = project(0, y)
        line(c, left, v, right, v, STROKE, .6)
        text(c, left - 17, v, str(y).replace('-', '−'), 13, MUTED)
    u, v = project(0, 0)
    line(c, u, top, u, bottom, MUTED, 1.05)
    line(c, left, v, right, v, MUTED, 1.05)
    text(c, right + 14, v, 'x', 15, INK, True)
    text(c, u - 13, top + 1, 'y', 15, INK, True)


def real_curve(c, view='plain'):
    """Real-plane illustrations with a labelled secant, vertical or tangent."""
    if view == 'addition':
        ymax = 6.25
        project = _projection(-1.85, 4.15, ymax, 42, 11, 351, 196)
        _real_axes(c, project, [-1, 0, 1, 2, 3, 4], [-5, 0, 5])
    else:
        ymax = 3.0
        project = _projection(-1.8, 2.55, ymax, 42, 11, 351, 196)
        _real_axes(c, project, [-1, 0, 1, 2], [-2, -1, 0, 1, 2])
    _real_path(c, project, ymax, TEAL, 2.7)

    def mark(x, y, label, dx, dy, color=NAVY):
        assert y*y == x**3 - x + 1
        u, v = project(x, y)
        _dot(c, (u, v), color, 5.3, PAPER)
        text(c, u + dx, v + dy, label, 16, color, True)

    def reflect(x, y1, y2):
        c.saveState()
        c.setDash(4, 4)
        line(c, *project(x, y1), *project(x, y2), HOT, 1.7)
        c.restoreState()
        u, v = project(x, y2)
        arrow(c, (u, v + 18), (u, v + 7), color=HOT, weight=1.8)

    if view in ('plain', 'inverse'):
        if view == 'plain':
            rows = [('Real coordinates', 'y² = x³ − x + 1'),
                    ('At x = 1', 'y² = 1 − 1 + 1 = 1'),
                    ('Two points on the curve', '(1, 1)  and  (1, −1)')]
            mark(1, 1, 'P', -12, -15)
            mark(1, -1, '−P', -16, 16)
        else:
            line(c, *project(1, -2.85), *project(1, 2.85), CORAL, 2.1)
            mark(1, 1, 'P', -14, -15)
            mark(1, -1, '−P', -19, 16)
            rows = [('The point and its inverse', 'P = (1, 1)     −P = (1, −1)'),
                    ('Both have the same x-coordinate', 'The line is vertical.'),
                    ('The sum is the identity', 'P + (−P) = O')]
    elif view == 'addition':
        line(c, *project(-1.72, 4.44), *project(3.52, -6.04), CORAL, 2.1)
        reflect(3, -5, 5)
        mark(0, 1, 'P', 13, -17)
        mark(1, -1, 'Q', -15, 19)
        mark(3, -5, '−R', -27, 10, HOT)
        mark(3, 5, 'R', 19, 10, HOT)
        rows = [('The line through P and Q', 'P = (0, 1)     Q = (1, −1)'),
                ('The third intersection', '−R = (3, −5)'),
                ('Reflection across the x-axis', 'P + Q = R = (3, 5)')]
    elif view == 'doubling':
        line(c, *project(-1.72, -1.72), *project(2.51, 2.51), CORAL, 2.1)
        reflect(-1, -1, 1)
        mark(1, 1, 'P', -8, -19)
        mark(-1, -1, '−R', 18, 15, HOT)
        mark(-1, 1, 'R', -5, -19, HOT)
        rows = [('The tangent at P = (1, 1)', 'y = x'),
                ('The other intersection', '−R = (−1, −1)'),
                ('Reflection across the x-axis', '2P = R = (−1, 1)')]
    else:
        raise ValueError(view)
    _guide(c, rows)
    return 234


FIELD = [(x, y) for x in range(23) for y in range(23)
         if (y*y - x**3 - x - 1) % 23 == 0]
CYCLE = [(17, 3), (13, 16), (5, 4), (5, 19), (13, 7), (17, 20)]
assert len(FIELD) == 27 and set(CYCLE) <= set(FIELD)


def field_points(c, view='all'):
    """Display the 27 affine points. O lies outside this coordinate system."""
    def xy(point):
        x, y = point
        return 52 + x * 15.3, 208 - y * 8.65

    for tick in (0, 4, 8, 12, 16, 20, 22):
        x, y = xy((tick, tick))
        line(c, x, 11, x, 208, STROKE, .7)
        line(c, 52, y, 394, y, STROKE, .7)
        text(c, x, 226, str(tick), 13, MUTED)
        text(c, 31, y, str(tick), 13, MUTED)
    line(c, 52, 8, 52, 208, MUTED, 1.1)
    line(c, 52, 208, 398, 208, MUTED, 1.1)
    text(c, 411, 208, 'x', 15, INK, True)
    text(c, 12, 14, 'y', 15, INK, True)

    def mark(p, label, dx, dy, color=NAVY):
        assert p in FIELD
        u, v = xy(p)
        _dot(c, (u, v), color, 5.5, PAPER)
        text(c, u + dx, v + dy, label, 15, color, True)

    for point in FIELD:
        _dot(c, xy(point), TEAL if view == 'all' else MUTED, 3.8 if view == 'all' else 3.1)

    if view == 'all':
        rows = [('Residues from 0 to 22', 'y² ≡ x³ + x + 1  (mod 23)'),
                ('Points with coordinates', '27 plotted points'),
                ('Including the point at infinity', '27 + 1 = 28 points')]
    elif view == 'inverse':
        mark((3, 10), 'P', -15, 9)
        mark((3, 13), '−P', -19, -9, HOT)
        rows = [('Same horizontal position', 'P = (3, 10)'),
                ('Negate the y-coordinate modulo 23', '−P = (3, 13)'),
                ('10 + 13 ≡ 0  (mod 23)', 'P + (−P) = O')]
    elif view == 'addition':
        mark((3, 10), 'P', -15, 9)
        mark((18, 3), 'Q', 16, 11)
        mark((6, 19), 'R', 16, -5, HOT)
        rows = [('Two input points', 'P = (3, 10)     Q = (18, 3)'),
                ('Slope in the field', 'λ = 21'),
                ('The sum is another plotted point', 'R = P + Q = (6, 19)')]
    elif view == 'doubling':
        mark((3, 10), 'P', -15, 9)
        mark((7, 12), '2P', 21, -4, HOT)
        rows = [('The input point', 'P = (3, 10)'),
                ('Tangent slope in the field', 'λ = 6'),
                ('Adding P to itself', '2P = (7, 12)')]
    elif view == 'subgroup':
        for pt in CYCLE:
            _dot(c, xy(pt), HOT, 5.1, PAPER)
        mark(CYCLE[0], 'G', -16, 12, HOT)
        rows = [('The chosen base point', 'G = (17, 3)'),
                ('Subgroup points in orange', '6 plotted points plus O'),
                ('Full group and subgroup', '28 = 4 × 7')]
    else:
        raise ValueError(view)
    _guide(c, rows)
    return 246


def multiple_cycle(c):
    """A calibrated number line of known forward sums, including both identities."""
    text(c, 428, 15, 'Add G = (17, 3) at each step', 17, TEAL, True)
    for i, label in enumerate(['O', 'G', '2G', '3G', '4G', '5G', '6G', '7G']):
        u = 43 + 110 * i
        col = HOT if i in (0, 7) else NAVY
        if i:
            arrow(c, (u - 99, 85), (u - 12, 85), color=TEAL, weight=1.5)
        _dot(c, (u, 85), col, 5.5)
        text(c, u, 57, label, 18, col, True)
        val = 'Identity' if i in (0, 7) else str(CYCLE[i - 1])
        text(c, u, 114, val, 16, col)
    text(c, 428, 149, '7G = O', 17, HOT, True)
    return 164


def cover(c):
    """The same secant and reflection as the real-number addition example."""
    c.saveState()
    c.translate(637, 408)
    c.setLineCap(1)
    c.setLineJoin(1)
    xy = _projection(-1.72, 3.97, 6.5, 8, 2, 274, 272)
    for a in range(-1, 4):
        for b in range(-6, 7):
            _dot(c, xy(a, b), DARK, 1.6)
    line(c, *xy(0, -6.2), *xy(0, 6.2), DARK, 1.8)
    line(c, *xy(-1.62, 0), *xy(3.88, 0), DARK, 1.8)
    _real_path(c, xy, 6.5, colors.HexColor('#68D7CF'), 3.4)
    line(c, *xy(-1.55, 4.1), *xy(3.65, -6.3), CORAL, 2.7)
    c.saveState()
    c.setDash(5, 7)
    line(c, *xy(3, -5), *xy(3, 5), COOL, 1.6)
    c.restoreState()
    for pt in [(0, 1), (1, -1), (3, -5), (3, 5)]:
        _dot(c, xy(*pt), WHITE if pt != (3, 5) else CORAL, 6.4, NAVY)
    c.restoreState()


CURVE_FIGURES = {'real_curve': real_curve, 'field_points': field_points,
                 'multiple_cycle': multiple_cycle}

# Imported after defining the plots to allow diagrams.py to register them.
from diagrams import (text, line, arrow, NAVY, TEAL, CORAL, INK, PAPER,
                      COOL, MUTED, STROKE, DARK, WHITE, HOT)
