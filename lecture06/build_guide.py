"""Build the Lecture 06 instructor guide from the editable slide records (Lecture 05 format)."""
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from hash_content import MAIN_COUNT, SESSION_PLAN, slides
import hash_examples as X
from hash_examples import hx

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


index = {s['title']: n for n, s in enumerate(slides, 1)}
sections = defaultdict(list)
for n, s in enumerate(slides[:MAIN_COUNT], 1):
    sections[s['section']].append(n)


def span(numbers):
    return str(numbers[0]) if numbers[0] == numbers[-1] else f'{numbers[0]}–{numbers[-1]}'


def secs(*names):
    return span(sorted(n for name in names for n in sections[name]))


def at(title):
    return index[title]


def pace(minutes):
    seconds = max(5, round(minutes * 60 / 5) * 5)
    whole, rest = divmod(seconds, 60)
    return ((f'{whole} min' if whole else '') + (f' {rest} sec' if rest else '')).strip()


def clock(start, minutes):
    hh, mm = map(int, start.split(':'))
    end = hh * 60 + mm + minutes
    return f'{start}–{end // 60}:{end % 60:02d}'




teaching = sum(r['minutes'] for r in SESSION_PLAN if r['kind'] == 'teaching')
breaks = [r for r in SESSION_PLAN if r['kind'] == 'break']
raw = [r['raw_minutes'] for r in SESSION_PLAN if r['kind'] == 'teaching']
OPTIONAL = ['Exercise: run the toy hash', 'Solution: run the toy hash', 'KECCAK-p is a permutation, not a bit shuffle',
            'Exercise: follow one lane', 'Solution: follow one lane']
saved = sum(slides[at(t) - 1]['minutes'] for t in OPTIONAL)
SECTION_NAMES = {'MERKLE–DAMGÅRD STRUCTURE': 'Merkle–Damgård structure', 'MD5, SHA-1 AND SHA-2': 'MD5, SHA-1 and SHA-2',
                 'SHA-3': 'SHA-3'}


def section_name(name):
    return SECTION_NAMES.get(name, name.capitalize())


def appendix(title):
    return next(n for n, s in enumerate(slides, 1) if s['title'].endswith(' / ' + title))


# ------------------------------------------------------------------ page 1
page('Lecture 06 / instructor guide')
p(f'Hash functions • {MAIN_COUNT} main pages, including 1 break page, plus {len(slides) - MAIN_COUNT} optional appendix '
  f'pages. The session has {teaching} teaching minutes and one {breaks[0]["minutes"]}-minute break: 2 hours 10 '
  f'minutes in all. Times below count from the start of the lecture.')
h('Session plan')
table(['Time', 'Slides', 'Focus'],
      [[clock(r['start'], r['minutes']), span(r['slides']), r['label']] for r in SESSION_PLAN], [117, 48, 334])
h('Teaching approach')
p('The lecture follows the supplied reference deck in its order. Part 1 defines a hash function, states the three '
  'security properties with their generic costs, and measures them on a 16-bit toy hash: a preimage after tens of '
  'thousands of trials, a collision after only 156 evaluations. It then builds a hash function: the iterative structure, '
  'the partial-block problem, Merkle–Damgård padding (with the reference’s six padding exercises), and the '
  'Davies–Meyer and Matyas–Meyer–Oseas compression functions, run by hand on a 4-bit toy. Part 2 surveys MD4, MD5 '
  'and the SHA family, opens SHA-1 and SHA-256 with worked message-expansion words for "abc", and then covers SHA-3: '
  'the sponge, rate and capacity, pad10*1, the 5 × 5 state and the five round steps θ, ρ, π, χ and ι.')
p('Three threads carry the numbers. The toy hash h₁₆ (the first 16 bits of SHA-256) makes the generic attacks '
  'concrete. The message "abc" is padded for SHA-256 in Part 1, expanded by SHA-1 and SHA-256 in Part 2, and hashed '
  'by SHA3-256 at the end. The Lecture 02 toy S-box serves as a 4-bit block cipher for the compression functions.')
h('Pacing')
p(f'The per-slide estimates total about {round(raw[0])} and {round(raw[1], 1)} minutes for the two parts. The notes '
  f'below are scaled to 60 minutes each. If a part runs long, these slides can be skipped without breaking the '
  f'thread, saving about {round(saved)} minutes in total: '
  + ', '.join(f'{at(t)} <i>{escape(t)}</i>' for t in OPTIONAL) + '.')
