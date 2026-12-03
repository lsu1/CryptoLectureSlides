"""Render Lecture 04 with the Lecture 02/03 design: palette, fonts, tables, vector maths.

Differences from Lecture 02's renderer: equations are merged with pypdf (no PyMuPDF),
the cover and footer follow Lecture 03, a mode strip marks the current mode, and
minimum text sizes are enforced for legibility in a 50–60 seat room.
"""
from pathlib import Path
from xml.sax.saxutils import escape
import json

from pypdf import PdfReader, PdfWriter, Transformation
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors

from math_typesetting import compile_equations
from mode_diagrams import draw as draw_diagram

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'Lecture04_Modes_of_Operation.pdf'
FONT_DIR = '/usr/share/fonts/truetype/dejavu/'
for n, f in [('Sans', 'DejaVuSans.ttf'), ('Bold', 'DejaVuSans-Bold.ttf'), ('Mono', 'DejaVuSansMono.ttf'),
             ('Italic', 'DejaVuSans-Oblique.ttf'), ('MonoBold', 'DejaVuSansMono-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(n, FONT_DIR + f))
pdfmetrics.registerFontFamily('Sans', normal='Sans', bold='Bold', italic='Italic', boldItalic='Bold')

NAVY = colors.HexColor('#132B3C'); TEAL = colors.HexColor('#087E83'); CORAL = colors.HexColor('#D85C36')
PAPER = colors.HexColor('#F6F4EE'); INK = colors.HexColor('#183342'); MUTED = colors.HexColor('#536875')
LIGHT = colors.HexColor('#E5EEED'); WHITE = colors.white; COOL = colors.HexColor('#C2DBDC')
DARKCARD = colors.HexColor('#244657')
W, H = 960, 540
FOOTER = 'MH6003 / CRYPTOGRAPHY / LECTURE 04 / MODES OF OPERATION'
MODES = ['ECB', 'CBC', 'CFB', 'OFB', 'CTR', 'Final block']
MIN_CODE, MIN_TABLE = 14, 13

styles = {s: ParagraphStyle(str(s), fontName='Sans', fontSize=s, leading=s * 1.34, textColor=INK)
          for s in [12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 24]}
issues, placements, layout = [], [], []
assets = {}


def para(c, s, x, y, w, size=18, color=None):
    p = Paragraph(s, ParagraphStyle('p', parent=styles[size], textColor=color or INK)); _, h = p.wrap(w, 900)
    p.drawOn(c, x, y - h); return y - h


def drawblocks(c, blocks, x, y, w, number):
    for b in blocks:
        typ = b[0]; start = y
        if typ in ('p', 'b'):
            if typ == 'b':
                c.setFillColor(TEAL); c.circle(x + 4, y - 11, 3, stroke=0, fill=1)
            xx = x + 22 if typ == 'b' else x; ww = w - 22 if typ == 'b' else w
            y = para(c, b[1], xx, y, ww) - 14
        elif typ == 'code':
            _, label, s, *opts = b; fs = opts[0] if opts else 19
            s = s.replace('∥', '||')  # DejaVu Sans Mono has no U+2225
            lines = s.split('\n')
            while max(pdfmetrics.stringWidth(line, 'Mono', fs) for line in lines) > w - 32:
                fs -= .5
            if fs < MIN_CODE:
                issues.append((number, 'code too small', fs))
            hh = 41 + len(lines) * fs * 1.34
            c.setFillColor(LIGHT); c.roundRect(x, y - hh, w, hh, 7, stroke=0, fill=1)
            c.setFillColor(TEAL); c.setFont('Bold', 10); c.drawString(x + 16, y - 17, label)
            c.setFillColor(INK); c.setFont('Mono', fs)
            for j, s in enumerate(lines):
                c.drawString(x + 16, y - 40 - j * fs * 1.34, s)
            for line_no, start, end, note in (opts[1] if len(opts) > 1 else ()):
                base = y - 40 - line_no * fs * 1.34
                text_line = lines[line_no]
                x0 = x + 16 + pdfmetrics.stringWidth(text_line[:start], 'Mono', fs) - 5
                x1 = x + 16 + pdfmetrics.stringWidth(text_line[:end], 'Mono', fs) + 5
                c.setStrokeColor(CORAL); c.setLineWidth(2.2)
                c.roundRect(x0, base - fs * 0.32, x1 - x0, fs * 1.28, 4, stroke=1, fill=0)
                if note:
                    c.setFillColor(CORAL); c.setFont('Bold', 13); c.drawString(x1 + 12, base + 1, note)
                    if x1 + 12 + pdfmetrics.stringWidth(note, 'Bold', 13) > x + w - 8:
                        issues.append((number, 'mark note overflows code box', note))
                c.setFillColor(INK); c.setFont('Mono', fs)
            y -= hh + 13
        elif typ == 'math':
            idx, llx, lly, ew, eh = assets[b[1]]
            scale = min(1.0, (w - 30) / ew); hh = eh * scale + 22
            if scale < .66:
                issues.append((number, 'equation too small', round(scale, 2)))
            c.setFillColor(LIGHT); c.roundRect(x, y - hh, w, hh, 7, stroke=0, fill=1)
            placements.append((number - 1, idx, llx, lly, scale, x + 15, y - 11 - eh * scale))
            y -= hh + 13
        elif typ == 'table':
            _, headers, rows, widths = b[:4]; nc = len(headers); nr = len(rows) + 1
            widths = widths or [1] * nc; widths = [v * w / sum(widths) for v in widths]
            fs = 15 if nr <= 7 else 14 if nr <= 10 else 13
            if w < 500:
                fs = min(fs, 14)
            pad = 7 if nr <= 8 else 5
            mono_cols = b[4] if len(b) > 4 else ()
            data = []
            for i, row in enumerate([headers] + rows):
                cells = []
                for j, cell in enumerate(row):
                    face = 'Bold' if i == 0 else ('Mono' if j in mono_cols else 'Sans')
                    if face == 'Mono':
                        cell = str(cell).replace('∥', '||')
                    st = ParagraphStyle('cell', fontName=face, fontSize=fs, leading=fs * 1.24,
                                        textColor=WHITE if i == 0 else INK)
                    markup = (escape(str(cell)).replace('&lt;b&gt;', '<b>').replace('&lt;/b&gt;', '</b>'))
                    if i and markup.startswith('• '):
                        # Bulleted cell: one paragraph per bullet, with a hanging indent for wrapped lines.
                        hang = ParagraphStyle('bullet', parent=st, leftIndent=fs * .75, firstLineIndent=-fs * .75,
                                              spaceAfter=fs * .15)
                        cells.append([Paragraph(part, hang) for part in markup.split('&lt;br/&gt;')])
                    else:
                        cells.append(Paragraph(markup.replace('&lt;br/&gt;', '<br/>'), st))
                data.append(cells)
            if fs < MIN_TABLE:
                issues.append((number, 'table text too small', fs))
            t = Table(data, colWidths=widths)
            t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), NAVY),
                                   ('ROWBACKGROUNDS', (0, 1), (-1, -1), [LIGHT, colors.HexColor('#EFF2EF')]),
                                   ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 10),
                                   ('RIGHTPADDING', (0, 0), (-1, -1), 10), ('TOPPADDING', (0, 0), (-1, -1), pad),
                                   ('BOTTOMPADDING', (0, 0), (-1, -1), pad), ('LINEBELOW', (0, 0), (-1, 0), 1, TEAL)]
                                  + [('BACKGROUND', (cc, rr), (cc, rr), colors.HexColor('#F6D9CE'))
                                     for rr, cc in (b[5] if len(b) > 5 else [])]))
            _, hh = t.wrap(w, 1000); t.drawOn(c, x, y - hh); y -= hh + 13
        elif typ == 'two':
            gap = 28; ratio = b[3] if len(b) > 3 else .5
            lw = (w - gap) * ratio; rw = w - gap - lw
            y = min(drawblocks(c, b[1], x, y, lw, number), drawblocks(c, b[2], x + lw + gap, y, rw, number))
        elif typ == 'diagram':
            y -= draw_diagram(c, b[1], b[2], x, y, w) + 12
        elif typ == 'space':
            y -= b[1]
        else:
            raise ValueError(typ)
        layout.append(dict(slide=number, type=typ, top=start, bottom=y + 13))
    return y


