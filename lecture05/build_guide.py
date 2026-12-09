"""Build the Lecture 05 instructor guide from the editable slide records (Lecture 04 format)."""
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from attack_content import MAIN_COUNT, SESSION_PLAN, slides
import attack_examples as X
from attack_examples import h as hx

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
OPTIONAL = ['The same counts at toy size', 'Exercise: count the attack in general', 'Solution: count the attack in general',
            'Exercise: four people', 'Solution: four people']
saved = sum(slides[at(t) - 1]['minutes'] for t in OPTIONAL)
SECTION_NAMES = {'POLLARD’S RHO': 'Pollard’s rho method', 'STATISTICAL ATTACKS · NOT TESTED': 'Statistical attacks* · not tested'}


def section_name(name):
    return SECTION_NAMES.get(name, name.capitalize())


# ------------------------------------------------------------------ page 1
page('Lecture 05 / instructor guide')
p(f'Attacks on block ciphers and the birthday attack • {MAIN_COUNT} main pages, including 2 break pages, plus '
  f'{len(slides) - MAIN_COUNT} optional appendix pages. The session has {teaching} teaching minutes and two '
  f'{breaks[0]["minutes"]}-minute breaks: 3 hours 30 minutes in all. Times below count from the start of the lecture.')
h('Session plan')
table(['Time', 'Slides', 'Focus'],
      [[clock(r['start'], r['minutes']), span(r['slides']), r['label']] for r in SESSION_PLAN], [117, 48, 334])
h('Teaching approach')
p('The lecture combines the two supplied reference decks. Part 1 measures brute force and the meet-in-the-middle '
  'attack with one counting rule: the expected number of wrong keys is the number of wrong keys times the chance '
  'that one passes. Part 2 writes a cipher as equations, solves the reference’s overdetermined system by '
  'linearization, breaks a 3-bit toy cipher the same way over GF(2), counts how the monomials grow with the degree, '
  'and then motivates S-box and diffusion design with the statistical attacks. As in the reference, '
  'the statistical attacks are marked with an asterisk and are not tested. Part 3 derives the birthday bound and '
  'uses it to find collisions, first directly and then with Pollard’s rho method.')
p('Four small examples carry the numbers. The toy cipher T, built from the Lecture 02 S-box, is a stand-in for DES '
  'and Double DES. The reference’s five equations modulo 17 have the single solution (5, 7). The 3-bit cipher '
  'c = S(p ⊕ k) ⊕ k, with a degree-2 S-box, gives nine GF(2) equations from three known pairs; linearized over six '
  'unknowns they give the key 110. The function '
  'g(x) = S(x) ⊕ x is a 4-bit analogue of the reference’s AES-128(a, x) ⊕ x, small enough to trace by hand. Its '
  'collision g(2) = g(7) = F is found twice: by the direct attack, and by the tortoise and the hare.')
h('Pacing')
p(f'The per-slide estimates total about {round(raw[0])}, {round(raw[1])} and {round(raw[2])} minutes for the three '
  f'parts. The notes below are scaled to 60 minutes each. If a part runs long, these slides can be skipped without '
  f'breaking the thread, saving about {round(saved)} minutes in total: '
  + ', '.join(f'{at(t)} <i>{escape(t)}</i>' for t in OPTIONAL) + '.')
table(['Exercise', 'Slides', 'Format', 'Skill checked'], [
    ['How many pairs are enough?', f'{at("Exercise: how many pairs are enough?")}–{at("Solution: how many pairs are enough?")}',
     'Individual · 3 min', 'Apply 2^(k − nt) to DES and the AES variants'],
    ['Count the attack in general', f'{at("Exercise: count the attack in general")}–{at("Solution: count the attack in general")}',
     'Pairs · 4 min', 'Meet-in-the-middle candidate counts for three double ciphers'],
    ['Check the other three equations', f'{at("Exercise: check the other three equations")}–{at("Solution: check the other three equations")}',
     'Individual · 2 min', 'Arithmetic modulo 17; why linearization needs five equations'],
    ['Add 3 + 2 with the equations', f'{at("Exercise: add 3 + 2 with the equations")}–{at("Solution: add 3 + 2 with the equations")}',
     'Individual · 2 min', 'Evaluate GF(2) equations built from XOR and AND'],
    ['Four people', f'{at("Exercise: four people")}–{at("Solution: four people")}', 'Individual · 2 min',
     'The product formula for the birthday problem'],
    ['Attack g directly', f'{at("Exercise: attack g directly")}–{at("Solution: attack g directly")}', 'Pairs · 3 min',
     'The direct birthday attack on a small function'],
    ['Pollard’s rho on g', f'{at("Exercise: Pollard’s rho on g")}–{at("Solution: entry, length and collision")}',
     'Pairs · 5 min', 'The three steps of the tortoise-and-hare algorithm']], [130, 50, 95, 224])

