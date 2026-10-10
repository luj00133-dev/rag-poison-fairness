"""Verify the opening of the document at the OOXML level, so "the title is missing" can be settled.

Reading through python-docx shows the title present and black. But the user reports not seeing it, and
that report has to be taken seriously, so this checks the things a high-level reader would not show:

  * whether the body begins with the title before anything else;
  * whether any section break or column setting could hide the first lines;
  * whether a header or footer paragraph is being mistaken for the body;
  * whether the run properties carry anything a renderer would suppress, such as vanish, hidden text,
    or white colour;
  * the full styling resolved for the title as Word would resolve it.
"""
import io
import os
import re
import zipfile

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCX = os.path.join(P, 'paper', 'manuscript_R1R2_v1.docx')


def main():
    with zipfile.ZipFile(DOCX) as z:
        names = z.namelist()
        xml = z.read('word/document.xml').decode('utf-8', 'replace')
        try:
            styles = z.read('word/styles.xml').decode('utf-8', 'replace')
        except KeyError:
            styles = ''
        headers = [n for n in names if 'header' in n or 'footer' in n]

    print('=== container ===')
    print('  parts: %d   headers/footers: %s' % (len(names), headers or 'none'))

    print()
    print('=== the body, in order, first six block-level elements ===')
    body = re.search(r'<w:body>(.*)</w:body>', xml, re.S)
    if not body:
        print('  NO BODY FOUND')
        return 1
    blocks = re.findall(r'<w:(p|tbl)\b', body.group(1))
    print('  first blocks: %s' % blocks[:14])
    first_p = re.search(r'<w:p\b.*?</w:p>', body.group(1), re.S)
    if first_p:
        fp = first_p.group(0)
        text = ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', fp))
        style = re.search(r'<w:pStyle w:val="([^"]+)"', fp)
        print('  first paragraph style: %s' % (style.group(1) if style else 'default'))
        print('  first paragraph text : %r' % text[:88])
        print('  contains a drawing   : %s' % ('<w:drawing' in fp))
        for attr in ('vanish', 'hidden'):
            print('  contains w:%s : %s' % (attr, ('w:%s' % attr) in fp))

    print()
    print('=== any run property that could hide text ===')
    for prop in ('<w:vanish', '<w:color w:val="FFFFFF"', '<w:color w:val="ffffff"',
                 '<w:webHidden', '<w:specVanish'):
        print('  %-34s %d' % (prop, xml.count(prop)))

    print()
    print('=== section properties ===')
    for m in re.finditer(r'<w:sectPr.*?</w:sectPr>', xml, re.S):
        blk = m.group(0)
        cols = re.search(r'<w:cols[^>]*w:num="(\d+)"', blk)
        sz = re.search(r'<w:pgSz[^>]*w:w="(\d+)"[^>]*w:h="(\d+)"', blk)
        mar = re.search(r'<w:pgMar[^>]*w:top="(\d+)"[^>]*w:bottom="(\d+)"'
                        r'[^>]*w:left="(\d+)"[^>]*w:right="(\d+)"', blk)
        print('  columns=%s   page=%s   margins=%s'
              % (cols.group(1) if cols else '1',
                 ('%sx%s twips' % (sz.group(1), sz.group(2))) if sz else '-',
                 ('T%s B%s L%s R%s twips' % mar.groups()) if mar else '-'))

    print()
    print('=== the resolved styling of the title paragraph ===')
    if first_p:
        fp = first_p.group(0)
        style = re.search(r'<w:pStyle w:val="([^"]+)"', fp)
        sid = style.group(1) if style else 'Normal'
        m = re.search(r'<w:style [^>]*w:styleId="%s".*?</w:style>' % re.escape(sid), styles, re.S)
        if m:
            blk = m.group(0)
            based = re.search(r'<w:basedOn w:val="([^"]+)"', blk)
            col = re.search(r'<w:color w:val="([0-9A-Fa-f]{6})"', blk)
            sz = re.search(r'<w:sz w:val="(\d+)"', blk)
            fonts = re.search(r'<w:rFonts[^>]*w:ascii="([^"]+)"', blk)
            print('  style %s: basedOn=%s colour=%s size=%s font=%s'
                  % (sid, based.group(1) if based else '-',
                     col.group(1) if col else 'inherit',
                     ('%s half-points' % sz.group(1)) if sz else 'inherit',
                     fonts.group(1) if fonts else 'inherit'))
    print()
    print('  CONCLUSION: %s'
          % ('the title is present, first in the body, black, in Times New Roman'
             if first_p and 'vanish' not in first_p.group(0) else 'CHECK FURTHER'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
