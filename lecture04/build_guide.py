"""Build the Lecture 04 instructor guide from the editable slide records (Lecture 02 format)."""
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from modes_content import MAIN_COUNT, SESSION_PLAN, slides
import modes_examples as X
from modes_examples import h as hx, E, D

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
breaks = sum(r['minutes'] for r in SESSION_PLAN if r['kind'] == 'break')
raw = sum(r.get('raw_minutes', 0) for r in SESSION_PLAN)
OPTIONAL = ['Compare CBC with CFB', 'OFB vs CFB: what is fed back?', 'CTR: a final partial block needs no padding',
            'Removing bit padding']
saved = sum(slides[at(t) - 1]['minutes'] for t in OPTIONAL)

# ------------------------------------------------------------------ page 1
page('Lecture 04 / instructor guide')
p(f'Block cipher modes of operation • {MAIN_COUNT} main pages, including 1 break page, plus '
  f'{len(slides) - MAIN_COUNT} optional appendix pages. The session contains {teaching} teaching minutes and a '
  f'{breaks}-minute break. Times below count from the start of the lecture.')
h('Session plan')
table(['Time', 'Slides', 'Focus'],
      [[clock(r['start'], r['minutes']), span(r['slides']), r['label']] for r in SESSION_PLAN], [117, 48, 334])
h('Teaching approach')
p('One example runs through the whole lecture. Eₖ is the Lecture 02 toy cipher, used purely as a lookup table, and '
  'the message “NONOGO” has two equal blocks on purpose. Every mode encrypts the same three blocks with the same IV '
  '(5A3C) or nonce (7C). Students can therefore compare the modes by looking at the numbers: ECB repeats a '
  'ciphertext block; the other four modes do not.')
p('Part 1 builds the security argument around the IV. ECB shows what goes wrong without one. CBC introduces it, and '
  'two worked attacks show why it must be fresh and unpredictable. CFB ends the first hour as a second '
  'ciphertext-feedback mode. Part 2 covers OFB and CTR, the modes that XOR the plaintext with block-cipher outputs, '
  'connects their IV-reuse failure to the Lecture 02 pad-reuse lesson, and then treats the final partial block. The '
  'allocations include board work, the three exercises, and questions.')
h('Pacing')
p(f'At about 2.3 minutes per content slide (the Lecture 02 pace) the deck fits two 60-minute blocks. The per-slide '
  f'estimates in the source total about {round(raw)} minutes if every exercise and discussion runs to full length; '
  f'the notes below are scaled to the {teaching} scheduled minutes. If the session runs long, skip slides '
  f'{", ".join(str(at(t)) for t in OPTIONAL)} (about {round(saved)} minutes). Their content is repeated in the '
  f'comparison table (slide {at("Comparison of the five modes")}) and the summary (slide {at("Summary")}).')
table(['Exercise', 'Slides', 'Format', 'Skill checked'], [
    ['Decrypt block 2 in CBC', f'{at("Exercise: decrypt block 2")}–{at("Solution: decrypt block 2")}',
     'Individual · 3 min', 'Apply Pᵢ = Dₖ(Cᵢ) ⊕ Cᵢ₋₁; see why decryption is parallel'],
    ['Recover the second message', f'{at("Exercise: recover the second message")}–{at("Solution: recover the second message")}',
     'Pairs · 3 min', 'Exploit a reused CTR nonce with one known plaintext'],
    ['Remove the padding', f'{at("Exercise: remove the padding")}–{at("Solution: remove the padding")}',
     'Individual · 2 min', 'Validate and strip PKCS#7 padding']], [140, 50, 95, 214])

