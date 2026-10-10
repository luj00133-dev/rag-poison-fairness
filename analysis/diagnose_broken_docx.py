"""Diagnose the broken Word file: find what a reader sees first, and why the title is not among it.

The user reports that the formatting is wrong and the title is not visible. A reference document can
break a build in ways that leave the file valid as a container, so this reads the document the way Word
would render it: the first paragraphs in order, with the style and effective formatting of each, and
then the page setup, since a title can be present in the text and still be invisible if the page
geometry puts it outside the printable area or if the font colour matches the background.
"""
import io
import os

import docx
from docx.shared import Pt

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCX = os.path.join(P, 'paper', 'manuscript_R1R2_v1.docx')
REF = os.path.join(P, 'paper', '_ipm_reference.docx')


def describe(path, label, limit=24):
    print('=== %s ===' % label)
    d = docx.Document(path)
    print('  paragraphs: %d   tables: %d   images: %d'
          % (len(d.paragraphs), len(d.tables), len(d.inline_shapes)))
    s = d.sections[0]

    def cm(v):
        return ('%.2f' % v.cm) if v else 'UNSET'

    print('  page   : %s x %s cm' % (cm(s.page_width), cm(s.page_height)))
    print('  margins: T%s B%s L%s R%s' % (cm(s.top_margin), cm(s.bottom_margin),
                                          cm(s.left_margin), cm(s.right_margin)))
    print()
    print('  first paragraphs in order:')
    shown = 0
    for p in d.paragraphs:
        t = p.text.strip()
        if not t:
            continue
        shown += 1
        if shown > limit:
            break
        pf = p.paragraph_format
        sizes = {r.font.size.pt for r in p.runs if r.font.size}
        colors = {str(r.font.color.rgb) if (r.font.color and r.font.color.type is not None)
                  else None for r in p.runs}
        print('   [%2d] style=%-18s size=%-12s align=%-8s %s'
              % (shown, p.style.name, sorted(sizes) or '-',
                 str(pf.alignment or p.style.paragraph_format.alignment).split()[0],
                 t[:64]))
        if colors and colors != {None}:
            print('        colours: %s' % colors)
    print()
    return d


def main():
    describe(DOCX, 'the manuscript as built')
    print()
    describe(REF, 'the reference document, whose styles are applied')
    print()
    print('=== is the title present at all? ===')
    d = docx.Document(DOCX)
    for i, p in enumerate(d.paragraphs[:6]):
        print('  [%d] style=%-14s text=%r' % (i, p.style.name, p.text[:70]))
    print()
    print('=== document defaults ===')
    styles = d.styles
    for nm in ('Normal', 'Title', 'Heading 1'):
        try:
            st = styles[nm]
            pf = st.paragraph_format
            col = st.font.color
            print('  %-10s font=%-17s size=%-6s bold=%-5s colour=%s align=%s spacing=%s'
                  % (nm, st.font.name, st.font.size.pt if st.font.size else '-',
                     st.font.bold,
                     (str(col.rgb) if (col and col.type is not None) else None),
                     str(pf.alignment).split()[0] if pf.alignment else '-',
                     pf.line_spacing))
        except KeyError:
            print('  %-10s MISSING from the built file' % nm)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
