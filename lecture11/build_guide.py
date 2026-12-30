"""Build the instructor guide in the MH6003 Lecture 09 format."""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent
FONT_ROOT = Path('/usr/share/fonts/truetype/dejavu')
for name, filename in [('Sans', 'DejaVuSans.ttf'), ('Bold', 'DejaVuSans-Bold.ttf'),
                       ('Italic', 'DejaVuSans-Oblique.ttf'), ('Mono', 'DejaVuSansMono.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(FONT_ROOT / filename)))
pdfmetrics.registerFontFamily('Sans', normal='Sans', bold='Bold', italic='Italic', boldItalic='Bold')

NAVY = colors.HexColor('#132B3C'); TEAL = colors.HexColor('#087E83')
MUTED = colors.HexColor('#536875'); LIGHT = colors.HexColor('#E5EEED'); PAPER = colors.HexColor('#F6F4EE')
styles = {
    'title': ParagraphStyle('title', fontName='Bold', fontSize=22, leading=28, textColor=NAVY, spaceAfter=13),
    'h': ParagraphStyle('h', fontName='Bold', fontSize=12.5, leading=17, textColor=TEAL, spaceBefore=11,
                        spaceAfter=6, keepWithNext=True),
    'p': ParagraphStyle('p', fontName='Sans', fontSize=9.6, leading=13.3, textColor=NAVY, spaceAfter=7),
    'small': ParagraphStyle('small', fontName='Sans', fontSize=8.7, leading=12, textColor=NAVY, spaceAfter=6),
    'notehead': ParagraphStyle('notehead', fontName='Bold', fontSize=10.2, leading=13.5, textColor=NAVY, spaceAfter=3),
    'note': ParagraphStyle('note', fontName='Sans', fontSize=9.15, leading=12.3, textColor=NAVY, spaceAfter=6.5),
    'section': ParagraphStyle('section', fontName='Bold', fontSize=10.5, leading=14, textColor=TEAL,
                              spaceBefore=6, spaceAfter=4, keepWithNext=True),
}
story = []


def p(text, style='p'):
    story.append(Paragraph(text, styles[style]))


def h(text):
    p(text, 'h')


def page(title):
    if story:
        story.append(PageBreak())
    p(title, 'title')


def table(headers, rows, widths):
    data = []
    for i, row in enumerate([headers] + rows):
        st = ParagraphStyle('cell', parent=styles['small'], spaceAfter=0,
                            textColor=colors.white if i == 0 else NAVY, fontName='Bold' if i == 0 else 'Sans')
        data.append([Paragraph(escape(str(v)), st) for v in row])
    t = Table(data, colWidths=widths, hAlign='LEFT', repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), NAVY),
                           ('ROWBACKGROUNDS', (0, 1), (-1, -1), [LIGHT, PAPER]),
                           ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 8),
                           ('RIGHTPADDING', (0, 0), (-1, -1), 8), ('TOPPADDING', (0, 0), (-1, -1), 6),
                           ('BOTTOMPADDING', (0, 0), (-1, -1), 6)]))
    story.extend([t, Spacer(1, 7)])


from session import MAIN_COUNT, SESSION_PLAN, slides, QUIZ, NUM, TITLE
from teaching import (DIFFICULTY, OPENING, OUTCOMES, PREP, CUTS, CHECKS, BOARD, MISTAKES,
                      TRANSFER, BRIDGE, REFERENCE, MAPPING, REFERENCES, VERIFIED)

def interval(pair):
    a,b=pair
    return str(a) if a==b else f'{a}–{b}'

def mins(m):
    return ('30 sec' if m==.5 else f'{m:g} min')

tasks = [(i,s) for i,s in enumerate(slides,1) if s['title'].startswith('Exercise ')]
assert len(tasks)==len(CHECKS)==5
for i,s in tasks:
    assert slides[i]['title'].startswith('Solution ')
saved = sum(slides[i-1]['minutes'] for i,t in CUTS)

page(f'Lecture {NUM} / Instructor guide')
p(f'<b>{escape(TITLE)}</b>  ·  MH6003 Cryptography')
p(f'{MAIN_COUNT} main slides including both breaks, followed by {len(slides)-MAIN_COUNT} optional pages. The three teaching hours include the exercises and closing discussion.')
table(['Time','Slides','Plan','Minutes'],
      [[r['start']+'–'+r['end'],interval(r['slides']),r['label'],r['minutes']] for r in SESSION_PLAN],
      [94,57,283,63])
h('Opening question')
p(escape(OPENING))
h('What students should be able to do')
for i,item in enumerate(OUTCOMES,1):
    p(f'<b>{i}.</b> {escape(item)}')
h('Before class')
p(escape(PREP))
h(f'If the class needs an extra {saved:g} minutes')
table(['Slide','Adjustment','Time saved'],[[i,t,mins(slides[i-1]['minutes'])] for i,t in CUTS],[50,356,91])

