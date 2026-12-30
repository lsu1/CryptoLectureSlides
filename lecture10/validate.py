"""Check Lecture 10: numbers, glyph coverage, fonts, margins, text size and pacing.

Run after build_lecture.py. Visual inspection of the rendered pages is still needed.
"""
import html
import json
import re
from pathlib import Path

import pdfplumber
from pypdf import PdfReader
from reportlab.pdfbase.ttfonts import TTFont

import examples
from session import slides, MAIN_COUNT, SESSION_PLAN, MODES, NAME, NUM, QUIZ

ROOT = Path(__file__).resolve().parent
PDF = ROOT / f'Lecture{NUM}_{NAME}.pdf'
FONTS = {k: TTFont(k, '/usr/share/fonts/truetype/dejavu/' + f) for k, f in
         [('Sans', 'DejaVuSans.ttf'), ('Bold', 'DejaVuSans-Bold.ttf'), ('Mono', 'DejaVuSansMono.ttf')]}
results, failures = {}, []


def check(name, ok, detail=''):
    results[name] = dict(ok=bool(ok), detail=detail)
    if not ok:
        failures.append(f'{name}: {detail}')


# 1. Every worked example recomputes and round-trips.
check('worked examples', examples.verify() is not False)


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

# 5. Keep a real three-hour session with two breaks and exclude optional pages.
check('session plan', [r['minutes'] for r in SESSION_PLAN] == [60, 15, 60, 15, 60], SESSION_PLAN)
def duration(row):
    a, b = row['slides']
    return sum(s['minutes'] for s in slides[a-1:b])
check('slide minutes', all(duration(r) == r['minutes'] for r in SESSION_PLAN))
check('topic strip', all(not s['mode'] or s['mode'] in MODES for s in slides))
check('teaching notes', all(s['notes'].strip() for s in slides[:MAIN_COUNT]))
check('quiz', len(QUIZ) == 5 and all(q and a for q, a in QUIZ))
tasks = [(i,s) for i,s in enumerate(slides) if s['title'].startswith('Exercise ')]
check('exercises and solutions', len(tasks)==5 and all(
    s['title'].startswith(f'Exercise {j} /') and slides[i+1]['title'].startswith(f'Solution {j} /')
    and f"{s['minutes']:g} minutes" in s['take']
    for j,(i,s) in enumerate(tasks,1)))
check('arithmetic snapshot', json.loads((ROOT / 'worked_examples.json').read_text()) ==
      json.loads(json.dumps(examples.summary())))
check('layout issues', not json.loads((ROOT / 'layout_checks.json').read_text())['issues'])
check('slide size', all(float(p.mediabox.width)==960 and float(p.mediabox.height)==540 for p in reader.pages))
guide=PdfReader(ROOT / f'Lecture{NUM}_Instructor_Guide.pdf')
check('instructor guide', all(len(p.extract_text().strip()) > 100 for p in guide.pages), len(guide.pages))
from content import slides as authored
check('source timing', all(sum(s['minutes'] for s in phase)==60 for phase in
      [authored[a['slides'][0]-1:a['slides'][1]] for a in SESSION_PLAN if a['kind']=='teaching']))
check('demo transcript', all(phrase in guide.pages[3].extract_text() for phrase in
      ['C93042E88692B404','E5269B30B0746046','Version 2','Reject']))
check('no password', not reader.is_encrypted and not guide.is_encrypted)
(ROOT / 'validation.json').write_text(json.dumps(results, indent=2, ensure_ascii=False))
print(json.dumps(results, indent=1, ensure_ascii=False))
if failures:
    raise SystemExit('Validation failed:\n' + '\n'.join(failures))
print(f'Validated {len(slides)} pages ({MAIN_COUNT} teaching).')
