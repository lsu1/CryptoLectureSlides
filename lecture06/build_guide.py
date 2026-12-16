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
    'note': ParagraphStyle('note', fontName='Sans', fontSize=9.15, leading=12.3, textColor=NAVY, spaceAfter=5.3),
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


def elapsed(minutes):
    hours, rest = divmod(round(minutes), 60)
    return f'{hours}:{rest:02d}'


teaching = sum(r['minutes'] for r in SESSION_PLAN if r['kind'] == 'teaching')
breaks = [r for r in SESSION_PLAN if r['kind'] == 'break']
OPTIONAL = ['Exercise: run the toy hash', 'Solution: run the toy hash',
            'Exercise: follow one lane', 'Solution: follow one lane']
QUIZ = at('Five questions about hash functions')
SECTION_NAMES = {'MERKLE–DAMGÅRD STRUCTURE': 'Merkle–Damgård structure', 'MD5, SHA-1 AND SHA-2': 'MD5, SHA-1 and SHA-2',
                 'SHA-3': 'SHA-3'}


def section_name(name):
    return SECTION_NAMES.get(name, name.capitalize())


# ------------------------------------------------------------------ session plan
page('Lecture 06 / Hash functions')
p(f'<b>Instructor guide</b>   •   {teaching:g} minutes of teaching and a {breaks[0]["minutes"]}-minute break. '
  f'The deck has {MAIN_COUNT} main pages including the break, followed by {len(slides) - MAIN_COUNT} appendix pages.')
h('Session plan')
# Use the per-slide allocations so a change of timing also updates the classroom clock.
agenda = [
    (1, 'Hash properties, padding and two compression functions'),
    (breaks[0]['slides'][0], 'Break'),
    (sections['MD5, SHA-1 AND SHA-2'][0], 'MD4, MD5, the SHA family and SHA-1 expansion'),
    (at('SHA-256 message expansion'), 'SHA-256 message expansion and one step'),
    (sections['SHA-3'][0], 'SHA-3, the sponge, rate and capacity'),
    (at('Domain separation and pad10*1 padding'), 'Domain separation and the padding exercise'),
    (at('The Keccak state: 5 × 5 lanes'), 'The state and the meaning of a permutation'),
    (at('One round: θ, ρ, π, χ, ι'), 'The five Keccak steps and SHA3-256("abc")'),
    (sections['SHA-3'][-1], 'SHA-256 vs SHA3-256, file integrity and applications'),
    (QUIZ, 'Five review questions and discussion'),
]
plan = []
for (first, topic), (after, _) in zip(agenda, agenda[1:] + [(MAIN_COUNT + 1, '')]):
    start = sum(s['minutes'] for s in slides[:first - 1])
    end = sum(s['minutes'] for s in slides[:after - 1])
    plan.append([f'{elapsed(start)}–{elapsed(end)}', span([first, after - 1]), topic])
table(['Elapsed time', 'Slides', 'Teaching focus'], plan, [94, 58, 347])
h('Calculation pauses')
p('Show each worked solution after students have tried the calculation. The times below are included in the plan.')
table(['Exercise', 'Slides', 'Format', 'Skill checked'], [
    ['How long should a digest be?', f'{at("Exercise: how long should a digest be?")}–{at("Solution: how long should a digest be?")}',
     'Individual · 2 min', 'Size a digest for 128 bits of collision security'],
    ['Padding with 512-bit blocks', f'{at("Exercise: padding with 512-bit blocks")}–{at("Solution: padding with 512-bit blocks")}',
     'Pairs · 3 min', 'Merkle–Damgård padding, including the 447/448 boundary'],
    ['Run the toy hash', f'{at("Exercise: run the toy hash")}–{at("Solution: run the toy hash")}',
     'Individual · 2 min', 'One Davies–Meyer chain with the toy S-box'],
    ['How many blocks?', f'{at("Exercise: how many blocks?")}–{at("Solution: how many blocks?")}',
     'Individual · 2 min', 'pad10*1 for SHA3-256'],
    ['Follow one lane', f'{at("Exercise: follow one lane")}–{at("Solution: follow one lane")}',
     'Individual · 1 min', 'Reading the ρ table and applying the π rule']], [130, 50, 95, 224])