# ------------------------------------------------------------------ page 2
page('Coverage and worked checkpoints')
h('Coverage of the two supplied references')
table(['Reference pages', 'Topic', 'Slides in this deck'], [
    ['L8: 1–4', 'Cover, outline, reading; the four approaches to cryptanalysis', f'1–{at("Recall: what the attacker knows")}; reading in this guide'],
    ['L8: 5–10', 'Brute force on DES and AES-256; one pair versus two', secs('BRUTE FORCE')],
    ['L8: 11–17', 'Meet in the middle on Double DES: tables, sorting, counts, cost', secs('MEET IN THE MIDDLE')],
    ['L8: 18–25', 'Algebraic equations, linearization, GF(2), the adder, defences', secs('ALGEBRAIC ATTACKS')],
    ['L8: 26–38', 'Statistical attacks* (not tested): differential, linear; summary',
     secs('STATISTICAL ATTACKS · NOT TESTED') + f', appendix {at("A3 / Example: a 3-round DES characteristic")}–'
     f'{at("A4 / Example: linear cryptanalysis of DES")}'],
    ['L9: 1–12', 'Cover, outline, reading; the birthday problem and its approximation',
     secs('BIRTHDAY PROBLEM') + f', appendix {at("A5 / How close is the approximation?")}'],
    ['L9: 13–18', 'The birthday attack, its cost, the memory problem', secs('BIRTHDAY ATTACK')],
    ['L9: 19–25', 'The tortoise-and-hare algorithm and Pollard’s rho method', secs('POLLARD’S RHO')],
    ['L9: 26', 'Summary', secs('SUMMARY')]], [80, 270, 149])
p('No topic outside the two references has been added. The additions are worked numbers, the toy cipher T, the '
  '3-bit algebraic example, the monomial count behind the reference’s “high degree, many monomials” defence, the '
  'function g, seven exercises and the appendix pages, all generated and checked by attack_examples.py.', 'small')
