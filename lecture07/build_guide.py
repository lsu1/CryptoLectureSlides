"""Build the Lecture 07 instructor guide from the editable slide records (Lecture 05 format)."""
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from mac_content import MAIN_COUNT, SESSION_PLAN, slides
import mac_examples as X
from mac_examples import hx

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



def words(b, n=None):
    v = b.hex().upper() if isinstance(b, bytes) else hx(b, 32)
    v = v if n is None else v[:n]
    return ' '.join(v[i:i + 8] for i in range(0, len(v), 8))


teaching = sum(r['minutes'] for r in SESSION_PLAN if r['kind'] == 'teaching')
breaks = [r for r in SESSION_PLAN if r['kind'] == 'break']
raw = [r['raw_minutes'] for r in SESSION_PLAN if r['kind'] == 'teaching']
OPTIONAL = ['Attack 2 on the toy CBC-MAC', 'The envelope: recovering 32 key bits', 'Exercise: prepare an HMAC key',
            'Solution: prepare an HMAC key', 'Toy: recover H after an IV repeat']
saved = sum(slides[at(t) - 1]['minutes'] for t in OPTIONAL)
SECTION_NAMES = {'CBC-MAC': 'CBC-MAC', 'CMAC': 'CMAC', 'MACS FROM HASH FUNCTIONS': 'MACs from hash functions',
                 'AES-GCM': 'AES-GCM', 'LECTURE 07': 'Opening'}


def section_name(name):
    return SECTION_NAMES.get(name, name.capitalize())


def rng(a, b):
    return f'{at(a)}–{at(b)}'


# ------------------------------------------------------------------ page 1
page('Lecture 07 / instructor guide')
p(f'Message authentication codes • {MAIN_COUNT} main pages, including 1 break page, plus {len(slides) - MAIN_COUNT} '
  f'optional appendix pages. The session has {teaching} teaching minutes and one {breaks[0]["minutes"]}-minute break: '
  f'2 hours 10 minutes in all. Times below count from the start of the lecture.')
h('Session plan')
table(['Time', 'Slides', 'Focus'],
      [[clock(r['start'], r['minutes']), span(r['slides']), r['label']] for r in SESSION_PLAN], [117, 48, 334])
h('Teaching approach')
p('The lecture follows the supplied reference deck in its order. Part 1 defines a MAC, its two security parameters '
  'and its two security requirements, then builds MACs from a block cipher: CBC-MAC and the reference’s two forgeries '
  'on it, and CMAC with its subkeys K₁ and K₂ and its birthday bound. Part 2 builds MACs from a hash function: the key '
  'prefix (length extension), the key suffix (birthday forgery), the envelope (key recovery) and HMAC. It then motivates '
  'authenticated encryption, Encrypt-then-MAC and the AEAD interface, and works through AES-GCM: setup, counter mode, '
  'GHASH, the tag, verification, and why a repeated IV breaks both confidentiality and authentication.')
p('Four threads carry the numbers. The 16-bit toy block cipher Eₖ of Lectures 02 and 04 runs a toy CBC-MAC, both '
  'forgeries and a toy CMAC birthday forgery. NIST’s AES-CMAC example key gives real subkeys and a real tag. SHA-256 '
  'from Lecture 06 gives a working length-extension forgery and an HMAC test case. A standard AES-GCM test case is '
  'followed through every step, and a toy GHASH in the Lecture 03 field GF(2⁸) shows how an IV repeat reveals H.')
h('Pacing')
p(f'The per-slide estimates total about {round(raw[0], 1)} and {round(raw[1], 1)} minutes for the two parts. The notes '
  f'below are scaled to 60 minutes each. Part 2 is the denser half. If it runs long, these slides can be skipped '
  f'without breaking the thread, saving about {round(saved)} minutes in total: '
  + ', '.join(f'{at(t)} <i>{escape(t)}</i>' for t in OPTIONAL) + '. The first of them is in Part 1.')
