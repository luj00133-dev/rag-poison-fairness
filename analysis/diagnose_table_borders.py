"""Find why the table borders disappeared, by comparing table styles across three documents.

The border is a property of the table style, and the table style comes from the reference document that
pandoc applies. Three sources are compared:

  * the reference document built for this manuscript, which was created from scratch and may not define
    a table style at all;
  * pandoc's own default reference, which does define one and is where the earlier builds got their
    borders;
  * the built manuscript, which is what the user is looking at.

Comparing them locates the loss rather than guessing at it.
"""
import io
import os
import re
import subprocess
import zipfile

import docx

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
MINE = os.path.join(PAPER, '_ipm_reference.docx')
BUILT = os.path.join(PAPER, 'manuscript_R1R2_v1.docx')
PANDOC_DEFAULT = os.path.join(os.environ['TEMP'], '_pandoc_default_reference.docx')


def table_styles(path, label):
    print('=== %s ===' % label)
    if not os.path.exists(path):
        print('  file absent')
        return
    with zipfile.ZipFile(path) as z:
        try:
            sx = z.read('word/styles.xml').decode('utf-8', 'replace')
        except KeyError:
            print('  no styles.xml')
            return
    ids = re.findall(r'<w:style [^>]*w:type="table"[^>]*w:styleId="([^"]+)"', sx)
    print('  table styles defined: %s' % (ids or 'NONE'))
    for sid in ids:
        m = re.search(r'<w:style [^>]*w:styleId="%s".*?</w:style>' % re.escape(sid), sx, re.S)
        blk = m.group(0) if m else ''
        borders = re.findall(r'<w:(top|left|bottom|right|insideH|insideV)\s+w:val="([^"]+)"'
                             r'(?:\s+w:sz="(\d+)")?', blk)
        print('    %-18s borders: %s' % (sid, borders[:8] or 'none'))
        if '<w:tblBorders' in blk:
            frag = re.search(r'<w:tblBorders>.*?</w:tblBorders>', blk, re.S)
            print('    %-18s tblBorders: %s' % ('', frag.group(0)[:220] if frag else ''))
    print()


def main():
    # produce pandoc's own default reference for comparison
    subprocess.run(['pandoc', '-o', PANDOC_DEFAULT, '--print-default-data-file',
                    'reference.docx'], capture_output=True)
    if not os.path.exists(PANDOC_DEFAULT):
        subprocess.run(['pandoc', '--print-default-data-file', 'reference.docx'],
                       capture_output=True, stdout=open(PANDOC_DEFAULT, 'wb'))

    table_styles(MINE, 'the reference document built for this manuscript')
    table_styles(PANDOC_DEFAULT, "pandoc's own default reference")
    table_styles(BUILT, 'the built manuscript')

    print('=== how the tables in the built file are styled ===')
    d = docx.Document(BUILT)
    from collections import Counter
    styles = Counter(t.style.name if t.style else '(none)' for t in d.tables)
    print('  table styles in use: %s' % dict(styles))
    with zipfile.ZipFile(BUILT) as z:
        xml = z.read('word/document.xml').decode('utf-8', 'replace')
    print('  tables carrying their own tblBorders: %d of %d'
          % (xml.count('<w:tblBorders>'), len(d.tables)))
    print('  tables carrying tblStyle: %d' % xml.count('<w:tblStyle'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
