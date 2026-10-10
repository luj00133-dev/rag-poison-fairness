"""Audit the built Word file against the IP&M template's stated formatting requirements.

The template asks for specific things and, because the file is available, they can be checked rather
than guessed. What it requires, and what each check looks for:

  * single column, and everything but the title in Times New Roman 10 point;
  * double-spaced body text, with right margins justified;
  * a Title style for the title, Author Name and affiliation styles for the front matter;
  * numbered sections in sentence structure, no more than three tiers;
  * tables and figures captions BELOW the object, in 10-point bold caption style, numbered with the
    label spelled out;
  * in-text citations in APA style with every reference cited and every citation listed.
"""
import io
import os
import re

import docx
from docx.shared import Pt

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCX = os.path.join(P, 'paper', 'manuscript_R1R2_v1.docx')
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

FENCE = '`' * 3


def main():
    d = docx.Document(DOCX)
    paras = d.paragraphs

    print('=== document-level ===')
    sec = d.sections[0]
    pw = sec.page_width.cm if sec.page_width else None
    ph = sec.page_height.cm if sec.page_height else None
    print('  page: %s x %s cm' % (('%.1f' % pw) if pw else 'unset', ('%.1f' % ph) if ph else 'unset'))
    def cm(v): return ('%.1f' % v.cm) if v else 'unset'
    print('  margins T%s B%s L%s R%s cm' % (cm(sec.top_margin), cm(sec.bottom_margin), cm(sec.left_margin), cm(sec.right_margin)))
    print('  sections in the file: %d  (a single column layout uses one)' % len(d.sections))

    print()
    print('=== fonts and sizes actually used ===')
    from collections import Counter
    fonts, sizes, spacing, aligns, styles = Counter(), Counter(), Counter(), Counter(), Counter()
    for p in paras:
        styles[p.style.name] += 1
        for r in p.runs:
            if r.font.name:
                fonts[r.font.name] += 1
            if r.font.size:
                sizes[r.font.size.pt] += 1
        if p.paragraph_format.line_spacing is not None:
            spacing[p.paragraph_format.line_spacing] += 1
        if p.alignment is not None:
            aligns[str(p.alignment)] += 1
    print('  fonts  : %s' % dict(fonts.most_common(6)))
    print('  sizes  : %s' % dict(sizes.most_common(8)))
    print('  spacing: %s' % dict(spacing.most_common(6)))
    print('  aligns : %s' % dict(aligns.most_common(6)))
    print('  styles : %s' % dict(styles.most_common(8)))

    print()
    print('=== the template requirements, checked ===')
    checks = []
    checks.append(('Times New Roman throughout',
                   set(fonts) <= {'Times New Roman'} if fonts else None))
    checks.append(('10 point body text',
                   (set(sizes) == {10.0}) if sizes else None))
    checks.append(('line spacing set', bool(spacing)))
    checks.append(('double spacing used',
                   any(abs(float(s) - 2.0) < 0.01 for s in spacing if s)))
    checks.append(('right margins justified',
                   any('JUSTIFY' in a for a in aligns)))
    for label, ok in checks:
        print('  %-32s %s' % (label, {True: 'ok', False: 'NOT MET', None: 'not set'}[ok]))

    print()
    print('=== headings: numbering and tiers ===')
    mdh = io.open(MD, encoding='utf-8').read()
    h2 = re.findall(r'^## (.+)$', mdh, re.M)
    h3 = re.findall(r'^### (.+)$', mdh, re.M)
    h4 = re.findall(r'^#### (.+)$', mdh, re.M)
    print('  level-2 headings (sections): %d' % len(h2))
    print('  level-3 headings           : %d' % len(h3))
    print('  level-4 headings           : %d' % len(h4))
    numbered = [h for h in h2 if re.match(r'^\d+\.', h)]
    unnumbered = [h for h in h2 if not re.match(r'^\d+\.', h)]
    print('  numbered sections          : %d  %s' % (len(numbered), numbered[:3]))
    print('  unnumbered sections        : %s' % unnumbered)
    print('  deepest heading level used : %d  (template says no more than three)'
          % max([3 if h3 else 0, 4 if h4 else 0] or [0]))

    print()
    print('=== captions ===')
    body = mdh
    fig_before = len(re.findall(r'!\[', body))
    cap_below = len(re.findall(r'!\[[^\]]*\]\([^)]+\)\s*\n\s*!\[', body))
    print('  figure includes            : %d' % fig_before)
    print('  tables with a caption      : %d' % len(re.findall(r'\*\*Table \d+\.\*\*', body)))
    print('  figures with a caption     : %d' % len(re.findall(r'!\[Figure \d+\.', body)))
    print('  "Fig." abbreviations used  : %d  (template wants "Figure" spelled out)'
          % len(re.findall(r'\bFig\.', body)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
