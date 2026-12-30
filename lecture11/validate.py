"""Verify the built lecture and guide. Inspect the rendered pages after validation."""
import json
import re
from pathlib import Path

import pdfplumber
from pypdf import PdfReader
from reportlab.pdfbase.ttfonts import TTFont

import examples
import teaching
from session import MAIN_COUNT, MODES, NAME, NUM, QUIZ, SESSION_PLAN, slides

ROOT = Path(__file__).resolve().parent
DECK = ROOT / f'Lecture{NUM}_{NAME}.pdf'
GUIDE = ROOT / f'Lecture{NUM}_Instructor_Guide.pdf'
FONT_DIR = Path('/usr/share/fonts/truetype/dejavu')
results, failures = {}, []


def check(name, ok, detail=''):
    results[name] = dict(ok=bool(ok), detail=detail)
    if not ok:
        failures.append(f'{name}: {detail}')


def compact(text):
    """Ignore line breaks and PDF word spacing, preserving case and numbers."""
    return ''.join(text.split())


def load(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))


def font_files(page):
    """ReportLab registers some unused fonts. Verify the faces actually printed."""
    embedded = set()
    for ref in page['/Resources']['/Font'].values():
        font = ref.get_object()
        descendants = font.get('/DescendantFonts') or [font]
        for item in descendants:
            descriptor = item.get_object().get('/FontDescriptor')
            if descriptor and any(k in descriptor.get_object()
                                  for k in ('/FontFile', '/FontFile2', '/FontFile3')):
                embedded.add(str(font['/BaseFont']).lstrip('/'))
    return embedded


def inspect(path, is_deck):
    label = 'slides' if is_deck else 'guide'
    reader = PdfReader(path)
    check(f'{label} opens without a password', not reader.is_encrypted)
    size = (960, 540) if is_deck else (595, 842)
    check(f'{label} page dimensions', all((float(p.mediabox.width), float(p.mediabox.height)) == size
                                         for p in reader.pages), size)
    check(f'{label} PDF title', reader.metadata.title.startswith(f'Lecture {NUM} '), reader.metadata.title)
    outside, small, missing, unembedded = [], [], set(), set()
    texts, glyphs = [], {}
    with pdfplumber.open(path) as pdf:
        for n, page in enumerate(pdf.pages, 1):
            embedded = font_files(reader.pages[n-1])
            # Use drawing order so columns and the equation layer do not interleave.
            texts.append(compact(''.join(ch['text'] for ch in page.chars)))
            for ch in page.chars:
                text, name = ch['text'], ch['fontname']
                if text.isspace():
                    continue
                if name not in embedded:
                    unembedded.add((n, name))
                face = name.split('+')[-1]
                if any(bad in text for bad in ('\x00', '\ufffd', '(cid:')):
                    missing.add((n, face, repr(text)))
                if face.startswith('DejaVu'):
                    if face not in glyphs:
                        glyphs[face] = TTFont(face, str(FONT_DIR / f'{face}.ttf')).face.charToGlyph
                    if any(not glyphs[face].get(ord(c)) for c in text):
                        missing.add((n, face, text))
                if not (40 <= ch['x0'] <= ch['x1'] <= size[0]-40 and
                        8 <= ch['top'] <= ch['bottom'] <= size[1]-8):
                    outside.append((n, text, round(ch['x0'], 1), round(ch['top'], 1)))
                if is_deck and face.startswith('DejaVu') and ch.get('upright', True):
                    # The renderer uses 8 pt source footers and 10 pt section/code tags.
                    fs = ch['size']
                    tag = face.endswith('Bold') and abs(fs-10) < .01
                    if ch['top'] < 505 and not tag and fs < 11.49:
                        small.append((n, text, round(fs, 1)))
            page.close()
    check(f'{label} fonts embedded', not unembedded, sorted(unembedded)[:10])
    check(f'{label} glyph coverage', not missing, sorted(missing)[:10])
    check(f'{label} text inside margins', not outside, outside[:10])
    if is_deck:
        check('body and diagram labels at least 11.5 pt', not small, small[:10])
    else:
        check('guide has no blank or nearly blank pages', all(len(t) >= 80 for t in texts), len(texts))
        links = set()
        for page in reader.pages:
            for annotation in page.get('/Annots', []):
                action = annotation.get_object().get('/A')
                if action:
                    links.add(action.get_object().get('/URI'))
        absent = sorted(url for _, url in teaching.REFERENCES if url not in links)
        check('guide reference links', bool(teaching.REFERENCES) and not absent, absent)
    return texts