def math_walk(blocks):
    for b in blocks:
        if b[0] == 'math':
            yield b[1]
        elif b[0] == 'two':
            yield from math_walk(b[1]); yield from math_walk(b[2])


def write(c, s, x, y, size, color=INK, face='Sans', align='left'):
    c.setFont(face, size); c.setFillColor(color)
    {'left': c.drawString, 'center': c.drawCentredString, 'right': c.drawRightString}[align](x, y, s)


def cover(c, total, chain):
    c.setFillColor(NAVY); c.rect(0, 0, W, H, fill=1, stroke=0)
    write(c, 'MH6003  /  Cryptography lecture series', 52, 468, 16, WHITE)
    c.setFillColor(CORAL); c.rect(52, 441, 56, 4, fill=1, stroke=0)
    write(c, 'Lecture 04', 52, 383, 22, COOL)
    write(c, 'Block cipher', 52, 303, 50, WHITE, 'Bold')
    write(c, 'modes of operation', 52, 239, 50, WHITE, 'Bold')
    write(c, 'One block cipher, many blocks', 54, 162, 22, WHITE)
    # The running CBC example: IV, then three chained ciphertext blocks.
    labels = ['IV'] + [f'C{d}' for d in '₁₂₃']
    for i, (lab, val) in enumerate(zip(labels, chain)):
        xx, yy = 712, 370 - i * 78
        c.setFillColor(TEAL if i == 0 else DARKCARD); c.roundRect(xx, yy, 150, 50, 5, fill=1, stroke=0)
        write(c, lab, xx - 14, yy + 18, 15, COOL, 'Bold', 'right')
        write(c, val, xx + 75, yy + 16, 22, WHITE, 'Mono', 'center')
        if i < 3:
            c.setStrokeColor(CORAL); c.setLineWidth(2); x0 = xx + 75
            c.line(x0, yy - 2, x0, yy - 25); c.line(x0, yy - 25, x0 - 5, yy - 19); c.line(x0, yy - 25, x0 + 5, yy - 19)
    c.setFillColor(colors.HexColor('#BDD0D7')); c.setFont('Sans', 8)
    c.drawString(52, 22, FOOTER); c.drawRightString(908, 22, f'01 / {total:02d}')