# ------------------------------------------------------------------ page 2
page('Coverage and worked checkpoints')
h('Coverage of the supplied reference')
table(['Reference pages', 'Topic', 'Slides in this deck'], [
    ['1–3', 'Cover, course outline, recommended reading', '1–2; reading moved to this guide'],
    ['4–5', 'Fixed block sizes; why modes; the five NIST SP 800-38A modes', secs('FROM BLOCKS TO MESSAGES')],
    ['6–11', 'ECB definition, diagrams, weakness, ASCII, image example', secs('ECB')],
    ['12–18', 'CBC, IV requirements, security, repeated and predictable IV', secs('CBC')],
    ['19–23', 'Full-block CFB, comparison with CBC, IV reuse', secs('CFB')],
    ['24–28', 'Full-block OFB, OFB vs CFB, IV reuse', secs('OFB')],
    ['29–33', 'CTR, counter-block format, counter limit, IV reuse', secs('CTR')],
    ['34', 'Comparison of modes', secs('COMPARISON')],
    ['35–38', 'Partial block problem; which modes are affected', secs('PARTIAL BLOCKS') + ', '
     + str(at('ECB and CBC: three ways to finish'))],
    ['39–44', 'Bit padding, its removal and ECB weakness; PKCS#7 padding and validation',
     f'{at("Bit padding: append 1, then 0s")}–{at("Solution: remove the padding")}'],
    ['45–47', 'Ciphertext stealing for ECB and CBC', secs('CIPHERTEXT STEALING')],
    ['39–47', 'Pros and cons of the three approaches (synthesis of these pages)', secs('FINAL BLOCK')],
    ['48', 'Summary', secs('SYNTHESIS')]], [80, 260, 159])
p('No topic outside the reference has been added. The additions are worked numbers, three exercises and the '
  'appendix tables, all generated and checked by modes_examples.py.', 'small')
h('Worked checkpoints')
PH = [hx(v) for v in X.MESSAGE]
B = X.CBC_CTS; EC = X.ECB_CTS
table(['Checkpoint', 'Verified values (hexadecimal)'], [
    ['Toy cipher link', f'Eₖ(1234) = {hx(X.TOY_CIPHERTEXT)}, as traced in Lecture 02. “NONOGO” = {" ".join(PH)}.'],
    ['ECB', f'{" ".join(hx(v) for v in X.ECB_C)}: C₁ = C₂.'],
    ['CBC', f'XOR inputs {" ".join(hx(r["x"]) for r in X.CBC_ROWS)} give {" ".join(hx(v) for v in X.CBC_C)}. '
            f'Exercise: Dₖ({hx(X.CBC_C[1])}) = {hx(D(X.CBC_C[1]))}; ⊕ {hx(X.CBC_C[0])} = 4E4F.'],
    ['CBC, reused IV', f'“NOGOGO” gives {" ".join(hx(v) for v in X.CBC_REUSE_C)}: the same C₁ = {hx(X.CBC_C[0])}.'],
    ['CBC, predictable IV', f'Test 1 (IV′ = {hx(X.PRED_TESTS[0]["iv"])}), guess GO: chosen {hx(X.PRED_TESTS[0]["chosen"])}, '
     f'input {hx(X.PRED_TESTS[0]["inp"])} → {hx(X.PRED_TESTS[0]["c"])} (no match). Test 2 (IV″ = {hx(X.PRED_TESTS[1]["iv"])}), '
     f'guess NO: chosen {hx(X.PRED_TESTS[1]["chosen"])}, input {hx(X.PRED_TESTS[1]["inp"])} → {hx(X.PRED_TESTS[1]["c"])} (match).'],
    ['CBC, any block', f'Target P₂ with next IV {hx(X.PRED_ANY_IV)}: chosen {hx(X.PRED_ANY_CHOSEN)}, input '
     f'{hx(X.PRED_ANY_INP)} = G ⊕ C₁ → {hx(X.PRED_ANY_C)} = C₂ (match).'],
    ['CFB', f'Eₖ outputs {" ".join(hx(r["o"]) for r in X.CFB_ROWS)}; ciphertext {" ".join(hx(v) for v in X.CFB_C)}. '
            f'Reused IV with “GONOGO”: C₁ ⊕ C₁′ = {hx(X.CFB_C[0] ^ X.CFB_REUSE_C[0])} = P₁ ⊕ P₁′. With “NOGOGO” '
            f'(same first block): C₁ = C₁′, and C₂ ⊕ C₂′ = {hx(X.CFB_C[1] ^ X.CFB_PREFIX_C[1])} = P₂ ⊕ P₂′.'],
    ['OFB', f'O = {" ".join(hx(r["o"]) for r in X.OFB_ROWS)}; ciphertext {" ".join(hx(v) for v in X.OFB_C)}. '
            f'C₁ matches CFB.'],
    ['CTR', f'Counter blocks 7C00 7C01 7C02 → {" ".join(hx(r["o"]) for r in X.CTR_ROWS)}; ciphertext '
            f'{" ".join(hx(v) for v in X.CTR_C)}. Exercise: other ciphertext {" ".join(hx(v) for v in X.CTR_REUSE_C)} '
            f'gives “{X.STREAM_REUSE_TEXT}”.'],
    ['Partial block (CTR)', f'47 ⊕ leading byte of {hx(X.CTR_PARTIAL_O)} = {hx(X.CTR_PARTIAL_C, 2)}.'],
    ['Bit padding with ECB', f'Eₖ(4780) = {hx(X.ECB_PAD_C)}; the 256-entry dictionary maps it back to 47.'],
    ['PKCS#7', f'“MEET AT NOON.” → {X.PKCS_PADDED.hex(" ").upper()}.'],
    ['ECB stealing', f'Eₖ(4E4F) = {hx(EC["e"])}: Head {hx(EC["head"], 2)}, Tail {hx(EC["tail"], 2)}; '
                     f'Eₖ({hx(EC["d"])}) = {hx(EC["c_prev"])}; ciphertext {hx(EC["c_prev"])} {hx(EC["c_last"], 2)}.'],
    ['CBC stealing', f'X = {hx(B["x"])} (B = {hx(B["b"], 2)}, C = {hx(B["c"], 2)}); Y = Eₖ({hx(B["y_in"])}) = '
                     f'{hx(B["y"])}; ciphertext {hx(B["y"])} {hx(B["b"], 2)}. Dₖ(Y) = {hx(D(B["y"]))}.']],
    [120, 379])