h('Worked checkpoints')
cand = ', '.join(f'({hx(a, 1)}, {hx(b, 1)})' for a, b in X.CANDIDATES)
table(['Checkpoint', 'Verified values'], [
    ['Toy brute force', f'T with key {hx(X.SINGLE_KEY, 1)}: {hx(X.P1)} → {hx(X.SINGLE_C)}; only key {hx(X.SINGLE_KEY, 1)} '
     f'passes. Double T (K₁ = {hx(X.K1, 1)}, K₂ = {hx(X.K2, 1)}): {hx(X.P1)} → {hx(X.C1)}, {hx(X.P2)} → {hx(X.C2)}.'],
    ['Pairs needed', ', '.join(f'{n}: {X.pairs_needed(k, b)}' for n, k, b in X.CIPHERS) + ' (smallest t with k − nt < 0).'],
    ['Toy meet in the middle', f'Candidates {cand} from the 16-entry tables; only ({hx(X.K1, 1)}, {hx(X.K2, 1)}) '
     f'survives the second pair. Brute force over all 256 key pairs gives the same lists.'],
    ['Linearization mod 17', f'z = {X.Z}: z₄ = 5 from (9) − (7); z₂ − z₅ ≡ {X.HAND["a"]}, z₂ + 4z₅ ≡ {X.HAND["b"]}, '
     f'5z₅ ≡ 1, z₅ = 7. (x, y) = (5, 7) is the only solution of all five equations.'],
    ['GF(2) adder', '3 + 2: D₂D₁D₀ = 101. All 16 inputs checked.'],
    ['Toy algebraic attack', f'S = {" ".join(format(v, "03b") for v in X.S3)}; key 110; pairs '
     + ', '.join(f'({p_:03b}, {c_:03b})' for p_, c_ in X.ALG_PAIRS) + '. The nine equations have rank 6 and the single '
     'solution k₀ = 0, k₁ = 1, k₂ = 1 with u = 0, v = 0, w = 1. The expanded equations hold for all 64 key–plaintext '
     f'combinations; any two pairs give rank {max(X.TWO_PAIR_RANKS)} at most.'],
    ['Monomial count', 'Sum of C(128, i) for 1 ≤ i ≤ d: ' + ', '.join(f'd = {d}: {n:,}' for d, n in X.DEGREE_ROWS) + '.'],
    ['Toy S-box statistics', f'Δx = {hx(X.TOY_DIFF_IN, 1)} → Δy = {hx(X.TOY_DIFF_OUT, 1)} for 8 of 16 inputs '
     f'(row {X.TOY_DIFF_ROW}). Masks {hx(X.TOY_LIN_A, 1)} → {hx(X.TOY_LIN_B, 1)}: x₃ = y₃ ⊕ y₂ ⊕ y₁ ⊕ y₀ for '
     f'{X.TOY_LIN_COUNT} of 16 inputs, so the complement holds for {16 - X.TOY_LIN_COUNT}.'],
    ['AES S-box', 'Largest difference count 4 of 256 (2⁻⁶); largest linear deviation 16 of 256 from 128 (0.5 ± 2⁻⁴). '
     'Slide example: Δx = 01, Δy = 1F holds for x = 00, 01, BC, BD (S(00) ⊕ S(01) = 63 ⊕ 7C = 1F).'],
    ['One-round linear equation', 'c = S(p ⊕ k⁰) ⊕ k¹ with the toy S-box: k⁰₃ ⊕ k¹₃ ⊕ k¹₂ ⊕ k¹₁ ⊕ k¹₀ ⊕ 1 = '
     'p₃ ⊕ c₃ ⊕ c₂ ⊕ c₁ ⊕ c₀ holds for exactly 14 of 16 plaintexts under each of the 256 keys. The toy approximation '
     'is one of 4 that tie for the largest bias.'],
    ['DES characteristic (A3)', f'(14/64)² = {X.DES_CHAR_PROB:.4f}.'],
    ['Birthday values', ', '.join(f'Q = {q}: {100 * p:.1f}%' for q, p, _ in X.BIRTHDAY_ROWS if q in (10, 20, 23, 30, 50, 57))
     + f'. Four people: p′ = {X.FOUR_PEOPLE:.5f}. 23 people: 253 pairs, 253/365 = 0.693.'],
    ['Square-root rule', f'√(2 ln 2) = {X.HALF_FACTOR:.3f}; 1.18 × √365 = {X.q_for(.5, 365):.1f}.'],
    ['g and the direct attack', f'g = {" ".join(hx(v, 1) for v in X.G)}; evaluating 0, 1, 2, … repeats at the '
     f'{X.DIRECT["evaluations"]}th value: g(2) = g(7) = F.'],
    ['Reference rho example', f'2, 0, 6, 3, 1, 6, …: meet at i = {X.WIKI["meet"]}, a = {X.WIKI["a"]}, '
     f'u = {X.WIKI["u"]}, f(0) = f(1) = 6.'],
    ['Rho on g from x₀ = 1', f'{", ".join(hx(v, 1) for v in X.RHO["xs"])}: meet at i = {X.RHO["meet"]}, '
     f'a = {X.RHO["a"]}, u = {X.RHO["u"]}, g(2) = g(7) = F.']], [120, 379])

# ------------------------------------------------------------------ page 3
page('Notes on accuracy and wording')
p('<b>Expected counts, not probabilities.</b> “About 2⁻⁸ wrong keys pass” is an average, obtained by treating the '
  'output of a wrong key as a uniformly random block. The birthday slides make the same distinction explicitly: '
  '253/365 ≈ 0.693 is the expected number of matching pairs, not the probability of a match.')
p('<b>Pairs needed.</b> The rule t &gt; k/n follows from requiring 2^(k − nt) &lt; 1. When k − nt = 0 the expected '
  'count is just under 1, which still leaves a wrong key mixed in about as often as not; the reference makes the same '
  'point for AES-256 with two pairs.')