h('If discussion runs long')
p('Move the toy hash exercise or the lane exercise to independent study. Keep the distinction between a '
  f'permutation and a hash on slide {at("KECCAK-p is a permutation, not a bit shuffle")} and reserve the last '
  'five minutes for questions. The SHA-1 step '
  'is available in the appendix if a student asks how its registers compare with SHA-256.')

# ------------------------------------------------------------------ teaching sequence
page('Teaching sequence and references')
h('How the examples connect')
p(f'<b>Start with a target.</b> Give the class only {hx(X.PREIMAGE_TARGET, 4)}. Once they have found a preimage, '
  f'reveal that “{X.PREIMAGE_TARGET_MSG}” has that same digest. Ask what has changed about the task. '
  'Then let them choose both messages and compare the number of trials.')
p('<b>Keep the message fixed.</b> Trace the three bytes of “abc” through the padding, SHA-1 and SHA-256 '
  'message schedules and the SHA3-256 sponge. Ask which quantities keep their meaning as the construction changes.')
p('<b>End with a decision.</b> Have students identify who supplied the expected checksum. Once they can '
  'explain why that matters, ask what a shared secret could add. Return to that question in Lecture 07.')
h('Coverage of Wu Hongjun’s MH4311 Lecture 10')
table(['Original pages', 'Topic', 'Lecture 06 slides'], [
    ['1–3', 'Cover, outline and reading', '1–2 and this guide'],
    ['4–5', 'Fixed-length digests and unavoidable collisions', '4–5'],
    ['6–10', 'Preimages, second preimages and collisions', secs('SECURITY PROPERTIES')],
    ['11–17', 'Iteration and Merkle–Damgård padding', secs('MERKLE–DAMGÅRD STRUCTURE')],
    ['18–20', 'Davies–Meyer and Matyas–Meyer–Oseas', secs('COMPRESSION FUNCTIONS')],
    ['21–35', 'MD4, MD5 and the SHA family', secs('MD5, SHA-1 AND SHA-2') + ' and appendix'],
    ['36–56', 'The sponge, padding and the five Keccak steps', secs('SHA-3')],
    ['57–59', 'Signatures, key generation and checksums', secs('APPLICATIONS')],
    ['60', 'Review', str(QUIZ)]], [94, 270, 135])
p('This edition adds a comparison of length extension, a bit-level avalanche example and practical choices '
  'for authentication, password storage and key derivation.', 'small')
h('Optional appendix')
for n, t in enumerate(slides[MAIN_COUNT:], MAIN_COUNT + 1):
    story.append(KeepTogether([Paragraph(f'{n}. {escape(t["title"])}', styles['notehead']),
                               Paragraph(escape(t['notes']), styles['note'])]))

# ------------------------------------------------------------------ worked examples
page('Worked examples')
p('Use these values to check student calculations. The toy hashes use short words so that the class can '
  'trace each operation by hand. They offer no practical security.')
