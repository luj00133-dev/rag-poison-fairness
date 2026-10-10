"""Check whether the title is invisible rather than absent: colour, size, and styles.xml.

A paragraph can be present in the document and still not visible: its font colour can match the page,
its size can be tiny, or its style can be missing from styles.xml so that Word falls back to something
unexpected. This checks all three, for the title and for the headings.
"""
import io
import os
import re
import zipfile

import docx

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCX = os.path.join(P, 'paper', 'manuscript_R1R2_v1.docx')


def main():
    d = docx.Document(DOCX)
    s = d.sections[0]

    def cm(v):
        return ('%.2f' % v.cm) if v else 'UNSET'

    print('=== page geometry ===')
    print('  page    : %s x %s cm' % (cm(s.page_width), cm(s.page_height)))
    print('  margins : T%s B%s L%s R%s' % (cm(s.top_margin), cm(s.bottom_margin),
                                           cm(s.left_margin), cm(s.right_margin)))
    print()

    print('=== the first three paragraphs in detail ===')
    for i, p in enumerate(d.paragraphs[:3]):
        print('  [%d] style=%r  text=%r' % (i, p.style.name, p.text[:60]))
        print('      paragraph colour: %s' % (
            str(p.style.font.color.rgb) if (p.style.font.color
                                            and p.style.font.color.type is not None) else None))
        for j, r in enumerate(p.runs[:4]):
            col = r.font.color
            print('      run %d: size=%s bold=%s colour=%s text=%r'
                  % (j, r.font.size.pt if r.font.size else 'inherit',
                     r.font.bold,
                     (str(col.rgb) if (col and col.type is not None) else 'inherit'),
                     r.text[:44]))
        print()

    print('=== styles.xml: what Word will actually apply ===')
    with zipfile.ZipFile(DOCX) as z:
        sx = z.read('word/styles.xml').decode('utf-8', 'replace')
    for nm in ('Title', 'Heading1', 'Heading2', 'Heading3', 'Normal', 'BodyText'):
        m = re.search(r'<w:style [^>]*w:styleId="%s".*?</w:style>' % nm, sx, re.S)
        if not m:
            print('  %-10s NOT DEFINED in styles.xml' % nm)
            continue
        blk = m.group(0)
        col = re.search(r'<w:color w:val="([0-9A-Fa-f]{6})"', blk)
        sz = re.search(r'<w:sz w:val="(\d+)"', blk)
        fonts = re.search(r'<w:rFonts[^>]*w:ascii="([^"]+)"', blk)
        print('  %-10s colour=%s size=%s font=%s'
              % (nm, col.group(1) if col else '-',
                 ('%s half-points' % sz.group(1)) if sz else '-',
                 fonts.group(1) if fonts else '-'))
    print()
    print('=== document defaults (docDefaults) ===')
    m = re.search(r'<w:docDefaults>.*?</w:docDefaults>', sx, re.S)
    if m:
        col = re.search(r'<w:color w:val="([0-9A-Fa-f]{6})"', m.group(0))
        sz = re.search(r'<w:sz w:val="(\d+)"', m.group(0))
        print('  default colour=%s  default size=%s'
              % (col.group(1) if col else '-', sz.group(1) if sz else '-'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