def mode_strip(c, active):
    left, right, gap = 347, 908, 4
    cardw = (right - left - (len(MODES) - 1) * gap) / len(MODES)
    for i, label in enumerate(MODES):
        x = left + i * (cardw + gap); on = label == active
        c.setFillColor(TEAL if on else LIGHT); c.roundRect(x, 501, cardw, 22, 3, stroke=0, fill=1)
        write(c, label, x + cardw / 2, 507, 12, WHITE if on else MUTED, 'Bold' if on else 'Sans', 'center')


def build():
    global assets
    from modes_content import slides, MAIN_COUNT, SESSION_PLAN, COVER_CHAIN
    from modes_examples import verify, summary, ecb_picture
    verify()
    (ROOT / 'assets').mkdir(exist_ok=True)
    ecb_picture(ROOT / 'assets/ecb_plain.png', ROOT / 'assets/ecb_ecb.png', ROOT / 'assets/ecb_cbc.png')
    cache, mathdoc, assets = compile_equations([e for s in slides for e in math_walk(s['blocks'])])
    c = canvas.Canvas(str(OUT), pagesize=(W, H), initialFontName='Sans')
    c.setTitle('Lecture 04 — Block Cipher Modes of Operation'); c.setAuthor('MH6003 Cryptography lecture series')
    c.setSubject('ECB, CBC, CFB, OFB and CTR; IVs; partial blocks, padding and ciphertext stealing')
    seen = set()
    for n, s in enumerate(slides, 1):
        c.bookmarkPage(f'slide-{n}')
        if s['section'] not in seen:
            c.addOutlineEntry(s['section'].title(), f'slide-{n}', level=0, closed=False); seen.add(s['section'])
        elif n > MAIN_COUNT:
            c.addOutlineEntry(s['title'], f'slide-{n}', level=1, closed=False)
        if s['kind'] == 'cover':
            cover(c, len(slides), COVER_CHAIN); c.showPage(); continue
        dark = s['kind'] == 'divider'
        c.setFillColor(NAVY if dark else PAPER); c.rect(0, 0, W, H, stroke=0, fill=1)
        c.setFillColor(CORAL); c.rect(52, 492, 34, 4, stroke=0, fill=1)
        c.setFillColor(WHITE if dark else TEAL); c.setFont('Bold', 10); c.drawString(98, 490, s['section'])
        if s.get('mode') and not dark:
            mode_strip(c, s['mode'])
        fs = 34
        while pdfmetrics.stringWidth(s['title'], 'Bold', fs) > 856:
            fs -= .5
        if fs < 27:
            issues.append((n, 'title small', fs))
        c.setFont('Bold', fs); c.setFillColor(WHITE if dark else NAVY); c.drawString(52, 445, s['title'])
        top = 410
        if s['sub']:
            top = para(c, s['sub'], 52, top, 856, 16, WHITE if dark else MUTED) - 17
        if dark:
            for b in s['blocks']:
                top = para(c, b[1], 52, top, 820, 22, WHITE) - 22 if b[0] == 'p' else drawblocks(c, [b], 52, top, 856, n)
        else:
            top = drawblocks(c, s['blocks'], 52, top, 856, n)
        limit = 89 if s['take'] else 55
        if top + 13 < limit:
            issues.append((n, 'content reaches footer', round(top + 13, 1), s['title']))
        if s['take']:
            c.setFillColor(TEAL if dark else LIGHT); c.roundRect(52, 43, 856, 35, 5, stroke=0, fill=1)
            p = Paragraph(escape(s['take']), ParagraphStyle('take', parent=styles[13], textColor=WHITE if dark else INK))
            _, hh = p.wrap(830, 40)
            if hh > 20:
                issues.append((n, 'takeaway wraps', hh, s['take']))
            p.drawOn(c, 65, 60 - hh / 2)
        c.setFont('Sans', 8); c.setFillColor(colors.HexColor('#BDD0D7') if dark else MUTED)
        c.drawString(52, 22, s['source'] or ('MH6003 / LECTURE 04 / OPTIONAL REFERENCE' if n > MAIN_COUNT else FOOTER))
        c.drawRightString(908, 22, f'{n:02d} / {len(slides):02d}'); c.showPage()
    c.save()
    # Merge the typeset equations into their slides as vector content.
    reader = PdfReader(str(OUT)); writer = PdfWriter(clone_from=reader)
    for page, idx, llx, lly, scale, tx, ty in placements:
        t = Transformation().translate(-llx, -lly).scale(scale, scale).translate(tx, ty)
        writer.pages[page].merge_transformed_page(mathdoc.pages[idx], t)
    for p in writer.pages:
        p.compress_content_streams()
    tmp = OUT.with_suffix('.tmp.pdf')
    with open(tmp, 'wb') as f:
        writer.write(f)
    tmp.replace(OUT); cache.cleanup()
    (ROOT / 'slide_manifest.json').write_text(json.dumps(
        [{k: v for k, v in s.items() if k != 'blocks'} | {'n': i} for i, s in enumerate(slides, 1)],
        ensure_ascii=False, indent=2))
    (ROOT / 'layout_checks.json').write_text(json.dumps(dict(issues=issues, blocks=layout), indent=2))
    (ROOT / 'session_plan.json').write_text(json.dumps(SESSION_PLAN, ensure_ascii=False, indent=2))
    (ROOT / 'worked_examples.json').write_text(json.dumps(summary(), ensure_ascii=False, indent=2))
    print('Slides', len(slides), 'Teaching', MAIN_COUNT, 'Appendix', len(slides) - MAIN_COUNT,
          'Equations', len(placements), 'Layout issues', issues)
    if issues:
        raise SystemExit('Fix layout issues before publishing.')


if __name__ == '__main__':
    build()
