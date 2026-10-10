"""Verify that the tables now render with borders, by checking the style the tables name.

An earlier check reported "tblBorders elements: 0" in document.xml and looked like a failure, but that is
the wrong place to look: when a table names a style, the borders belong to the style and are not
repeated on each table. So the check has to resolve the style the table names and read its borders,
which is what Word does.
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
    named = Counter(t.style.name if t.style else '(none)' for t in d.tables)
    print('=== tables and the style each names ===')
    for k, v in named.most_common():
        print('  %-16s %d' % (k, v))

    with zipfile.ZipFile(BUILT) as z:
        xml = z.read('word/document.xml').decode('utf-8', 'replace')
        sx = z.read('word/styles.xml').decode('utf-8', 'replace')

    ids = sorted({m.group(1) for m in re.finditer(r'<w:tblStyle w:val="([^"]+)"', xml)})
    print()
    print('=== style ids named by the tables: %s ===' % ids)
    for sid in ids:
        m = re.search(r'<w:style [^>]*w:styleId="%s".*?</w:style>' % re.escape(sid), sx, re.S)
        if not m:
            print('  %-12s UNDEFINED -- Word would fall back to no borders' % sid)
            continue
        blk = m.group(0)
        borders = re.search(r'<w:tblBorders>(.*?)</w:tblBorders>', blk, re.S)
        if not borders:
            print('  %-12s defined, NO BORDERS' % sid)
            continue
        edges = re.findall(r'<w:(top|left|bottom|right|insideH|insideV)\s+w:val="([^"]+)"'
                           r'\s+w:sz="(\d+)"\s+w:space="\d+"\s+w:color="([^"]+)"',
                           borders.group(1))
        print('  %-12s defined WITH borders:' % sid)
        for e in edges:
            print('      %-8s val=%-8s sz=%-3s colour=%s' % e)

    print()
    print('=== verdict ===')
    ok = bool(ids) and all(
        '<w:tblBorders>' in (re.search(r'<w:style [^>]*w:styleId="%s".*?</w:style>'
                                       % re.escape(s), sx, re.S).group(0)
                             if re.search(r'<w:style [^>]*w:styleId="%s".*?</w:style>'
                                          % re.escape(s), sx, re.S) else '')
        for s in ids)
    print('  every table names a style that defines borders: %s' % ok)
    print('  tables: %d   images: %d   equations: %d'
          % (len(d.tables), len(d.inline_shapes), xml.count('<m:oMath')))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