table(['Checkpoint', 'Verified values'], [
    ['Toy preimage', f'h₁₆("{X.PREIMAGE_TARGET_MSG}") = {hx(X.PREIMAGE_TARGET, 4)}. Searching m1, m2, … finds '
                     f'"{X.PREIMAGE_FOUND}" after {X.PREIMAGE_TRIALS:,} trials (2¹⁶ = 65,536 expected).'],
    ['Toy collision', f'h₁₆("{X.COLLISION_A}") = h₁₆("{X.COLLISION_B}") = {hx(X.COLLISION_VALUE, 4)} after '
                      f'{X.COLLISION_EVALS} evaluations (50% point ≈ {round(X.BIRTHDAY_16)}).'],
    ['Padding exercise', 'z = (447 − L) mod 512. Pairs (zeros, blocks) for each length L in bits. '
     + '  ·  '.join(f'{L} → ({z}, {b})' for L, z, _, b in X.PAD_ROWS)],
    ['Toy MD padding', f'{X.ZERO_A} → {X.TOY_PADDED[0]} and {X.ZERO_B} → {X.TOY_PADDED[1]}. '
                       'Each 16-bit block ends with a 4-bit length.'],
    ['"abc" for SHA-256', f'M₀ = {hx(X.ABC_WORDS[0])}, M₁ … M₁₄ = 0, M₁₅ = {hx(X.ABC_WORDS[15])}. '
                          'Append 423 zero bits between the marker and the length.'],
    ['Toy compression', 'For B 3 7, Davies–Meyer gives ' + ' → '.join(f'{v:X}' for v in X.DM_CHAIN)
     + ' and Matyas–Meyer–Oseas gives ' + ' → '.join(f'{v:X}' for v in X.MMO_CHAIN)
     + '. For 2 9, Davies–Meyer gives ' + ' → '.join(f'{v:X}' for v in X.DM_EX_CHAIN) + '.'],
    ['SHA-1 expansion', f'W₁₆ = {hx(X.SHA1_W16)}, W₁₇ = {hx(X.SHA1_W[17])}, W₁₈ = {hx(X.SHA1_W18)}.'],
    ['SHA-256 expansion', f'W₁₆ = {hx(X.SHA256_W[16])}. W₁₇ = σ₁(00000018) = {hx(X.SIGMA1_PARTS[0])} ⊕ '
                          f'{hx(X.SIGMA1_PARTS[1])} ⊕ 0 = {hx(X.SHA256_W17)}.'],
    ['Digests of "abc"', 'Appendix A2 lists the five full hexadecimal digests. Compare the implementation '
     'with the value for the appropriate algorithm and check that the input is exactly three bytes.'],
    ['SHA-3 padding', 'z = (−L − 4) mod 1088. Pairs (zeros, blocks) for each length L in bits. '
     + '  ·  '.join(f'{L:,} → ({z}, {b})' for L, z, b in X.SHA3_ROWS)],
    ['Keccak steps', f'For θ, D[2] = {X.THETA_D2:08b}. For ρ and π, rotate A[3,1] left by {X.RHO[3][1]} bits '
     f'and move it to B[{X.PI_EXERCISE[0]},{X.PI_EXERCISE[1]}]. Under χ, 1 0 1 1 0 becomes 0 0 1 0 0. '
     'For ι, the first constant is 1.'],
    ['Checksums', f'The SHA-256 digests of "{X.CHECK_A}" and "{X.CHECK_B}" differ in {X.CHECK_BITS} of 256 bits.']], [120, 379])

h('Interpreting the numbers')
p('The search counts describe one run beginning with m1, m2 and m3. For an ideal 16-bit hash, the mean '
  'number of trials for a fixed digest is 65,536. The birthday estimate of 302 is the point at which '
  'the chance of a collision reaches about 50%.')
p('For 128 bits of collision security, require n/2 ≥ 128, giving n ≥ 256 for an ideal n-bit hash. '
  'The estimates for 128- and 160-bit digests are ideal benchmarks. Practical collisions for MD5 and SHA-1 '
  'require less work than those estimates predict.')
p('Use the 447/448-bit and 1,084/1,085-bit pairs to check whether students have counted the overhead. '
  'SHA-256 needs one marker bit and a 64-bit length field. SHA3-256 needs its two suffix bits and both '
  'ones in pad10*1, even when no zeros are required.')

# ------------------------------------------------------------------ answer key
page('Closing quiz / answer key')
p(f'Slide {QUIZ} leaves five minutes for discussion. Ask students to justify each answer in one sentence. '
  'Use the follow-up prompts below if the class needs a hint.')
h('1   Why must collisions exist?')
p('There are 2⁵¹² messages of exactly 512 bits and at most 2²⁵⁶ distinct SHA-256 outputs. By the '
  'pigeonhole principle, at least two messages share a digest. Across all possible 256-bit outputs, '
  'the average is 2²⁵⁶ of these messages per output. This count says nothing about how to find a pair.')
p('<b>Follow-up.</b> Could a larger fixed output eliminate all collisions for inputs of arbitrary length?')
h('2   Why does SHA-256 offer about 128 bits of collision security?')
p('With q distinct messages there are q(q − 1)/2 pairs. For an ideal 256-bit hash each pair matches '
  'with probability 2⁻²⁵⁶. The birthday bound gives about a 50% chance of a match at q ≈ 1.18 × 2¹²⁸. '
  'Searching for a preimage of a fixed target takes about 2²⁵⁶ trials on average.')
