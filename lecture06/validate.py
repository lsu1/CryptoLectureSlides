"""Check Lecture 06: numbers, glyph coverage, fonts, margins, text size and pacing.

Run after build_lecture.py and build_guide.py. Visual inspection of the rendered pages is still needed.
"""
import html
import json
import re
from pathlib import Path

import pdfplumber
from pypdf import PdfReader
from reportlab.pdfbase.ttfonts import TTFont

import hash_examples
from hash_content import slides, MAIN_COUNT, SESSION_PLAN

ROOT = Path(__file__).resolve().parent
PDF = ROOT / 'Lecture06_Hash_Functions.pdf'
FONTS = {k: TTFont(k, '/usr/share/fonts/truetype/dejavu/' + f) for k, f in
         [('Sans', 'DejaVuSans.ttf'), ('Bold', 'DejaVuSans-Bold.ttf'), ('Mono', 'DejaVuSansMono.ttf')]}
results, failures = {}, []


def check(name, ok, detail=''):
    results[name] = dict(ok=bool(ok), detail=detail)
    if not ok:
        failures.append(f'{name}: {detail}')


# 1. Every worked example recomputes and round-trips.
check('worked examples', hash_examples.verify())


# 2. Every character drawn in monospace exists in DejaVu Sans Mono (Sans text: in DejaVu Sans).
def walk(blocks):
    for b in blocks:
        if b[0] == 'two':
            yield from walk(b[1]); yield from walk(b[2])
        else:
            yield b


missing = set()
face_chars = lambda face, s: {ch for ch in s if ch not in '\n' and ord(ch) not in FONTS[face].face.charToGlyph}
for s in slides:
    for b in walk(s['blocks']):
        if b[0] == 'code':
            missing |= {(s['title'], ch) for ch in face_chars('Mono', b[2].replace('∥', '||'))}
        elif b[0] == 'table':
            for row in b[2]:
                for j, cell in enumerate(row):
                    face = 'Mono' if j in b[4] else 'Sans'
                    missing |= {(s['title'], ch) for ch in face_chars(face, str(cell).replace('∥', '||') if face == 'Mono' else str(cell))}
        elif b[0] in ('p', 'b', 'note'):
            plain = html.unescape(re.sub(r'<[^>]+>', '', b[1]))
            missing |= {(s['title'], ch) for ch in face_chars('Sans', plain)}
    for text in [s['title'], s['take'], s['sub']]:
        missing |= {(s['title'], ch) for ch in face_chars('Bold', text)}
check('glyph coverage', not missing, sorted(missing)[:10])

# 3. Fonts embedded; page count matches the content records.
reader = PdfReader(PDF)
check('page count', len(reader.pages) == len(slides), f'{len(reader.pages)} pages, {len(slides)} records')
unembedded = set()
for page in reader.pages:
    fonts = page.get('/Resources', {}).get('/Font', {})
    for ref in fonts.values():
        f = ref.get_object()
        desc = f.get('/FontDescriptor') or (f.get('/DescendantFonts') and f['/DescendantFonts'][0].get_object().get('/FontDescriptor'))
        if desc is not None:
            desc = desc.get_object()
            if not any(k in desc for k in ('/FontFile', '/FontFile2', '/FontFile3')):
                unembedded.add(str(f.get('/BaseFont')))
check('fonts embedded', not unembedded, sorted(unembedded))

# 4. Text stays inside the margins; body text is at least 12 pt (footers excepted).
outside, small = [], []
with pdfplumber.open(PDF) as pdf:
    for n, page in enumerate(pdf.pages, 1):
        for ch in page.chars:
            if ch['text'].isspace():
                continue
            if not (40 <= ch['x0'] and ch['x1'] <= 920 and 8 <= ch['top'] and ch['bottom'] <= 532):
                outside.append((n, ch['text']))
            if 'DejaVu' not in ch['fontname']:
                continue   # LaTeX maths: legibility is checked by equation scale in build_lecture.py
            if not ch.get('upright', True):
                continue   # the rotated axis label reports a sideways size; it is drawn at 12 pt
            footer = ch['top'] > 505
            label = ch['size'] < 11.5 and ch['fontname'].endswith('Bold')   # section and code labels
            if not footer and not label and ch['size'] < 11.9:
                small.append((n, ch['text'], round(ch['size'], 1)))
check('text inside margins', not outside, outside[:10])
check('minimum body size 12 pt', not small, small[:10])

# 5. Pacing: two teaching blocks of about 60 minutes (within 3 minutes) separated by one 10-minute break.
teach = [r for r in SESSION_PLAN if r['kind'] == 'teaching']
check('session plan', [r['kind'] for r in SESSION_PLAN] == ['teaching', 'break', 'teaching']
      and SESSION_PLAN[1]['minutes'] == 10, SESSION_PLAN)
check('part timings', all(abs(r['raw_minutes'] - 60) <= 3 and r['minutes'] == r['raw_minutes'] for r in teach),
      [r['raw_minutes'] for r in teach])
check('slide timings', all(
    sum(s['minutes'] for s in slides[r['slides'][0] - 1:r['slides'][1]]) == r['minutes']
    for r in SESSION_PLAN) and all(s['minutes'] == 0 for s in slides[MAIN_COUNT:]))
check('closing quiz', slides[MAIN_COUNT - 1]['minutes'] == 5 and len(slides[MAIN_COUNT - 1]['blocks']) == 5)
check('manifest matches source', json.loads((ROOT / 'slide_manifest.json').read_text()) == [
    {k: v for k, v in s.items() if k != 'blocks'} | {'n': n} for n, s in enumerate(slides, 1)])
check('session timings match source', json.loads((ROOT / 'session_plan.json').read_text()) == SESSION_PLAN)
# SHA-256: one slide shows the register diagram with the step equations. SHA-1 (appendix): the teacher
# advances once to show the equations without moving the register diagram.
sha256_step = [s for s in slides if s['title'] == 'One SHA-256 step: register updates']
reveals = [i for i, s in enumerate(slides) if s['title'].endswith('SHA-1 register updates')]
check('register reveals', len(sha256_step) == 1 and
      any(b[:2] == ('diagram', 'registers') for b in sha256_step[0]['blocks']) and
      'T₁ = h' in repr(sha256_step[0]['blocks']) and len(reveals) == 1 and all(
    slides[i]['blocks'][0] == slides[i + 1]['blocks'][0] and
    slides[i]['blocks'][0][:2] == ('diagram', 'registers') for i in reveals))
check('slide references filled', '⟦' not in repr([s['blocks'] for s in slides]))
guide = PdfReader(ROOT / 'Lecture06_Instructor_Guide.pdf')
guide_text = ' '.join(' '.join(page.extract_text().split()) for page in guide.pages)
check('guide includes all slides', all(
    f"{n}. {s['title']}" in guide_text for n, s in enumerate(slides, 1)))
check('guide answer key', 'Closing quiz / answer key' in guide_text)
check('layout issues', not json.loads((ROOT / 'layout_checks.json').read_text())['issues'])

(ROOT / 'validation.json').write_text(json.dumps(results, indent=2, ensure_ascii=False))
print(json.dumps(results, indent=1, ensure_ascii=False))
if failures:
    raise SystemExit('Validation failed:\n' + '\n'.join(failures))
print(f'Validated {len(slides)} pages ({MAIN_COUNT} teaching).')