table(['Exercise', 'Slides', 'Format', 'Skill checked'], [
    ['How long should a digest be?', f'{at("Exercise: how long should a digest be?")}–{at("Solution: how long should a digest be?")}',
     'Individual · 2 min', 'Generic preimage and collision costs; the smallest safe n'],
    ['Padding with 512-bit blocks', f'{at("Exercise: padding with 512-bit blocks")}–{at("Solution: padding with 512-bit blocks")}',
     'Pairs · 3 min', 'Merkle–Damgård padding, including the 447/448 boundary'],
    ['Run the toy hash', f'{at("Exercise: run the toy hash")}–{at("Solution: run the toy hash")}',
     'Individual · 2 min', 'One Davies–Meyer chain with the toy S-box'],
    ['How many blocks?', f'{at("Exercise: how many blocks?")}–{at("Solution: how many blocks?")}',
     'Individual · 2 min', 'pad10*1 for SHA3-256'],
    ['Follow one lane', f'{at("Exercise: follow one lane")}–{at("Solution: follow one lane")}',
     'Individual · 1 min', 'Reading the ρ table and applying the π rule']], [130, 50, 95, 224])

# ------------------------------------------------------------------ page 2
page('Coverage and worked checkpoints')
h('Coverage of the supplied reference')
table(['Reference pages', 'Topic', 'Slides in this deck'], [
    ['1–3', 'Cover, course outline, recommended reading', f'1–{at("Today: hash functions")}; reading in this guide'],
    ['4–5', 'What a hash function is; can a digest represent one message?',
     f'{at("Any length in, fixed length out")}–{at("Can a digest stand for one message?")}'],
    ['6–10', 'Image and preimage; preimage, second-preimage and collision resistance', secs('SECURITY PROPERTIES')],
    ['11–17', 'Iterative structure, partial blocks, Merkle–Damgård padding and the padding exercises',
     secs('MERKLE–DAMGÅRD STRUCTURE')],
    ['18–20', 'Compression functions: Davies–Meyer, Matyas–Meyer–Oseas', secs('COMPRESSION FUNCTIONS')],
    ['21–35', 'MD4, MD5, the SHA family, SHA-1, SHA-256, SHA-512',
     secs('MD5, SHA-1 AND SHA-2') + f', appendix {appendix("SHA-512 in detail")}'],
    ['36–56', 'SHA-3: timeline, family, sponge, rate and capacity, padding, state, θ ρ π χ ι, parameters, SHA3-256',
     secs('SHA-3')],
    ['57–59', 'Applications: signatures, key and random-number generation, checksums', secs('APPLICATIONS')],
    ['60', 'Summary', str(at('Summary'))]], [80, 260, 159])
p('No topic outside the reference has been added. The additions are worked numbers: the toy hash h₁₆ and its two '
  'searches, the toy Merkle–Damgård padding, the 4-bit Davies–Meyer and Matyas–Meyer–Oseas toys, the "abc" padding '
  'and expansion words, the SHA-3 block counts and step examples, five exercises and two appendix pages, all '
  'generated and checked by hash_examples.py.', 'small')
