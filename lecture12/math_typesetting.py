"""Typeset equations with LaTeX once; each equation becomes one tight PDF page.

Lecture 02 cropped equations with PyMuPDF. This version needs only pdfLaTeX's
preview package and pypdf: the tight page is merged into the slide as vector
content, with the same colour, size and Latin Modern fonts as Lecture 02.
"""
from pathlib import Path
import subprocess
import tempfile

from pypdf import PdfReader


def compile_equations(expressions):
    expressions = list(dict.fromkeys(expressions))
    cache = tempfile.TemporaryDirectory(prefix='mh6003-math-')
    root = Path(cache.name)
    pre = r'''\pdfinfoomitdate=1
\pdftrailerid{}
\documentclass{article}
\usepackage{amsmath,amssymb,lmodern,xcolor}
\usepackage[active,tightpage]{preview}
\setlength\PreviewBorder{2pt}
\pagestyle{empty}
\begin{document}
\color[HTML]{183342}\fontsize{22}{28}\selectfont
'''
    body = '\n'.join('\\begin{preview}\\hbox{\\(\\displaystyle ' + e + '\\)}\\end{preview}' for e in expressions)
    (root / 'equations.tex').write_text(pre + body + '\n\\end{document}\n')
    r = subprocess.run(['pdflatex', '-no-shell-escape', '-interaction=nonstopmode', '-halt-on-error',
                        'equations.tex'], cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode:
        raise RuntimeError('LaTeX failed:\n' + r.stdout[-5000:])
    reader = PdfReader(root / 'equations.pdf')
    assert len(reader.pages) == len(expressions), (len(reader.pages), len(expressions))
    assets = {}
    for i, expr in enumerate(expressions):
        box = reader.pages[i].mediabox
        assets[expr] = (i, float(box.left), float(box.bottom), float(box.width), float(box.height))
    return cache, reader, assets
