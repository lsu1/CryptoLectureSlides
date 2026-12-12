"""Slide-content primitives (Lecture 02 schema, plus table options and a mode strip)."""


def slide(title, blocks=None, *, section='', sub='', take='', kind='normal', notes='', minutes=2,
          source='', mode=''):
    return dict(title=title, blocks=blocks or [], section=section, sub=sub, take=take,
                kind=kind, notes=notes, minutes=minutes, source=source, mode=mode)


def P(text, size=18): return ('p', text, size)
def B(text): return ('b', text)
def C(label, text, size=19, marks=()):
    """Code box. marks: (line, start, end, note) spans to outline in coral, with an optional note after them."""
    return ('code', label, text, size, tuple(marks))
def M(tex): return ('math', tex)


def T(headers, rows, widths=None, mono=(), hi=(), emphasis=()):
    """mono: column indices in monospace; hi: (row, col) cells to tint; emphasis: highlighted rows. Row 0 = header."""
    return ('table', headers, rows, widths, tuple(mono), tuple(hi), tuple(emphasis))


def Two(left, right, ratio=.5): return ('two', left, right, ratio)
def D(name, **options): return ('diagram', name, options)
def Space(points): return ('space', points)
def Note(text): return ('note', text)  # small print, 14 pt, muted