h('Worked checkpoints')
table(['Checkpoint', 'Verified values'], [
    ['Toy preimage', f'h₁₆("{X.PREIMAGE_TARGET_MSG}") = {hx(X.PREIMAGE_TARGET, 4)}; searching m1, m2, … finds '
                     f'"{X.PREIMAGE_FOUND}" after {X.PREIMAGE_TRIALS:,} trials (2¹⁶ = 65,536 expected).'],
    ['Toy collision', f'h₁₆("{X.COLLISION_A}") = h₁₆("{X.COLLISION_B}") = {hx(X.COLLISION_VALUE, 4)} after '
                      f'{X.COLLISION_EVALS} evaluations (50% point ≈ {round(X.BIRTHDAY_16)}).'],
    ['Padding exercise', 'Zeros z = (447 − L) mod 512: ' + '; '.join(f'L = {L}: z = {z}, {b} block{"s" if b > 1 else ""}'
                                                               for L, z, _, b in X.PAD_ROWS) + '.'],
    ['Toy MD padding', f'{X.ZERO_A} → {X.TOY_PADDED[0]}; {X.ZERO_B} → {X.TOY_PADDED[1]} (16-bit blocks, 4-bit length).'],
    ['"abc" for SHA-256', f'M₀ = {hx(X.ABC_WORDS[0])}, M₁ … M₁₄ = 0, M₁₅ = {hx(X.ABC_WORDS[15])}; 423 zeros.'],
    ['Toy Davies–Meyer', 'Hᵢ = S(Hᵢ₋₁ ⊕ mᵢ) ⊕ Hᵢ₋₁, IV = 0. B 3 7: ' + ', '.join(f'{v:X}' for v in X.DM_CHAIN)
     + '. Exercise 2 9: ' + ', '.join(f'{v:X}' for v in X.DM_EX_CHAIN) + '. Toy MMO, B 3 7: '
     + ', '.join(f'{v:X}' for v in X.MMO_CHAIN) + '.'],
    ['SHA-1 expansion', f'W₁₆ = {hx(X.SHA1_W16)}, W₁₇ = {hx(X.SHA1_W[17])}, W₁₈ = {hx(X.SHA1_W18)}.'],
    ['SHA-256 expansion', f'W₁₆ = {hx(X.SHA256_W[16])}; W₁₇ = σ₁(00000018) = {hx(X.SIGMA1_PARTS[0])} ⊕ '
                          f'{hx(X.SIGMA1_PARTS[1])} ⊕ 0 = {hx(X.SHA256_W17)}.'],
    ['Digests of "abc"', 'SHA-1, SHA-256 and SHA3-256 recomputed by the plain implementations in hash_examples.py '
                         'and matched against hashlib; MD5 and SHA-512 from hashlib (appendix A2).'],
    ['SHA-3 padding', 'Zeros z = (−L − 4) mod 1088: ' + '; '.join(f'L = {L:,}: z = {z}, {b} block{"s" if b > 1 else ""}'
                                                            for L, z, b in X.SHA3_ROWS) + '.'],
    ['Keccak steps', f'ρ offsets re-derived and equal to the reference table; π: A[1,2] → B[2,3], A[3,1] → B[1,4] with '
                     f'r(3,1) = 55; χ on 1 0 1 1 0 gives 0 0 1 0 0 and χ is a bijection on 5-bit rows; θ toy: '
                     f'D[2] = 10110001; RC₀ = 1.'],
    ['Checksums', f'SHA-256 of "{X.CHECK_A}" and "{X.CHECK_B}" differ in {X.CHECK_BITS} of 256 bits.']], [120, 379])

# ------------------------------------------------------------------ page 3
page('Notes on accuracy and wording')
p('<b>The toy hash.</b> h₁₆ is SHA-256 truncated to 16 bits, a teaching device. The trial counts are single runs over '
  'the messages m1, m2, …; another target or naming scheme gives different counts, near 65,536 and 302 on average. '
  'The preimage found for "hash" is also a second preimage of the message "hash", which the second-preimage slide '
  'points out.')
p('<b>The smallest digest length.</b> The reference asks the question without answering it on the page. The answer on '
  'the slide uses the reference’s own facts: SHA-1 broken in practice in 2017, and the 112-bit collision strength of '
  'the smallest SHA-3 function. “256 bits is the common choice” is a recommendation, not a standard’s requirement.')
p('<b>Merkle–Damgård padding.</b> The exercises use the reference’s parameters (512-bit blocks, 64-bit length). '
  'SHA-384 and SHA-512 use 1024-bit blocks and a 128-bit length; this appears in the notes only. The toy padding '
  '(16-bit blocks, 4-bit length) is new and exists only to show why the length field removes the reference’s '
  'zero-padding collision.')
p('<b>Compression-function toys.</b> Eₖ(x) = S(x ⊕ k) with the Lecture 02 S-box is a keyed 4-bit permutation, so it '
  'is a block cipher in the formal sense, but it has no security. The toy shows data flow only. Padding is omitted '
  'in the toy chains. The remark that the feed-forward is what prevents stepping backwards is in the notes, for '
  'questions only.')
p('<b>SHA-1 and SHA-2.</b> The equations, step counts, word sizes and rotation amounts are the reference’s. The '
  'reference marks the Davies–Meyer feed-forward of SHA-1 as addition modulo 2³²; the side-by-side slide says so for '
  'all three functions. The 2⁶⁹ figure for SHA-1 and the dates are quoted from the reference. The expansion words for '
  '"abc" come from implementations checked against hashlib.')
p('<b>SHA-3.</b> Content follows pages 36 to 56 of the reference. The θ example uses toy 8-bit lanes to keep the '
  'numbers short; the rule is the reference’s. The reference gives only RC₀. Of the 24 round constants, two values '
  'occur twice (rounds 5 and 22, and rounds 6 and 20), so “ι makes the rounds distinct” is best read as “the rounds '
  'are not all identical”; the slide’s takeaway, that without ι every round would be the same function, is exact. '
  'In bytes, the suffix 01 and the first pad bit of "abc" appear as the byte 06 and the final 1 as 80, because Keccak '
  'reads bits from the low end of each byte; the slides count bits only.')
p('<b>Applications.</b> The Ubuntu checksum is quoted from the reference; it was not recomputed for this package. '
  'The pair of short messages was hashed for the slide. The reference’s photograph is omitted and its figures are '
  'redrawn as original diagrams and tables.')