# ------------------------------------------------------------------ page 3
page('Notes on accuracy and wording')
p('<b>Full-block CFB and OFB.</b> As in the reference, both modes are taught with whole-block feedback. The '
  'decryption diagrams show that CFB, OFB and CTR use the block cipher’s encryption function in both directions.')
p('<b>“Semantic security”.</b> The reference uses the term on its CBC security page without defining it. The slide '
  'keeps the phrase; explain it informally as “the ciphertext should not reveal relations between plaintexts” and '
  'let the two IV attacks give it meaning.')
p('<b>Predictable IV.</b> The attack requires the chosen-plaintext setting from Lecture 01, recapped on its own '
  'slide: the attacker submits P₁′, the sender encrypts it under K, and the attacker sees the result without learning K. It relies on Eₖ being a permutation (Lecture 02), so equal outputs mean equal '
  'inputs. The worked version uses an IV that the sender increments, one simple way an IV becomes predictable.')
p('<b>IV reuse in CFB, OFB and CTR.</b> The reference states that CFB leaks information about the first plaintext '
  'blocks and that OFB and CTR leak the corresponding portions of all plaintexts. The CFB slide makes “first blocks” '
  'precise: the leak covers any shared start plus the first differing block. The OFB and CTR slides recover whole messages.')
p('<b>Units in the counter limit.</b> 2⁶⁴ blocks × 16 bytes = 2⁶⁸ bytes = 2²⁸ terabytes. The reference’s “256 '
  'million terabytes” counts 2²⁰ as a million and 2⁴⁰ bytes as a terabyte; the slide says so explicitly.')
p('<b>Ciphertext stealing conventions.</b> Both diagrams follow the reference figures. In ECB stealing, Cₙ₋₁ = '
  'Eₖ(Pₙ ∥ Tail) and Cₙ = Head. In CBC stealing, the partial block A is zero-padded, Cₙ₋₁ = Y and Cₙ = B. In both '
  'cases the last two ciphertext blocks appear in swapped order. The toy examples use M = 8 bits.')
p('<b>The toy cipher.</b> Its 16-bit block is a teaching device. It makes repeated blocks frequent and every '
  'lookup printable; it is not a secure cipher. The ASCII and padding examples with 16-byte blocks match the '
  'reference’s AES setting.')
p('<b>The ECB picture.</b> The reference uses two photographs, which are not reproduced. The deck’s padlock is an '
  'original flat-colour drawing, encrypted with the Lecture 03 AES-128 implementation in ECB and CBC. Appendix A4 '
  'records how it is made.')
