"""Build a reproducible source ZIP from the lecture's local Python imports."""
import ast
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from teaching import NUM

ROOT = Path(__file__).resolve().parent
OUT = ROOT / f'Lecture{NUM}_Source.zip'
METADATA = {'README.md', 'requirements.txt', 'slide_manifest.json', 'session_plan.json',
            'worked_examples.json', 'layout_checks.json', 'validation.json'}


def source_files():
    """Follow imports from each entry point. Exclude PDFs and unrelated local files."""
    pending = {'build_lecture', 'build_guide', 'examples', 'validate', 'package_source',
               'content', 'session', 'teaching', 'diagrams', 'deck_schema', 'math_typesetting'}
    pending.update({11: {'foundations'}, 12: {'curves', 'curve_figures'}}[int(NUM)])
    names = set()
    while pending:
        name = pending.pop() + '.py'
        names.add(name)
        tree = ast.parse((ROOT / name).read_text(encoding='utf-8'), filename=name)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                modules = [node.module]
            else:
                continue
            for module in modules:
                local = module + '.py'
                if local not in names and (ROOT / local).is_file():
                    pending.add(module)
    return sorted(names | METADATA)


def main():
    report = json.loads((ROOT / 'validation.json').read_text(encoding='utf-8'))
    if not report or not all(item['ok'] for item in report.values()):
        raise SystemExit('Run validate.py and resolve its findings before packaging.')
    files = {name: (ROOT / name).read_bytes() for name in source_files()}
    with ZipFile(OUT, 'w') as archive:
        for name, data in files.items():
            # Fixed timestamps and permissions keep rebuilds byte-for-byte stable.
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, compress_type=ZIP_DEFLATED)
    with ZipFile(OUT) as archive:
        if archive.namelist() != list(files) or archive.testzip() is not None:
            raise RuntimeError(f'Could not verify {OUT.name}')
    print(f'{OUT.name} contains {len(files)} editable source and verification files.')


if __name__ == '__main__':
    main()
