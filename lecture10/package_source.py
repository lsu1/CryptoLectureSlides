"""Package a stand-alone editable copy of this lecture and its build scripts."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

R = Path(__file__).resolve().parent
NAMES = ['README.md', 'requirements.txt', 'deck_schema.py', 'content.py', 'group_signatures.py', 'key_generation.py', 'examples.py', 'session.py', 'teaching.py',
         'diagrams.py', 'build_lecture.py', 'build_guide.py', 'math_typesetting.py', 'validate.py',
         'package_source.py', 'slide_manifest.json', 'worked_examples.json', 'session_plan.json',
         'layout_checks.json', 'validation.json']
for name in NAMES:
    if not (R / name).is_file():
        raise FileNotFoundError(name)
with ZipFile(R / 'Lecture10_Source.zip', 'w', ZIP_DEFLATED) as z:
    for name in NAMES:
        z.write(R / name, name)
print('Packaged', len(NAMES), 'editable source and verification files.')