table(['Exercise', 'Slides', 'Format', 'Skill checked'], [
    ['Why 2⁻ⁿ?', rng('Exercise: why 2⁻ⁿ?', 'Solution: why 2⁻ⁿ?'), 'Individual · 2 min',
     'Forgery probability of a guessed n-bit tag'],
    ['When must a CMAC key be replaced?', rng('Exercise: when must a CMAC key be replaced?',
                                               'Solution: when must a CMAC key be replaced?'),
     'Individual · 2 min', 'The birthday bound 2ⁿᐟ² in tags and in time'],
    ['Prepare an HMAC key', rng('Exercise: prepare an HMAC key', 'Solution: prepare an HMAC key'),
     'Individual · 1 min', 'K′, ipad and opad']], [140, 50, 95, 214])

# ------------------------------------------------------------------ page 2
page('Coverage and worked checkpoints')
h('Coverage of the supplied reference')
table(['Reference pages', 'Topic', 'Slides in this deck'], [
    ['1–3', 'Cover, course outline, recommended reading', f'1–{at("Today: message authentication")}; reading in this guide'],
    ['4–9', 'Message authentication and data integrity; what a MAC is; key and tag size; two requirements; constructions',
     rng('01 / Message authentication codes', 'MAC constructions')],
    ['10–15', 'CBC-MAC; attack 1 (splicing); attack 2 (length padding)', secs('CBC-MAC')],
    ['16–20', 'CMAC: the two cases, deriving K₁ and K₂, the birthday bound', secs('CMAC')],
    ['21–30', 'Key prefix, key suffix, envelope; HMAC and its specification', secs('MACS FROM HASH FUNCTIONS')],
    ['31–36', 'Authenticated encryption, associated data, Encrypt-then-MAC, standardized AEAD, AEAD interface',
     secs('AUTHENTICATED ENCRYPTION')],
    ['37–50', 'AES-GCM: setup, counter mode, GHASH input, GHASH, tag, data flow, verification, security, masking and '
              'solving F(H), IV requirement, IV reuse', rng('06 / AES-GCM', 'IV reuse breaks authentication')
     + f', {at("Toy: recover H after an IV repeat")}'],
    ['51–52', 'CAESAR; Ascon', str(at('CAESAR and Ascon'))],
    ['53', 'Summary', str(at('Summary'))]], [80, 260, 159])
p('No topic outside the reference has been added. The reference’s pages 46 and 47 (masking, and solving F(H) with '
  'Cantor–Zassenhaus) are merged into one slide, and pages 51 and 52 into another. The additions are worked numbers: '
  'the toy CBC-MAC and both forgeries, the toy CMAC birthday forgery, real AES-CMAC subkeys and tag, a SHA-256 length '
  'extension, an HMAC-SHA-256 test case, a counter-mode bit flip, a full AES-GCM test case, a real IV-reuse example, '
  'the toy recovery of H, three exercises and two appendix pages, all generated and checked by mac_examples.py.',
  'small')
