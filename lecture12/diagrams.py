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



def exchange(c, left, right, messages):
    """Protocol sequence. An arrow gives the sender, receiver and the exact wire fields."""
    h = 46 + len(messages)*45
    for x,who,col in ((108,left,NAVY),(748,right,TEAL)):
        text(c,x,17,who,17,col,True,214)
        line(c,x,34,x,h-6,STROKE,2)
    for j,(direction,caption) in enumerate(messages):
        assert direction in ('left','right')
        a,b,col=(108,748,TEAL) if direction=='right' else (748,108,HOT)
        y=70+j*45
        text(c,428,y-15,caption,15,INK,False,625)
        arrow(c,(a,y),(b,y),color=col,weight=2)
    return h


def flow(c, items):
    step=856/len(items)
    for i,(label,detail) in enumerate(items):
        x=step*(i+.5)
        node(c,x,53,step-40,label,detail,fill=NAVY if i==0 else TEAL if i==len(items)-1 else LIGHT,h=76,size=15)
        if i: arrow(c,(x-step/2-16,53),(x-step/2+16,53))
    return 112


def bars(c,items,unit):
    """Labelled, zero-based horizontal length chart for byte counts."""
    top=26
    mx=max(v for _,v in items)
    for i,(name,value) in enumerate(items):
        y=top+45*i
        c.setFont('Bold',15)
        c.setFillColor(INK)
        c.drawString(5,-y-5,name)
        w=value*464/mx
        c.setFillColor((TEAL,NAVY,HOT)[i%3])
        c.rect(248,-y-11,w,22,fill=1,stroke=0)
        c.setFont('Bold',15)
        c.setFillColor(INK)
        c.drawString(258+w,-y-5,f'{value:,} '+unit)
    line(c,248,4,248,y+19,STROKE,1.1)
    return y+25


FIGURES={'exchange':exchange,'flow':flow,'bars':bars}


def number_line(c):
    """Small illustrative decoding problem, measured along a line."""
    x=lambda i:48+76*i
    for j in range(10):
        line(c,x(j),80,x(j+1),80,TEAL if j<5 else HOT,2.2)
    for j in range(11):
        line(c,x(j),73,x(j),87,NAVY,1.5)
        text(c,x(j),108,str(j),15,NAVY)
    for v,col,lab in [(2,TEAL,'0 maps to 2'),(8,HOT,'1 maps to 8')]:
        text(c,x(v),19,lab,16,col,True)
        arrow(c,(x(v),36),(x(v),69),color=col)
    for v in (3,7):
        text(c,x(v),161,f'Received {v}',15,NAVY,True)
        arrow(c,(x(v),145),(x(v),121),color=NAVY)
    text(c,x(5),48,'Midpoint',14,MUTED)
    return 184


def merkle(c):
    """A four-leaf authentication-path example."""
    for x,node_id in zip((110,322,534,746),('L0','L1','L2','L3')):
        dest=216 if x<430 else 640
        arrow(c,(x,166),(dest + (-38 if x<dest else 38),128),color=TEAL if x<430 else STROKE)
        node(c,x,190,154,node_id,fill=TEAL if node_id=='L1' else PEACH if node_id=='L0' else LIGHT)
    for x,label in [(216,'H(L0 || L1)'),(640,'H(L2 || L3)')]:
        arrow(c,(x,82),(428 + (-64 if x<428 else 64),50))
        node(c,x,105,194,label,fill=LIGHT if x==216 else PEACH)
    node(c,428,26,240,'Trusted root',fill=NAVY)
    return 217


FIGURES.update(number_line=number_line,merkle=merkle)
from curve_figures import CURVE_FIGURES, cover
FIGURES.update(CURVE_FIGURES)


def lattice(c):
    # A finite window of the integer combinations of u=(3,0) and v=(1,2).
    def xy(i,j):
        return (230+32*(3*i+j),180-32*(2*j))
    for j in (0,1,2):
        for i in (-1,0,1,2,3):
            x,y=xy(i,j)
            if x>580:continue
            c.setFillColor(STROKE)
            c.circle(x,-y,4,stroke=0,fill=1)
    for origin,step,colour in [((0,0),(1,0),TEAL),((1,0),(2,0),TEAL),
                                ((2,0),(2,1),HOT),((0,0),(0,1),HOT)]:
        a,b=xy(*origin),xy(*step)
        arrow(c,a,b,color=colour,weight=2.5)
    text(c,230,202,'(0, 0)',14,INK)
    text(c,279,162,'u',16,TEAL,True)
    text(c,375,162,'u',16,TEAL,True)
    text(c,472,156,'v',16,HOT,True)
    text(c,223,141,'v',16,HOT,True)
    x,y=xy(2,1)
    c.setFillColor(NAVY)
    c.circle(x,-y,5,stroke=0,fill=1)
    text(c,x,y-23,'(7, 2)',15,NAVY,True)
    text(c,701,80,'u = (3, 0)',17,TEAL,True)
    text(c,701,118,'v = (1, 2)',17,HOT,True)
    text(c,701,156,'2u + v = (7, 2)',18,NAVY,True)
    return 226


FIGURES.update(lattice=lattice)