h('Appendix index')
for t in slides[MAIN_COUNT:]:
    n = index[t['title']]
    desc = {
        'A1': 'SHA-512’s message expansion, σ and Σ functions, from pages 32 to 35 of the reference.',
        'A2': 'The digests of "abc" under MD5, SHA-1, SHA-256, SHA-512 and SHA3-256, for checking implementations.',
    }[t['title'][:2]]
    story.append(KeepTogether([Paragraph(f'{n}. {escape(t["title"])}', styles['notehead']),
                               Paragraph(desc, styles['note'])]))

# ------------------------------------------------------------------ slide-by-slide
page('Slide-by-slide teaching notes')
p('The following notes are generated from the editable slide records. Per-slide allocations are rounded to five '
  'seconds; the session table controls the timings. Show each worked answer only after the corresponding '
  'calculation pause.', 'small')
previous = None
for n, s in enumerate(slides[:MAIN_COUNT], 1):
    head = []
    if s['section'] != previous:
        head.append(Paragraph(escape(section_name(s['section'])), styles['section']))
        previous = s['section']
    tag = '  ·  optional if time is short' if s['title'] in OPTIONAL else ''
    story.append(KeepTogether(head + [Paragraph(f'{n}. {escape(s["title"])} / about {pace(s["minutes"])}{tag}',
                                                styles['notehead']),
                                      Paragraph(escape(s['notes']), styles['note'])]))

# ------------------------------------------------------------------ sources
page('Sources, reading and rebuilding')
h('Scope reference')
p('Wu Hongjun, <i>MH4311 Cryptography, Lecture 10: Hash Functions</i> (60 pages). The new deck keeps its order and '
  'content. The cover, outline and reading pages are consolidated, and the photograph and figures are replaced by '
  'tables and original diagrams. The original PDF is cited but not redistributed.')
h('Reading (as recommended in the reference)')
p('Stinson &amp; Paterson, <i>Cryptography: Theory and Practice</i> (CTP), Sections 4.1, 4.2 and 4.3. Menezes, van '
  'Oorschot &amp; Vanstone, <i>Handbook of Applied Cryptography</i> (HAC), Sections 9.1 to 9.4. Section numbering '
  'varies by edition. Wikipedia, “Cryptographic hash function”, “Merkle–Damgård construction”, “SHA-1”, “SHA-2” and '
  '“SHA-3”. The full SHA-1 and SHA-2 specifications: NIST FIPS 180-2 (with change notice), as listed in the '
  'reference; SHA-3: NIST FIPS 202.')
h('Worked-example provenance')
p('All numerical values are produced by hash_examples.py and checked by its verify() function. It implements SHA-1, '
  'SHA-256 and SHA3-256 (with the KECCAK-p steps θ, ρ, π, χ and ι) in plain Python and checks them against Python’s '
  'hashlib on several messages, and it uses the Lecture 02 toy S-box (lecture02/crypto_examples.py) for the '
  'compression-function toys.')
h('Edit, build and inspect')
p('Requirements: Python 3, ReportLab, pypdf, pdfplumber, Pillow, the DejaVu Sans / Sans Mono fonts, and pdfLaTeX '
  'with amsmath, amssymb, Latin Modern, xcolor and preview. PyMuPDF is not needed. Run '
  '<b>python hash_examples.py</b>, <b>python build_lecture.py</b>, <b>python build_guide.py</b>, '
  '<b>python validate.py</b>, then <b>python package_source.py</b> from lecture06. Edit hash_content.py for slide '
  'text, notes and pacing, hash_examples.py for numbers, and hash_diagrams.py for figures. Inspect the rendered '
  'pages after edits as well as running the checks.')


def footer(canvas, doc):
    canvas.setFillColor(TEAL); canvas.setFont('Sans', 8)
    canvas.drawString(48, 28, 'LECTURE 06 / INSTRUCTOR GUIDE'); canvas.drawRightString(547, 28, str(doc.page))


class GuideCanvas(Canvas):
    def __init__(self, *args, **kwargs):
        kwargs['initialFontName'] = 'Sans'
        super().__init__(*args, **kwargs)


if __name__ == '__main__':
    doc = SimpleDocTemplate(str(ROOT / 'Lecture06_Instructor_Guide.pdf'), pagesize=(595, 842),
                            leftMargin=42, rightMargin=42, topMargin=43, bottomMargin=47,
                            title='Lecture 06 — Instructor Guide', author='MH6003 Cryptography lecture series')
    doc.build(story, onFirstPage=footer, onLaterPages=footer, canvasmaker=GuideCanvas)
    print('Lecture06_Instructor_Guide.pdf built')
