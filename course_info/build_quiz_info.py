"""Build the one-page mid-term quiz information sheet for students (A4).

Facts come from the instructor's announcement (date, time, venue, marks, closed book, Lectures 01-06)
and from content.py (course code and title, week 7, 20% weight). Edit QUIZ below and rerun.
"""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

from content import COURSE, ASSESSMENTS

ROOT = Path(__file__).parent
OUT = ROOT / 'MH6003_Midterm_Quiz_Info.pdf'
for name, file in [('Sans', 'DejaVuSans.ttf'), ('Bold', 'DejaVuSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(name, '/usr/share/fonts/truetype/dejavu/' + file))
pdfmetrics.registerFontFamily('Sans', normal='Sans', bold='Bold', italic='Sans', boldItalic='Bold')

NAVY = colors.HexColor('#132B3C'); TEAL = colors.HexColor('#087E83'); CORAL = colors.HexColor('#D85C36')
LIGHT = colors.HexColor('#E5EEED'); PAPER = colors.HexColor('#F6F4EE'); MUTED = colors.HexColor('#536875')
PEACH = colors.HexColor('#F6D9CE')

MIDTERM = next(a for a in ASSESSMENTS if a['id'] == 'midterm')
QUIZ = dict(
    date='Thursday, 7 January 2027', week=f"Week {MIDTERM['week']}",
    time='6:30–7:30 pm', duration='1 hour',
    venue='LT24', marks='20 marks', weight=f"{MIDTERM['weight']}% of the course grade",
    book='Closed book', mode='Individual',
)
LECTURES = [
    ('01', 'Classical ciphers'),
    ('02', 'One-time pads and block ciphers'),
    ('03', 'The Advanced Encryption Standard (AES)'),
    ('04', 'Block cipher modes of operation'),
    ('05', 'Attacks on block ciphers and the birthday attack'),
    ('06', 'Hash functions'),
]
W, H = 595.28, 841.89
M = 48

BODY = ParagraphStyle('body', fontName='Sans', fontSize=11, leading=16, textColor=NAVY)
CELL = ParagraphStyle('cell', parent=BODY, fontSize=11, leading=15)
HEAD = ParagraphStyle('head', parent=CELL, fontName='Bold', textColor=colors.white)


def text(c, x, y, s, size, font='Sans', color=NAVY):
    c.setFont(font, size); c.setFillColor(color); c.drawString(x, y, s)


def heading(c, y, s):
    c.setFillColor(CORAL); c.rect(M, y + 4, 26, 4, fill=1, stroke=0)
    text(c, M + 36, y, s.upper(), 11, 'Bold', TEAL)
    return y - 14


def card(c, x, y, w, h, label, value, detail='', accent=False):
    c.setFillColor(PEACH if accent else LIGHT); c.roundRect(x, y - h, w, h, 8, fill=1, stroke=0)
    text(c, x + 14, y - 20, label.upper(), 9.5, 'Bold', CORAL if accent else TEAL)
    size = 17
    while pdfmetrics.stringWidth(value, 'Bold', size) > w - 28 and size > 13:
        size -= .5
    text(c, x + 14, y - 44, value, size, 'Bold', NAVY)
    if detail:
        text(c, x + 14, y - 63, detail, 11, 'Sans', MUTED)


def build():
    c = Canvas(str(OUT), pagesize=(W, H), initialFontName='Sans')
    c.setTitle(f"{COURSE['code']} {COURSE['title']} — Mid-term quiz information")
    c.setAuthor(f"{COURSE['code']} {COURSE['title']}"); c.setSubject('Mid-term quiz information for students')
    c.setFillColor(PAPER); c.rect(0, 0, W, H, fill=1, stroke=0)

    # header band
    c.setFillColor(NAVY); c.rect(0, H - 150, W, 150, fill=1, stroke=0)
    c.setFillColor(CORAL); c.rect(M, H - 52, 26, 4, fill=1, stroke=0)
    text(c, M + 36, H - 56, f"{COURSE['code']} / {COURSE['title'].upper()} / {COURSE['academic_year']}", 10.5,
         'Bold', colors.HexColor('#8FC9C9'))
    text(c, M, H - 98, 'Mid-term quiz', 34, 'Bold', colors.white)
    text(c, M, H - 126, 'Information for students', 15, 'Sans', colors.HexColor('#C9DCDD'))

    # key facts: two rows of cards
    y = H - 176
    y = heading(c, y, 'When and where')
    gap = 12; cw = (W - 2 * M - 2 * gap) / 3; ch = 76
    card(c, M, y, cw, ch, 'Date', '7 January 2027', f"Thursday, {QUIZ['week']}", accent=True)
    card(c, M + cw + gap, y, cw, ch, 'Time', QUIZ['time'], QUIZ['duration'], accent=True)
    card(c, M + 2 * (cw + gap), y, cw, ch, 'Venue', QUIZ['venue'], 'Lecture theatre 24', accent=True)
    y -= ch + gap
    card(c, M, y, cw, ch, 'Marks', QUIZ['marks'], QUIZ['weight'])
    card(c, M + cw + gap, y, cw, ch, 'Format', QUIZ['book'], 'No notes or slides')
    card(c, M + 2 * (cw + gap), y, cw, ch, 'Mode', QUIZ['mode'], 'Your own work only')
    y -= ch + 30

    # coverage
    y = heading(c, y, 'What is tested')
    p = Paragraph('All material from <b>Lecture 01 to Lecture 06</b>, including the worked examples and exercises '
                  'in the slides:', BODY)
    _, ph = p.wrap(W - 2 * M, 100); p.drawOn(c, M, y - ph + 4); y -= ph + 6
    rows = [[Paragraph('Lecture', HEAD), Paragraph('Topic', HEAD)]] + \
        [[Paragraph(n, CELL), Paragraph(escape(t), CELL)] for n, t in LECTURES]
    tab = Table(rows, colWidths=[80, W - 2 * M - 80])
    tab.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Sans'), ('BACKGROUND', (0, 0), (-1, 0), NAVY), ('ROWBACKGROUNDS', (0, 1), (-1, -1), [LIGHT, colors.HexColor('#EEF3F1')]),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 5), ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    _, th = tab.wrap(W - 2 * M, 400); tab.drawOn(c, M, y - th); y -= th + 10
    p = Paragraph('Lecture 07 (message authentication codes) and later topics are <b>not</b> included.', BODY)
    _, ph = p.wrap(W - 2 * M, 60); p.drawOn(c, M, y - ph); y -= ph + 26

    # preparation
    y = heading(c, y, 'How to prepare')
    for line in ['Review the lecture slides for Lectures 01–06, especially the worked examples and calculation pauses.',
                 'Work through Tutorials 1–4.',
                 'The quiz starts at 6:30 pm and lasts one hour; please arrive a few minutes early.']:
        p = Paragraph('•&nbsp;&nbsp;' + line, ParagraphStyle('b', parent=BODY, leftIndent=14, firstLineIndent=-14))
        _, ph = p.wrap(W - 2 * M, 80); p.drawOn(c, M, y - ph); y -= ph + 5

    # footer
    c.setStrokeColor(LIGHT); c.setLineWidth(1); c.line(M, 46, W - M, 46)
    text(c, M, 30, f"{COURSE['code']} / {COURSE['title'].upper()} / MID-TERM QUIZ INFORMATION", 8.5, 'Sans', MUTED)
    c.setFont('Sans', 8.5); c.setFillColor(MUTED)
    c.drawRightString(W - M, 30, 'Questions? Ask in class or email the instructors.')
    assert y > 60, f'content too long: y = {y}'
    c.showPage(); c.save()
    return y


if __name__ == '__main__':
    print('lowest content y:', round(build(), 1), '->', OUT.name)