p('<b>Meet-in-the-middle cost.</b> The breakdown follows the reference: 2⁵⁶ encryptions, 2⁵⁶ decryptions, about '
  '2 × 56 × 2⁵⁶ simple operations for sorting, and 2⁴⁸ Double DES tests, for about 2⁵⁷ DES operations and 2⁵⁶ '
  'stored entries. The general count 2^(2k − nt), and its application to Double AES-128, is an exercise in the same '
  'rule, not a claim about any deployed cipher.')
p('<b>Linearization.</b> The five equations are the reference’s. They have exactly one solution modulo 17, (5, 7), '
  'which brute force over all 289 pairs confirms. The elimination order on the slide was chosen to keep the '
  'arithmetic short. The matrix-multiplication exponents 2.80 and 2.37 are quoted as in the reference.')
p('<b>The 3-bit algebraic example.</b> The example is new. Its S-box is the 3-bit map yᵢ = xᵢ ⊕ (NOT xᵢ₊₁)·xᵢ₊₂, a '
  'permutation of degree 2, so each output bit has one product term. Adding the key before and after the S-box '
  'stops students from simply inverting S. Two known pairs never suffice (rank at most 5 for every key and pair of '
  'plaintexts), which is why the slides use three and call the nine-equation system overdetermined. The final XOR '
  'with k cancels one key bit in each equation; that is algebra, not a weakness to dwell on. Brute force over 8 keys '
  'is of course faster at this size; the point is the method.')
p('<b>Why the degree matters.</b> The table assumes a dense system: every monomial of degree at most d in 128 key '
  'bits appears, so N = C(128, 1) + … + C(128, d), and the solving time is N^2.37. Real '
  'ciphers do not give dense systems of a fixed degree, and an attack would also need about N independent equations. '
  'Present it as an illustration of the reference’s defence, not as an estimate for AES.')
p('<b>Statistical attacks (not tested).</b> The 3-round DES characteristic is the one in the reference’s figure, '
  'due to Biham and Shamir; its probability (14/64)² is computed on appendix page A3. The two DES examples moved to '
  'the appendix (A3 and A4) to make room for the algebraic example; the main slides still quote their headline '
  'figures. The 2⁴⁷ chosen plaintexts and 2⁴³ '
  'known plaintexts are the reference’s figures. The AES S-box values 2⁻⁶ and 0.5 ± 2⁻⁴ are recomputed from the '
  'Lecture 03 S-box; the slide shows how the 4/256 count is made. The key-recovery steps on the right-pair slide '
  '(guess last-round key bits, undo the round, count) spell out the reference’s one-line statement. The one-round '
  'example of a linear equation is new: it is exact for the toy cipher, while the many-round bias rule (the '
  'piling-up lemma) assumes the S-box approximations are independent, and the 2⁻⁷⁶ AES figure is the resulting '
  'bound, not a measured bias. The bound (2⁻⁶)²⁵ = 2⁻¹⁵⁰ combines the reference’s two facts, and its link to the MixColumns '
  'branch number appears in the notes only. The 1/x² ≈ 2,800 pairs for the 5-round approximation is an '
  'order-of-magnitude illustration of the reference’s 1/x² rule.')
p('<b>Birthday approximation.</b> The exact values match the reference’s table. Appendix '
  f'{at("A5 / How close is the approximation?")} compares them with 1 − e^(−Q(Q − 1)/(2M)). The constant 1.18 is '
  '√(2 ln 2) = 1.177.')
p('<b>Pollard’s rho.</b> A collision appears only if the start x₀ is not already on the cycle (a ≥ 1); the notes say '
  'to choose another start otherwise. The reference states u = O(√M); the slides describe both the tail and the '
  'cycle as O(√M), and say that rho costs more evaluations than the direct attack by a constant factor. Parallel '
  'collision search is named with its citation and not developed.')
p('<b>The toy cipher T.</b> T is new: two rounds of the Lecture 02 S-box with three round keys made from a 4-bit '
  'key. Over every key and plaintext it passes 0.065 wrong keys per known pair (random estimate 0.059), and Double T '
  'passes 0.99 wrong key pairs (0.996). It is a teaching device, not a secure cipher.')