h('Appendix index')
for t in slides[MAIN_COUNT:]:
    n = index[t['title']]
    desc = {
        'A1': 'The Lecture 02 toy cipher: structure, S-box, round keys and bit permutation.',
        'A2': 'Every Eₖ lookup used on the slides, for checking answers; Dₖ values are the inverse rows.',
        'A3': 'The running example’s three ciphertext blocks in all five modes, on one page.',
        'A4': 'How the ECB and CBC pictures were generated.',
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
        head.append(Paragraph(escape(s['section'].title().replace('Ecb', 'ECB').replace('Cbc', 'CBC')
                                     .replace('Cfb', 'CFB').replace('Ofb', 'OFB').replace('Ctr', 'CTR')),
                              styles['section']))
        previous = s['section']
    tag = '  ·  optional if time is short' if s['title'] in OPTIONAL else ''
    story.append(KeepTogether(head + [Paragraph(f'{n}. {escape(s["title"])} / about {pace(s["minutes"])}{tag}',
                                                styles['notehead']),
                                      Paragraph(escape(s['notes']), styles['note'])]))

# ------------------------------------------------------------------ sources
page('Sources, reading and rebuilding')
h('Scope reference')
p('Wu Hongjun, <i>MH4311 Cryptography, Lecture 7: Block Cipher Modes of Operation</i> (48 pages). The new deck '
  'preserves its order and content. The cover, outline and reading pages are consolidated, and the photographs are '
  'replaced by an original picture. The original PDF is cited but not redistributed.')
h('Reading (as recommended in the reference)')
p('Stinson &amp; Paterson, <i>Cryptography: Theory and Practice</i> (CTP), Section 3.7. Menezes, van Oorschot &amp; '
  'Vanstone, <i>Handbook of Applied Cryptography</i> (HAC), Section 7.2.2. Section numbering varies by edition. '
  'Wikipedia, “Block cipher modes of operation” and “Ciphertext stealing”.')
h('Standards named on the slides')
p('NIST SP 800-38A (2001), <i>Recommendation for Block Cipher Modes of Operation</i>: the five confidentiality modes. '
  'RFC 5652, <i>Cryptographic Message Syntax</i>: the PKCS#7 padding rule. The reference’s CBC ciphertext-stealing '
  'figure credits scythe.jp (memo/crypto-cts). These are bibliographic citations carried over from the reference; '
  'they were not retrieved for this package.')
h('Worked-example provenance')
p('All numerical values are produced by modes_examples.py from the Lecture 02 toy cipher '
  '(lecture02/crypto_examples.py) and checked by its verify() function. The checks include round trips for every '
  'mode, both padding schemes and both stealing variants. The IV 5A3C, nonce 7C and messages are explicit '
  'teaching choices. The ECB pictures use lecture03/aes_trace.py, whose AES-128 implementation is checked against '
  'the FIPS 197 known answers in Lecture 03.')
h('Edit, build and inspect')
p('Requirements: Python 3, ReportLab, pypdf, pdfplumber, Pillow, the DejaVu Sans / Sans Mono fonts, and pdfLaTeX '
  'with amsmath, amssymb, Latin Modern, xcolor and preview. PyMuPDF is not needed. Run '
  '<b>python build_lecture.py</b>, <b>python build_guide.py</b>, <b>python validate.py</b>, then '
  '<b>python package_source.py</b> from lecture04. Edit modes_content.py for slide text and pacing, teaching_notes.py '
  'for these notes, modes_examples.py for numbers, and mode_diagrams.py for figures. Inspect the rendered pages '
  'after edits as well as running the checks.')


def footer(canvas, doc):
    canvas.setFillColor(TEAL); canvas.setFont('Sans', 8)
    canvas.drawString(48, 28, 'LECTURE 04 / INSTRUCTOR GUIDE'); canvas.drawRightString(547, 28, str(doc.page))


class GuideCanvas(Canvas):
    def __init__(self, *args, **kwargs):
        kwargs['initialFontName'] = 'Sans'
        super().__init__(*args, **kwargs)


if __name__ == '__main__':
    doc = SimpleDocTemplate(str(ROOT / 'Lecture04_Instructor_Guide.pdf'), pagesize=(595, 842),
                            leftMargin=42, rightMargin=42, topMargin=43, bottomMargin=47,
                            title='Lecture 04 — Instructor Guide', author='MH6003 Cryptography lecture series')
    doc.build(story, onFirstPage=footer, onLaterPages=footer, canvasmaker=GuideCanvas)
    print('Lecture04_Instructor_Guide.pdf built')