def check_schedule():
    expected = [('teaching', '18:30', '19:30', 60), ('break', '19:30', '19:45', 15),
                ('teaching', '19:45', '20:45', 60), ('break', '20:45', '21:00', 15),
                ('teaching', '21:00', '22:00', 60)]
    actual = [(r['kind'], r['start'], r['end'], r['minutes']) for r in SESSION_PLAN]
    check('session plan', actual == expected, SESSION_PLAN)
    covered, bad = [], []
    for row in SESSION_PLAN:
        a, b = row['slides']
        covered.extend(range(a, b+1))
        group = slides[a-1:b]
        if (sum(s['minutes'] for s in group) != row['minutes']
                or any(s['minutes'] <= 0 or (s['kind'] == 'break') != (row['kind'] == 'break')
                       for s in group) or (row['kind'] == 'break' and a != b)):
            bad.append(row['slides'])
    check('slide minutes', covered == list(range(1, MAIN_COUNT+1)) and not bad, bad)
    check('optional pages outside class time',
          all(s['minutes'] == 0 and s['section'] == 'APPENDIX' for s in slides[MAIN_COUNT:]))
    # The review and application case form part of the final teaching block.
    final = slides[SESSION_PLAN[-1]['slides'][0]-1:MAIN_COUNT]
    section, target = {11: ('POST-QUANTUM TRANSITION', 30),
                       12: ('POST-QUANTUM CRYPTOGRAPHY', 60)}[int(NUM)]
    start = next((i for i, s in enumerate(final) if s['section'] == section), len(final))
    pq_minutes = sum(s['minutes'] for s in final[start:])
    check('post-quantum teaching including review', pq_minutes == target and final[-1]['section'] == 'REVIEW',
          {'minutes': pq_minutes, 'expected': target})
    check('topic strip', all(not s['mode'] or s['mode'] in MODES for s in slides))
    check('teaching notes', all(s['notes'].strip() for s in slides[:MAIN_COUNT]))


def check_content(deck, guide_pages):
    guide = ''.join(guide_pages)
    check('page count', len(deck) == len(slides), {'slides': len(deck), 'guide': len(guide_pages)})
    mismatches = []
    for n, (s, page) in enumerate(zip(slides, deck), 1):
        expected = [f'{n:02d} / {len(slides):02d}', s['source']]
        expected.extend(teaching.COVER if s['kind'] == 'cover' else [s['title'], s['section']])
        if any(compact(t) not in page for t in expected):
            mismatches.append(n)
    check('slide titles, sources and page numbers', not mismatches, mismatches)
    # Source citations and legitimate references to earlier lectures are retained.
    stale = ['DIGITAL SIGNATURES AND KEY GENERATION', 'C93042E88692B404', 'E5269B30B0746046',
             'Digital signatures and cryptographic key generation',
             'both signatures on the first version', 'Lecture 10 / Instructor guide']
    combined = ''.join(deck) + guide
    found = [phrase for phrase in stale if compact(phrase).lower() in combined.lower()]
    check('no residual template text', not found, found)
    tasks = [i for i,s in enumerate(slides) if s['title'].startswith('Exercise ')]
    answers = [i for i,s in enumerate(slides) if s['title'].startswith('Solution ')]
    check('exercise and solution pairs',
          len(tasks) in (5, 6) and len(tasks) == len(teaching.CHECKS) == len(teaching.DIFFICULTY)
          and answers == [i+1 for i in tasks] and all(
              slides[i]['title'].startswith(f'Exercise {j} /')
              and slides[i+1]['title'].startswith(f'Solution {j} /')
              and re.search(rf"\b{slides[i]['minutes']:g} minutes?\b", slides[i]['take'])
              for j, i in enumerate(tasks, 1)), [i+1 for i in tasks])
    check('five closing questions and answers', len(QUIZ) == 5 and all(
        q.strip() and a.strip() and compact(q) in deck[MAIN_COUNT-1]
        and compact(q) in guide and compact(a) in guide for q, a in QUIZ))
    missing_notes = [i for i,s in enumerate(slides, 1) if compact(s['notes']) not in guide]
    check('guide includes slide notes', not missing_notes, missing_notes)
    check('guide includes exercise answers', all(compact(a) in guide for _, a in teaching.CHECKS))
    demo = compact(examples.demonstration())
    check('guide matches live demonstration', bool(demo) and demo in guide and 'examples.py--demo' in guide)
    check('guide includes source attribution', bool(teaching.REFERENCE) and compact(teaching.REFERENCE) in guide)


def main():
    check('worked examples', examples.verify() is not False)
    check_schedule()
    manifest = [{k: v for k,v in s.items() if k != 'blocks'} | {'n': i} for i,s in enumerate(slides, 1)]
    for name, expected in [('session_plan', SESSION_PLAN), ('slide_manifest', manifest),
                           ('worked_examples', examples.summary())]:
        check(f'{name} snapshot', load(name + '.json') == json.loads(json.dumps(expected)))
    layout = load('layout_checks.json')
    check('layout checks', bool(layout['blocks']) and not layout['issues'], layout['issues'])
    check_content(inspect(DECK, True), inspect(GUIDE, False))
    report = json.dumps(results, ensure_ascii=False, indent=2)
    (ROOT / 'validation.json').write_text(report + '\n', encoding='utf-8')
    if failures:
        raise SystemExit('Validation failed:\n' + '\n'.join(failures))
    print(f'Lecture {NUM} passed {len(results)} checks. {MAIN_COUNT} main slides, '
          f'{len(slides)-MAIN_COUNT} optional pages.')


if __name__ == '__main__':
    main()
