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


def cover(c):
    """A four-message handshake timeline using the same notation as the lecture."""
    c.saveState()
    c.translate(0,540)
    text(c,684,132,'Client',16,COOL,True)
    text(c,876,132,'Server',16,COOL,True)
    for x in (684,876):line(c,x,154,x,381,colors.HexColor('#517184'),2)
    for i,(label,out) in enumerate([('ClientHello',True),('ServerHello',False),('Server proof',False),('Finished',True)]):
        x1,x2,col=(684,876,COOL) if out else (876,684,colors.HexColor('#F49772'))
        text(c,780,175+i*53,label,14,WHITE)
        arrow(c,(x1,191+i*53),(x2,191+i*53),color=col,weight=2.6)
    c.restoreState()


def chain(c):
    for x,who,role,fill in [(128,'University root','Local trust anchor',NAVY),(428,'Issuing CA','Intermediate',TEAL),(728,'lab.example','Server certificate',PEACH)]:
        node(c,x,77,204,who,role,fill,h=75)
    for x in (278,578):
        text(c,x,56,'Signs',15,TEAL,True)
        arrow(c,(x-42,77),(x+42,77))
    text(c,428,139,'The client checks the path using a root it already trusts.',16,INK)
    return 158


def keys(c):
    """Traffic secrets are directional. This is a role diagram, not a key schedule formula."""
    node(c,129,89,245,'Shared input','Fresh DH result',NAVY,h=72)
    node(c,415,89,214,'TLS key schedule','HKDF and transcript',PEACH,h=72)
    arrow(c,(256,89),(302,89))
    for y,name in [(43,'Client sends'),(135,'Server sends')]:
        arrow(c,(526,89),(566,89),(566,y),(608,y))
        node(c,731,y,230,name,'Write key and IV',TEAL,h=65)
    return 180


FIGURES.update(chain=chain,keys=keys)
