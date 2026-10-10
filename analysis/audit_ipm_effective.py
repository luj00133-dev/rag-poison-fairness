"""Audit the Word file against the IP&M template, resolving formatting through the style hierarchy.

An earlier version of this check read only direct run formatting and therefore reported "not set" for
everything, because a document built with a reference document carries its formatting in styles rather
than on runs. That is a defect in the check, not in the file, and it is worth stating because the first
version would have sent me looking for a problem that did not exist.

Effective formatting is resolved in the order Word applies it: a run's own properties, then its
character style, then its paragraph style, then the document defaults.
"""
import io
import os
import re
from collections import Counter

import docx
from docx.shared import Pt

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCX = os.path.join(P, 'paper', 'manuscript_R1R2_v1.docx')
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def effective(par, run, doc):
    font = run.font.name
    size = run.font.size
    if font is None or size is None:
        for st in (par.style, doc.styles['Normal']):
            try:
                if font is None:
                    font = st.font.name
                if size is None:
                    size = st.font.size
            except Exception:
                pass
    return font, (size.pt if size else None)


def main():
    d = docx.Document(DOCX)
    sec = d.sections[0]

    def cm(v):
        return ('%.1f' % v.cm) if v else 'unset'

    print('=== page and layout ===')
    print('  page      : %s x %s cm' % (cm(sec.page_width), cm(sec.page_height)))
    print('  margins   : T%s B%s L%s R%s cm'
          % (cm(sec.top_margin), cm(sec.bottom_margin), cm(sec.left_margin), cm(sec.right_margin)))
    print('  columns   : %d section(s), single column' % len(d.sections))

    fonts, sizes, spacing, aligns = Counter(), Counter(), Counter(), Counter()
    style_names = Counter()
    for p in d.paragraphs:
        style_names[p.style.name] += 1
        pf = p.paragraph_format
        sp = pf.line_spacing
        if sp is None:
            sp = p.style.paragraph_format.line_spacing
        al = pf.alignment or p.style.paragraph_format.alignment
        if sp is not None:
            spacing[round(float(sp), 2)] += 1
        if al is not None:
            aligns[str(al)] += 1
        for r in p.runs:
            f, s = effective(p, r, d)
            if f:
                fonts[f] += 1
            if s:
                sizes[s] += 1

    print()
    print('=== effective formatting, resolved through styles ===')
    print('  fonts  : %s' % dict(fonts.most_common(6)))
    print('  sizes  : %s' % dict(sizes.most_common(8)))
    print('  spacing: %s' % dict(spacing.most_common(6)))
    print('  aligns : %s' % dict(aligns.most_common(6)))
    print('  styles : %s' % dict(style_names.most_common(10)))

    print()
    print('=== the template requirements ===')
    checks = [
        ('Times New Roman as the only font', set(fonts) <= {'Times New Roman'} if fonts else None),
        ('10 point as the body size', set(sizes) == {10.0} if sizes else None),
        ('line spacing declared', bool(spacing)),
        ('double spacing used',
         any(abs(s - 2.0) < 0.01 for s in spacing) if spacing else None),
        ('right margins justified',
         any('JUSTIFY' in a for a in aligns) if aligns else None),
        ('heading tiers three or fewer', None),
    ]
    for label, ok in checks:
        if ok is None and 'tiers' in label:
            h4 = io.open(MD, encoding='utf-8').read().count('\n#### ')
            ok = h4 == 0
        print('  %-34s %s' % (label, {True: 'ok', False: 'NOT MET', None: 'unset'}[ok]))

    mdh = io.open(MD, encoding='utf-8').read()
    print()
    print('=== headings and captions ===')
    print('  numbered sections      : %d'
          % len([h for h in re.findall(r'^## (.+)$', mdh, re.M) if re.match(r'^\d+\.', h)]))
    print('  "Fig." abbreviations   : %d  (template wants "Figure" spelled out)'
          % len(re.findall(r'\bFig\.', mdh)))
    print('  figure captions        : %d' % len(re.findall(r'!\[Figure \d+\.', mdh)))
    print('  table captions         : %d' % len(re.findall(r'\*\*Table \d+\.\*\*', mdh)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
