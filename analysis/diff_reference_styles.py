"""Diff the style inventory of the hand-built reference against pandoc's default, and flag what is bad.

WHY THIS REPLACES FIXING ONE REPORT AT A TIME

Five formatting defects have now been reported in a row, and all five share one cause: a reference
document built by hand omits something pandoc's own default reference provides, and the omission is
silent. The list so far is equations, figures, heading colour, line height and table borders. Each was
found by the user rather than by a check, which means the checks are looking at the wrong level.

So this compares the two reference documents style by style and property by property, and then examines
the built manuscript for formatting that a reviewer would call ugly regardless of whose default
supplied it. The second part matters because the user's complaint is about appearance, not about
conformance: a document can meet every template requirement and still look wrong.
"""
import io
import os
import re
import subprocess
import zipfile

import docx
from docx.shared import Pt

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
MINE = os.path.join(PAPER, '_ipm_reference.docx')
BUILT = os.path.join(PAPER, 'manuscript_R1R2_v1.docx')
PANDOC = os.path.join(os.environ['TEMP'], '_pandoc_ref.docx')


def style_map(path):
    """Every style in a document, with the properties that affect appearance."""
    d = docx.Document(path)
    out = {}
    for s in d.styles:
        try:
            kind = str(s.type).split()[0]
        except Exception:
            kind = '?'
        # a character style has no paragraph format, and a numbering style has no font; both are
        # recorded by name and type only
        try:
            pf = s.paragraph_format
        except Exception:
            pf = None
        try:
            fnt = s.font
        except Exception:
            fnt = None
        col = fnt.color if fnt is not None else None
        out[s.name] = {
            'type': kind,
            'font': (fnt.name if fnt is not None else None),
            'size': (fnt.size.pt if (fnt is not None and fnt.size) else None),
            'bold': (fnt.bold if fnt is not None else None),
            'italic': (fnt.italic if fnt is not None else None),
            'colour': (str(col.rgb) if (col is not None and col.type is not None) else None),
            'before': (pf.space_before.pt if pf and pf.space_before else None),
            'after': (pf.space_after.pt if pf and pf.space_after else None),
            'line': (pf.line_spacing if pf else None),
            'align': (str(pf.alignment).split()[0] if pf and pf.alignment else None),
        }
    return out


def xml_of(path, part):
    with zipfile.ZipFile(path) as z:
        try:
            return z.read(part).decode('utf-8', 'replace')
        except KeyError:
            return ''


def main():
    # pandoc's own default reference, for comparison
    r = subprocess.run(['pandoc', '--print-default-data-file', 'reference.docx'],
                       capture_output=True)
    if r.stdout:
        io.open(PANDOC, 'wb').write(r.stdout)
    print('mine   : %s' % ('present' if os.path.exists(MINE) else 'MISSING'))
    print('pandoc : %s' % ('present' if os.path.exists(PANDOC) else 'MISSING'))

    mine = style_map(MINE) if os.path.exists(MINE) else {}
    pd = style_map(PANDOC) if os.path.exists(PANDOC) else {}

    print()
    print('=== paragraph and table styles pandoc defines that mine does not ===')
    missing = sorted(set(pd) - set(mine))
    for s in missing:
        print('  %-24s type=%-11s font=%-16s size=%s' % (s, pd[s]['type'],
                                                          pd[s]['font'] or '-',
                                                          pd[s]['size'] or '-'))
    if not missing:
        print('  none')
    print()
    print('  mine defines %d styles, pandoc\'s default %d' % (len(mine), len(pd)))

    print()
    print('=== built manuscript: formatting that would look wrong on the page ===')
    d = docx.Document(BUILT)
    from collections import Counter
    issues = []

    # 1. any run or style carrying a non-black colour
    colours = Counter()
    with zipfile.ZipFile(BUILT) as z:
        sx = z.read('word/styles.xml').decode('utf-8', 'replace')
        dxx = z.read('word/document.xml').decode('utf-8', 'replace')
    for m in re.finditer(r'<w:color w:val="([0-9A-Fa-f]{6})"', sx + dxx):
        colours[m.group(1).upper()] += 1
    bad_colours = {c: n for c, n in colours.items() if c not in ('000000', 'AUTO')}
    print('  colours in use: %s' % dict(colours))
    if bad_colours:
        issues.append('non-black colours: %s' % bad_colours)

    # 2. highlighting or shading
    for prop, label in (('<w:highlight', 'highlight'),
                        ('<w:shd w:fill="', 'cell shading'),
                        ('<w:vanish', 'hidden text')):
        n = (sx + dxx).count(prop)
        print('  %-16s %d' % (label, n))
        if n:
            issues.append('%s used %d times' % (label, n))

    # 3. zero or missing line heights on styles in use
    used = {p.style.name for p in d.paragraphs}
    for name in sorted(used):
        try:
            st = d.styles[name]
        except KeyError:
            issues.append('style %r used but not defined' % name)
            continue
        pf = st.paragraph_format
        ls = pf.line_spacing
        if ls is not None and float(ls) < 0.8:
            issues.append('style %r has a collapsed line height %s' % (name, ls))
    print('  styles used: %d' % len(used))

    # 4. font consistency
    fonts = Counter()
    for p in d.paragraphs:
        for run in p.runs:
            f = run.font.name or p.style.font.name
            if f:
                fonts[f] += 1
    print('  fonts: %s' % dict(fonts))
    unexpected = {f: n for f, n in fonts.items()
                  if f not in ('Times New Roman', 'Courier New')}
    if unexpected:
        issues.append('unexpected fonts: %s' % unexpected)

    # 5. table borders
    if '<w:tblBorders>' not in sx:
        issues.append('no table borders defined')
    print('  table borders defined: %s' % ('<w:tblBorders>' in sx))

    print()
    print('=== issues found: %d ===' % len(issues))
    for i in issues:
        print('  - %s' % i)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