page('Classroom exercises and answers')
p('Pause on the question slide. Invite a student to explain the reasoning before you advance to the worked solution. Times cover the question only. Difficulty estimates are for instructor planning.')
table(['Slides and time','Exercise','Answer to look for'],
      [[f'{i}–{i+1}  /  {mins(s["minutes"])}',label+' ('+diff+')',text]
       for (i,s),(label,text),diff in zip(tasks,CHECKS,DIFFICULTY)],[91,102,304])
h('Keep these values on the board')
for label,txt in BOARD:
    p(f'<b>{escape(label)}</b>  ·  {escape(txt)}')
h('When students get stuck')
table(['What to listen for','How to respond'],MISTAKES,[169,328])

page('Closing discussion')
p(f'Use slide {MAIN_COUNT} for individual recall. Invite a second person to justify each answer. Use the change to the example as a follow-up question.')
for i,(question,answer) in enumerate(QUIZ,1):
    h(f'{i}. {escape(question)}')
    p(escape(answer))
h('A change to the example')
p(escape(TRANSFER))
h('Connection to Lecture 12')
p(escape(BRIDGE))
page('Library demonstration / slides 74–75')
p('Run <b>python examples.py --demo</b> in the extracted source directory with cryptography 50 installed. The demonstration runs offline and takes place during the four minutes allocated to slides 74 and 75.')
h('Before showing the results')
p('Draw two columns for the client and server. The client generates an ML-KEM-768 key pair. Ask which key travels to the server and what the server sends back. Which two fields contribute to the public byte count?')
h('What the program displays')
from examples import demonstration
from reportlab.platypus import Preformatted
story.append(Preformatted(demonstration(),ParagraphStyle('demo',fontName='Mono',
              fontSize=10.1,leading=13.5,textColor=NAVY,backColor=LIGHT,
              borderPadding=8,spaceBefore=8,spaceAfter=12)))
h('Reading the result')
p('The server encapsulates using the client’s public key and keeps its copy of the secret. The client decapsulates the returned ciphertext with its private key. The public fields total 1,184 + 1,088 = 2,272 bytes, before framing or authentication.')
p('The single process can compare the two secret values locally. Real peers use a protocol to confirm the keys and authenticate the exchange. The program displays only lengths and a comparison result.')
h('If Python is unavailable')
p('Trace the arrows on slide 72, then reveal the transcript on slide 75. Have one student circle the two transmitted fields and another identify what remains at each end.')
h('Optional reference pages')
table(['Slide','Topic'], [[i,s['title']] for i,s in enumerate(slides,1) if i>MAIN_COUNT],[60,437])

page('Teaching notes')
p('Use the times as a guide for discussion. The three blocks start at 18:30, 19:45 and 21:00. The break pages mark the time to return. Optional reference pages have no teaching time assigned.','small')
clock=18*60+30
for i,s in enumerate(slides,1):
    stamp=f'{int(clock//60):02d}:{int(clock%60):02d}'+(':30' if clock%1 else '')
    timing=f'{stamp}   /   {mins(s["minutes"])}' if i<=MAIN_COUNT else 'Optional'
    extra='   ·   Can shorten' if i in {k for k,v in CUTS} else ''
    head=Paragraph(f'{i:02d}  /  {escape(s["title"])}  <font color="#087E83">  ·  {timing}{extra}</font>',styles['notehead'])
    note=Paragraph(escape(s['notes']),styles['note'])
    story.append(KeepTogether([head,note,Spacer(1,8)]))
    clock+=s['minutes']
assert clock==22*60

page('Sources and teaching choices')
h('Original material')
p(escape(REFERENCE))
table(['Original slides','Topic','Treatment in MH6003'],MAPPING,[87,132,278])
h('Standards and further reading')
for label,url in REFERENCES:
    p(f'<link href="{url}" color="#087E83"><u>{escape(label)}</u></link>')
h('Reproducible examples')
p(escape(VERIFIED))
h('Editing the lecture')
p('The source bundle includes the slide text, diagrams, timing, instructor notes and validation scripts. See README.md for dependencies and the build sequence. After a change, check the question and solution pairs, review the updated schedule and inspect the rendered pages.')

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(TEAL)
    canvas.setFont('Sans',8)
    canvas.drawString(48,28,f'MH6003   /   LECTURE {NUM}   /   INSTRUCTOR GUIDE')
    canvas.drawRightString(547,28,str(doc.page))
    canvas.restoreState()


class GuideCanvas(Canvas):
    def __init__(self,*args,**kwargs):
        kwargs['initialFontName']='Sans'
        kwargs['invariant']=True
        super().__init__(*args,**kwargs)


if __name__=='__main__':
    out=ROOT/f'Lecture{NUM}_Instructor_Guide.pdf'
    doc=SimpleDocTemplate(str(out),pagesize=(595,842),leftMargin=42,rightMargin=42,
                          topMargin=43,bottomMargin=47,title=f'Lecture {NUM} — Instructor Guide',
                          author='MH6003 Cryptography lecture series')
    doc.build(story,onFirstPage=footer,onLaterPages=footer,canvasmaker=GuideCanvas)
    print(out.name,'built')