p('<b>Follow-up.</b> Which search lets you choose both inputs?')
h('3   What goes wrong with zero padding alone?')
p(f'With eight-bit blocks, “{X.ZERO_A}” and “{X.ZERO_B}” both become “{X.ZERO_PADDED[0]}”. '
  'The compression function sees identical blocks. Encoding the message boundary removes this ambiguity. '
  'SHA-256 appends a marker bit, zeros and the original bit length.')
p('<b>Follow-up.</b> What happens when the message fills the last block exactly? In SHA-256 the padding '
  'then occupies a full additional block.')
h('4   How can SHA-3 use an invertible permutation?')
p('The inverse of KECCAK-p needs the full 1,600-bit output state. SHA3-256 discloses just 256 bits, leaving '
  '1,344 bits unspecified. That digest alone cannot serve as input to the inverse. The digest length also '
  'means that many messages must yield the same digest.')
p('<b>Follow-up.</b> Which parts of the final state are hidden? Count the 512 bits of capacity and '
  'the remaining 832 bits of the rate.')
h('5   Does a hash alone authenticate a message?')
p('No. Anyone can compute an unkeyed hash. Someone who can replace the file and the digest can provide a '
  'matching pair. A trusted digest lets the recipient check integrity. A MAC authenticates a message among '
  'holders of a shared secret, and a signature can be verified with a trusted public key.')
p('<b>Bridge to Lecture 07.</b> If two parties already share a secret key, how could they use it to check '
  'whether a message came from a holder of the key?')

# ------------------------------------------------------------------ slide-by-slide
def teaching_notes(first, last, title):
    page(f'{span([first, last])} / {title}')
    previous = slides[first - 1]['section']
    for n, s in enumerate(slides[first - 1:last], first):
        head = []
        if s['section'] == 'BREAK':
            p(f'<b>{n}. {escape(s["title"])}</b>', 'note')
            continue
        if s['section'] != previous:
            head.append(Paragraph(escape(section_name(s['section'])), styles['section']))
            previous = s['section']
        tag = '  ·  optional' if s['title'] in OPTIONAL else ''
        label = f'{n}. {escape(s["title"])} / {pace(s["minutes"])}{tag}'
        story.append(KeepTogether(head + [Paragraph(label, styles['notehead']),
                                          Paragraph(escape(s['notes']), styles['note'])]))


teaching_notes(1, at('Solution: how long should a digest be?'), 'Security properties')
teaching_notes(at('02 / Building a hash function'), breaks[0]['slides'][0], 'Padding and compression')
teaching_notes(at('03 / Hash functions in use'), at('SHA-3 parameters and generic security'), 'From SHA-1 to the sponge')
teaching_notes(at('Domain separation and pad10*1 padding'), at('SHA3-256("abc") from start to finish'), 'Inside SHA-3')
h('Two details students may ask about')
p('For “abc”, Keccak reads each byte from the low bit first. The suffix 01 and the first padding bit give '
  'the byte 06 in hexadecimal. The final 1 gives the byte 80 at the end of the block.')
p('The round constants in ι repeat at zero-based rounds 5 and 22 and at rounds 6 and 20. '
  'Their purpose is to break symmetries.')
teaching_notes(at('SHA-256 and SHA3-256 compared'), QUIZ, 'Applications and review')
h('If the class wants to go further')
p('<b>Would switching to SHA3-256 make an unsigned checksum trustworthy?</b> No. Its sponge avoids '
  'the classical length extension issue, but anyone can still recompute the hash of a different file.')
p('<b>What does the avalanche count prove?</b> The two SHA-256 digests differ at '
  f'{X.CHECK_BITS} of 256 positions ({X.CHECK_BITS / 256:.2%}). About half is the expected proportion over '
  'many such pairs. This observation alone cannot establish collision resistance.')
p('<b>Should we hash a document ourselves before passing it to Ed25519?</b> Standard Ed25519 takes the '
  'message and handles hashing internally. Signing a digest directly changes what is being signed. '
  'Follow the protocol and the signing library’s interface.')
p('<b>Can we run HKDF directly on a password?</b> HKDF assumes a secret with enough entropy. A human '
  'password often falls short. A password hashing function such as Argon2id adds a deliberate memory '
  'and computation cost to each guess.')

# ------------------------------------------------------------------ sources
def source(url, label, details):
    p(f'<link color="#087E83" href="{url}"><b>{escape(label)}</b></link>   {escape(details)}')


