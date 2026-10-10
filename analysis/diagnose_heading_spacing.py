"""Diagnose the squeezed headings by reading their effective spacing in the built file.

The user reports the title and headings "squeezed until they cannot be seen". Reading the built file
should show which of four causes it is:

  * space before and after a heading set to zero, so it sits flush against its neighbours;
  * line spacing set to a value that collapses the line box, which happens when a raw number below 1
    is written instead of a multiple;
  * a heading whose paragraph mark inherits double spacing, which doubles a single-line heading into a
    large block of white space around a small line of text;
  * the heading style absent from the document, so Word falls back to a default that does not match.

The template's own values are printed alongside for comparison, since those are what the style should
carry: Normal has 6 pt after and double line spacing, Heading 4 through 8 have 12 pt before and 3 pt
after, and the caption styles are centred.
"""
import io
import os
import re
import zipfile

import docx

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCX = os.path.join(P, 'paper', 'manuscript_R1R2_v1.docx')


def pt(v):
    if v is None:
        return 'inherit'
    try:
        return '%.2f pt' % v.pt
    except Exception:
        return str(v)


def main():
    d = docx.Document(DOCX)

    print('=== effective spacing of every style the document uses ===')
    seen = []
    for p in d.paragraphs:
        if p.style.name not in seen:
            seen.append(p.style.name)
    for name in seen:
        try:
            st = d.styles[name]
        except KeyError:
            print('  %-20s NOT DEFINED' % name)
            continue
        pf = st.paragraph_format
        print('  %-20s before=%-10s after=%-10s line=%-9s align=%-9s bold=%-6s size=%s'
              % (name, pt(pf.space_before), pt(pf.space_after),
                 str(pf.line_spacing), str(pf.alignment).split()[0] if pf.alignment else '-',
                 st.font.bold,
                 ('%.1f pt' % st.font.size.pt) if st.font.size else 'inherit'))

    print()
    print('=== the raw XML spacing for the heading styles ===')
    with zipfile.ZipFile(DOCX) as z:
        sx = z.read('word/styles.xml').decode('utf-8', 'replace')
    for sid in ('Title', 'Heading1', 'Heading2', 'Heading3'):
        m = re.search(r'<w:style [^>]*w:styleId="%s".*?</w:style>' % sid, sx, re.S)
        if not m:
            print('  %-10s NOT PRESENT' % sid)
            continue
        blk = m.group(0)
        sp = re.search(r'<w:spacing([^/>]*)/>', blk)
        ln = re.search(r'<w:spacing[^>]*w:line="(\d+)"[^>]*w:lineRule="([^"]+)"', blk)
        print('  %-10s %s' % (sid, sp.group(1).strip() if sp else 'no w:spacing element'))
        if ln:
            print('  %-10s line=%s twips rule=%s' % ('', ln.group(1), ln.group(2)))

    print()
    print('=== what the template itself specifies, for comparison ===')
    T = ('C:/Users/Administrator/.dsh/attachments/v1/files/ec/'
         'ec9c289a2643d62f4121327068e486804c857c1bb2fa0cdd9060450c1ff4c23f/'
         '2110071135_ip_m-template-instructions.docx')
    t = docx.Document(T)
    for name in ('Normal', 'Heading 4', 'Heading 5', 'Caption', 'Tabletext'):
        try:
            pf = t.styles[name].paragraph_format
            print('  %-12s before=%-9s after=%-9s line=%s'
                  % (name, pt(pf.space_before), pt(pf.space_after), str(pf.line_spacing)))
        except KeyError:
            print('  %-12s not in the template' % name)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