h('Worked checkpoints')
table(['Checkpoint', 'Verified values'], [
    ['Tag guessing', '; '.join(f'n = {n}: {p1:.1e} per guess, {pm:.1e} for 10⁶ guesses' for n, p1, pm in X.GUESS_ROWS)
     + '.'],
    ['Toy CBC-MAC', f'"OKGO" = 4F4B 474F: Eₖ(4F4B) = EC4E, EC4E ⊕ 474F = AB01, Eₖ(AB01) = {hx(X.CBC_TAG)} = tag.'],
    ['Attack 1', f't("OKGO") = {hx(X.A1_T)}, t("NONOGO") = {hx(X.A1_T2)}; forged '
                 f'{" ".join(map(hx, X.A1_FORGED))} has tag {hx(X.A1_FORGED_TAG)}.'],
    ['Attack 2', f't₁ = {hx(X.A2_T1)}, t₂ = {hx(X.A2_T2)}, t₃ = {hx(X.A2_T3)}; '
                 f'M₄′ = {" ".join(map(hx, X.A2_M4P))} has tag {hx(X.A2_T4)}.'],
    ['Toy CMAC birthday', f'Collision after {X.B_QUERIES} queries (i = {hx(X.B_M[0])} and {hx(X.B_M2[0])}, tag '
                          f'{hx(X.B_TAG)}); M″ and M‴ both have tag {hx(X.B_FORGE_TAG)}.'],
    ['CMAC bound', '2³² tags take 4,295 s ≈ 72 minutes at 10⁶ per second; 2⁶⁴ tags take about '
                   f'{X.CMAC_BOUND[1][2] / X.YEAR:,.0f} years.'],
    ['AES-CMAC subkeys', f'W = {words(X.CMAC_W)}; K₁ = {words(X.CMAC_K1)}; K₂ = {words(X.CMAC_K2)}.'],
    ['AES-CMAC tags', f'16-byte message: {words(X.CMAC_TAG_16)}; empty message: {words(X.CMAC_TAG_0)}.'],
    ['Length extension', f'{len(X.LE_PAD)} padding bytes; forged tag {words(X.LE_FORGED_TAG, 16)} … equals '
                         f'SHA-256(K ∥ forged message).'],
    ['HMAC-SHA-256', f'Key "Jefe": inner {words(X.HMAC_INNER, 16)} …, tag {words(X.HMAC_TAG)}.'],
    ['Bit flip', 'Δ = 00 00 00 00 08 00 00 turns "PAY 100" into "PAY 900".'],
    ['AES-GCM test case', f'H = {words(X.GCM["H"])}; M = {words(X.GCM["M"])}; C = {words(X.GCM["C"])}; '
                          f'S = {words(X.GCM["S"])}; T = {words(X.GCM["T"])}.'],
    ['IV reuse', f'"MEET AT THE DOCK" and its ciphertext reveal "{X.REUSE_RECOVERED.decode()}" from the second '
                 f'ciphertext under the same key and IV.'],
    ['Toy GHASH', f'H = {hx(X.TOY_H, 2)}, mask = {hx(X.TOY_MASK, 2)}; T ⊕ T′ leaves the roots '
                  f'{", ".join(hx(h, 2) for h in X.TOY_CANDIDATES)}; a third record leaves {hx(X.TOY_H, 2)}.']],
      [110, 389])

# ------------------------------------------------------------------ page 3
page('Notes on accuracy and wording')
p('<b>The toy cipher.</b> Eₖ is the 16-bit toy block cipher of Lectures 02 and 04 (Eₖ(4F4B) = EC4E, as in Tutorial 3); '
  'it has no security and only shows data flow. Appendix A1 lists every Eₖ value used in the CBC-MAC examples. The '
  'toy length padding (one block holding the bit length) is a simplification: the reference does not fix a padding '
  'format, and its attack works for any length padding.')
p('<b>CBC-MAC attack 2.</b> The reference assumes that M₁ and M₂ have the same length; this is what makes the final '
  'length block a₁ the same in M₃ and M₄. The slide keeps the assumption.')
p('<b>CMAC.</b> The four changes, the two final-block cases and the subkey polynomials are the reference’s. “XOR 87 '
  '(or 1B) into the last byte” is the same reduction written as a byte operation; the link to Lecture 03’s xtime is '
  'an analogy, not a claim that the fields are the same. The real subkeys and tags use NIST’s AES-CMAC example key '
  'and message, recomputed with the Lecture 03 AES and checked against the cryptography package. The toy birthday '
  'forgery uses three-block messages and a fixed secret K₁; the reference’s example has five blocks. A single run '
  f'needed {X.B_QUERIES} queries, against about 302 on average.')
p('<b>MACs from hash functions.</b> The verdicts (insecure, not very strong) and the envelope attack steps, including '
  'about 2ⁿᐟ²⁺⁰ᐧ⁵ requested tags, are the reference’s. The length-extension forgery is new as a worked example: the key '
  'is a fixed random value that the attacker never uses, and the forged tag was compared with SHA-256 of the key and '
  'the forged message. The reference names HMAC “a NIST standard (2002, FIPS 198a)”; the current revision is FIPS '
  '198-1 (2008), which this guide mentions for questions only.')
p('<b>Authenticated encryption.</b> The “PAY 100” bit flip is a new worked example of the reference’s point that '
  'encryption alone does not detect tampering. The AEAD examples (AES-GCM, ChaCha20–Poly1305, AES-CCM and '
  'Ascon-AEAD128) and the TLS 1.3 remark are the reference’s.')