page('Reading and rebuilding')
h('Lecture sources')
p('Wu Hongjun, <i>MH4311 Cryptography, Lecture 10, Hash Functions</i> (60 pages). The original lecture '
  'provides the core topics. This edition uses redrawn diagrams and additional examples.')
p('Stinson &amp; Paterson, <i>Cryptography: Theory and Practice</i>, §§4.1–4.3. Menezes, van Oorschot &amp; '
  'Vanstone, <i>Handbook of Applied Cryptography</i>, §§9.1–9.4. Section numbers vary by edition.')
h('Specifications and further reading')
source('https://doi.org/10.6028/NIST.FIPS.180-4', 'NIST FIPS 180-4', 'Secure Hash Standard. See §§5–6 for padding, message schedules and compression.')
source('https://doi.org/10.6028/NIST.FIPS.202', 'NIST FIPS 202', 'SHA-3 Standard. See §§3–6 for the permutation, sponge and fixed-output functions.')
source('https://eprint.iacr.org/2004/199', 'Wang et al. (2004)', 'Collision examples for MD5 and other hash functions.')
source('https://doi.org/10.1007/11535218_2', 'Wang, Yin and Yu (2005)', 'Estimated collision cost for full SHA-1.')
source('https://shattered.io/static/shattered.pdf', 'Stevens et al. (2017)', 'The first collision for full SHA-1.')
source('https://doi.org/10.6028/NIST.FIPS.186-5', 'NIST FIPS 186-5', 'Digital Signature Standard.')
source('https://www.rfc-editor.org/rfc/rfc2104', 'RFC 2104', 'HMAC and the role of the shared key.')
source('https://www.rfc-editor.org/rfc/rfc5869', 'RFC 5869', 'HKDF for extracting and expanding key material.')
source('https://www.rfc-editor.org/rfc/rfc8032', 'RFC 8032', 'EdDSA, including Ed25519 in §5.1.')
source('https://www.rfc-editor.org/rfc/rfc9106', 'RFC 9106', 'Argon2 and guidance on password hashing parameters.')
h('How the examples are checked')
p('The code in <b>hash_examples.py</b> compares its SHA-1, SHA-256 and SHA-3 implementations against '
  'Python’s hashlib. The compression examples use the S-box from <b>lecture02/crypto_examples.py</b>. '
  'The avalanche example compares the two UTF-8 messages exactly as printed, without quotation marks or '
  'trailing newlines.')
h('Edit and rebuild')
p('Edit <b>hash_content.py</b> for slide text, teaching notes and timing. Use <b>hash_diagrams.py</b> '
  'for the vector illustrations and <b>build_guide.py</b> for the instructor materials. See the README '
  'for the Python packages, fonts and LaTeX requirements.')
p('Run these commands from the lecture06 directory, keeping the neighbouring lecture02 directory available.')
for command in ['hash_examples.py', 'build_lecture.py', 'build_guide.py', 'validate.py', 'package_source.py']:
    p(f'<font name="Mono">python {command}</font>', 'small')
p('Inspect the rendered slides and guide after changes, including the placement of equations and diagrams.')


def footer(canvas, doc):
    canvas.setFillColor(TEAL); canvas.setFont('Sans', 8)
    canvas.drawString(48, 28, 'LECTURE 06 / INSTRUCTOR GUIDE'); canvas.drawRightString(547, 28, str(doc.page))


class GuideDocument(SimpleDocTemplate):
    """Bookmark the start of each teaching section so the instructor can jump to it."""
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name == 'title':
            key = f'guide-{self.page}'
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(flowable.getPlainText(), key)


class GuideCanvas(Canvas):
    def __init__(self, *args, **kwargs):
        kwargs['initialFontName'] = 'Sans'
        super().__init__(*args, **kwargs)


if __name__ == '__main__':
    doc = GuideDocument(str(ROOT / 'Lecture06_Instructor_Guide.pdf'), pagesize=(595, 842),
                            leftMargin=42, rightMargin=42, topMargin=43, bottomMargin=47,
                            title='Lecture 06 — Instructor Guide', author='MH6003 Cryptography lecture series')
    doc.build(story, onFirstPage=footer, onLaterPages=footer, canvasmaker=GuideCanvas)
    print('Lecture06_Instructor_Guide.pdf built')