h('Appendix index')
for t in slides[MAIN_COUNT:]:
    n = index[t['title']]
    desc = {
        'A1': 'The definition of the toy cipher T and the Lecture 02 S-box.',
        'A2': 'Every step of the elimination modulo 17, with the consistency check.',
        'A3': 'The 3-round DES characteristic and its probability (14/64)². Use it if students ask how a characteristic works.',
        'A4': 'Matsui’s 5-round linear approximation of DES and the 1/x² data estimate.',
        'A5': 'Exact birthday probabilities next to the exponential approximation, for M = 365.',
        'A6': 'The values of g and both rho sequences, with their entry points, lengths and collisions.',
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
h('Scope references')
p('Wu Hongjun, <i>MH4311 Cryptography, Lecture 8: Attacks on Block Ciphers</i> (38 pages), and <i>Lecture 9: '
  'Birthday Attack</i> (26 pages). The new deck keeps their order and content in one session. The cover, outline '
  'and reading pages are consolidated, and the photographs and figures are replaced by tables and original '
  'diagrams. The original PDFs are cited but not redistributed.')
h('Reading (as recommended in the references)')
p('Stinson &amp; Paterson, <i>Cryptography: Theory and Practice</i> (CTP), Sections 3.3, 3.4 and 4.2.2. Menezes, '
  'van Oorschot &amp; Vanstone, <i>Handbook of Applied Cryptography</i> (HAC), Sections 9.7.1 and 3.2.2. Section '
  'numbering varies by edition. Wikipedia, “Meet-in-the-middle attack”, “Differential cryptanalysis”, “Linear '
  'cryptanalysis”, “Birthday problem” and “Floyd’s cycle-finding algorithm”.')
h('Work cited on the slides')
p('P. C. van Oorschot and M. J. Wiener, “Parallel Collision Search with Cryptanalytic Applications”, <i>Journal of '
  'Cryptology</i> 12(1), 1999, pp. 1–28. E. Biham and A. Shamir (1990) for differential cryptanalysis and M. Matsui '
  '(1993) for linear cryptanalysis, as named in the reference. These are bibliographic citations carried over from '
  'the references; they were not retrieved for this package.')
h('Worked-example provenance')
p('All numerical values are produced by attack_examples.py and checked by its verify() function. It uses the '
  'Lecture 02 toy S-box (lecture02/crypto_examples.py) and the Lecture 03 AES S-box (lecture03/aes_trace.py). The '
  'checks cover T and its inverse, the brute-force and meet-in-the-middle lists, the modular elimination, the adder, '
  'both S-box statistics, the birthday values and both rho traces.')
h('Edit, build and inspect')
p('Requirements: Python 3, ReportLab, pypdf, pdfplumber, Pillow, the DejaVu Sans / Sans Mono fonts, and pdfLaTeX '
  'with amsmath, amssymb, Latin Modern, xcolor and preview. PyMuPDF is not needed. Run '
  '<b>python attack_examples.py</b>, <b>python build_lecture.py</b>, <b>python build_guide.py</b>, '
  '<b>python validate.py</b>, then <b>python package_source.py</b> from lecture05. Edit attack_content.py for slide '
  'text, notes and pacing, attack_examples.py for numbers, and attack_diagrams.py for figures. Inspect the rendered '
  'pages after edits as well as running the checks.')


def footer(canvas, doc):
    canvas.setFillColor(TEAL); canvas.setFont('Sans', 8)
    canvas.drawString(48, 28, 'LECTURE 05 / INSTRUCTOR GUIDE'); canvas.drawRightString(547, 28, str(doc.page))


class GuideCanvas(Canvas):
    def __init__(self, *args, **kwargs):
        kwargs['initialFontName'] = 'Sans'
        super().__init__(*args, **kwargs)


if __name__ == '__main__':
    doc = SimpleDocTemplate(str(ROOT / 'Lecture05_Instructor_Guide.pdf'), pagesize=(595, 842),
                            leftMargin=42, rightMargin=42, topMargin=43, bottomMargin=47,
                            title='Lecture 05 — Instructor Guide', author='MH6003 Cryptography lecture series')
    doc.build(story, onFirstPage=footer, onLaterPages=footer, canvasmaker=GuideCanvas)
    print('Lecture05_Instructor_Guide.pdf built')