p('<b>AES-GCM.</b> The worked values are the standard test case with key 0, IV 0 and one zero plaintext block; every '
  'value was recomputed and checked against the cryptography package. The GF(2¹²⁸) products are given, not computed '
  'by hand; GCM’s bit ordering inside GHASH is not discussed. The cost of Cantor–Zassenhaus, O(d³ + d² log q), is '
  'the reference’s and is in the notes only. The IV-reuse ciphertexts were produced for the slide with a fixed key and '
  'IV. The toy recovery of H uses GF(2⁸) with the AES polynomial and exhaustive search over 256 values in place of '
  'factoring; it is a teaching device, not GCM.')
p('<b>CAESAR and Ascon.</b> The dates, the 56 submissions, the portfolio and NIST SP 800-232 (final in August 2025) '
  'are the reference’s; the reference’s two pages are merged into one table.')
h('Appendix index')
for t in slides[MAIN_COUNT:]:
    n = index[t['title']]
    desc = {
        'A1': 'Every toy-cipher value Eₖ(x) used by the CBC-MAC examples, so students can check each chain.',
        'A2': 'Test values for AES-CMAC, HMAC-SHA-256 and AES-GCM, for checking implementations.',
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
p('Wu Hongjun, <i>MH4311 Cryptography, Lecture 11: Message Authentication Code</i> (53 pages). The new deck keeps its '
  'order and content. The cover, outline and reading pages are consolidated, and the figures are redrawn as original '
  'diagrams and tables. The original PDF is cited but not redistributed.')
h('Reading (as recommended in the reference)')
p('Stinson &amp; Paterson, <i>Cryptography: Theory and Practice</i> (CTP), Section 4.4. Menezes, van Oorschot &amp; '
  'Vanstone, <i>Handbook of Applied Cryptography</i> (HAC), Section 9.5. Section numbering varies by edition. NIST SP '
  '800-38B (CMAC) and FIPS 198a (HMAC), as listed in the reference. Wikipedia, “Message authentication code”, '
  '“CBC-MAC”, “CMAC” and “HMAC”.')
h('Worked-example provenance')
p('All numerical values are produced by mac_examples.py and checked by its verify() function. It uses the toy block '
  'cipher of lecture02/crypto_examples.py, the AES of lecture03/aes_trace.py and the SHA-256 internals of '
  'lecture06/hash_examples.py, implements CMAC, GHASH and GCM in plain Python, and checks them against the '
  'cryptography package (CMAC, AESGCM) and Python’s hmac and hashlib modules.')
h('Edit, build and inspect')
p('Requirements: Python 3, ReportLab, pypdf, pdfplumber, Pillow, the cryptography package, the DejaVu Sans / Sans Mono '
  'fonts, and pdfLaTeX with amsmath, amssymb, Latin Modern, xcolor and preview. PyMuPDF is not needed. Run '
  '<b>python mac_examples.py</b>, <b>python build_lecture.py</b>, <b>python build_guide.py</b>, '
  '<b>python validate.py</b>, then <b>python package_source.py</b> from lecture07. Edit mac_content.py for slide '
  'text, notes and pacing, mac_examples.py for numbers, and mac_diagrams.py for figures. Inspect the rendered '
  'pages after edits as well as running the checks.')


def footer(canvas, doc):
    canvas.setFillColor(TEAL); canvas.setFont('Sans', 8)
    canvas.drawString(48, 28, 'LECTURE 07 / INSTRUCTOR GUIDE'); canvas.drawRightString(547, 28, str(doc.page))


class GuideCanvas(Canvas):
    def __init__(self, *args, **kwargs):
        kwargs['initialFontName'] = 'Sans'
        super().__init__(*args, **kwargs)


if __name__ == '__main__':
    doc = SimpleDocTemplate(str(ROOT / 'Lecture07_Instructor_Guide.pdf'), pagesize=(595, 842),
                            leftMargin=42, rightMargin=42, topMargin=43, bottomMargin=47,
                            title='Lecture 07 — Instructor Guide', author='MH6003 Cryptography lecture series')
    doc.build(story, onFirstPage=footer, onLaterPages=footer, canvasmaker=GuideCanvas)
    print('Lecture07_Instructor_Guide.pdf built')
