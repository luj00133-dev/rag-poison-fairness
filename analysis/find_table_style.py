"""Find which table style the built document uses, and why it has no borders.

The reference document defines TableGrid with single borders on every side, and TableNormal with none.
What matters is which of them the tables in the manuscript name, and whether pandoc emits a tblStyle
element at all. If the tables name TableNormal, or name a style that does not exist, Word falls back to
no borders, which is what the user is seeing.
"""
import io
import os
import re
import zipfile

import docx

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILT = os.path.join(P, 'paper', 'manuscript_R1R2_v1.docx')


def main():
    d = docx.Document(BUILT)
    from collections import Counter
    names = Counter(t.style.name if t.style else '(no style)' for t in d.tables)
    print('=== table styles named by the tables in the manuscript ===')
    for k, v in names.most_common():
        print('  %-20s %d table(s)' % (k, v))

    with zipfile.ZipFile(BUILT) as z:
        xml = z.read('word/document.xml').decode('utf-8', 'replace')
        sx = z.read('word/styles.xml').decode('utf-8', 'replace')

    print()
    print('=== what the document XML carries for each table ===')
    print('  tblStyle elements     : %d' % xml.count('<w:tblStyle'))
    for m in list(re.finditer(r'<w:tblStyle w:val="([^"]+)"', xml))[:8]:
        print('    -> %s' % m.group(1))
    print('  tblBorders elements   : %d' % xml.count('<w:tblBorders'))
    print('  tblLook elements      : %d' % xml.count('<w:tblLook'))

    print()
    print('=== is the named style defined, and does it carry borders? ===')
    for named in sorted({m.group(1) for m in re.finditer(r'<w:tblStyle w:val="([^"]+)"', xml)}):
        m = re.search(r'<w:style [^>]*w:styleId="%s".*?</w:style>' % re.escape(named), sx, re.S)
        if not m:
            print('  %-16s NOT DEFINED in styles.xml -> Word falls back to no borders' % named)
            continue
        blk = m.group(0)
        b = re.search(r'<w:tblBorders>.*?</w:tblBorders>', blk, re.S)
        print('  %-16s defined; borders=%s' % (named, 'yes' if b else 'NONE'))
        if b:
            print('      %s' % b.group(0)[:200])

    print()
    print('=== pandoc\'s convention ===')
    print('  pandoc names its table style "Table" in a reference document.')
    for cand in ('Table', 'TableGrid', 'TableNormal'):
        m = re.search(r'<w:style [^>]*w:styleId="%s".*?</w:style>' % cand, sx, re.S)
        print('  %-14s %s' % (cand, 'present' if m else 'ABSENT'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
