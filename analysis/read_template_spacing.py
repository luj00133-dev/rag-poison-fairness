"""Read the spacing and font values the IP&M template actually sets, so the reference can copy them.

The built manuscript's headings look squeezed, and the cause is a guess of mine rather than a
measurement: when building the reference document I set space_before to zero on every style and single
line spacing on the headings, values I chose rather than values the template specifies. A heading with
no space above it and no space below it sits flush against the paragraph that follows, which reads as
compressed even when the font and size are right.

Rather than guess again, this reads the template's own style definitions for the paragraph properties
that control spacing, and prints them so the reference document can carry the same numbers.
"""
import docx
from docx.shared import Pt

TEMPLATE = ('C:/Users/Administrator/.dsh/attachments/v1/files/ec/'
            'ec9c289a2643d62f4121327068e486804c857c1bb2fa0cdd9060450c1ff4c23f/'
            '2110071135_ip_m-template-instructions.docx')


def fmt(v):
    if v is None:
        return '-'
    try:
        return '%.2f pt' % v.pt
    except Exception:
        return str(v)


def main():
    d = docx.Document(TEMPLATE)

    print('=== the styles the template itself defines ===')
    for s in d.styles:
        if s.type is None or str(s.type).split()[0] != 'PARAGRAPH':
            continue
        pf = s.paragraph_format
        col = s.font.color
        print('%-26s font=%-17s size=%-9s bold=%-6s colour=%-8s'
              % (s.name, s.font.name or '-',
                 ('%.1f' % s.font.size.pt) if s.font.size else '-',
                 s.font.bold,
                 (str(col.rgb) if (col and col.type is not None) else '-')))
        print('%-26s before=%-10s after=%-10s line=%-8s align=%s'
              % ('', fmt(pf.space_before), fmt(pf.space_after),
                 str(pf.line_spacing), str(pf.alignment).split()[0] if pf.alignment else '-'))

    print()
    print('=== the paragraphs of the template, with their real spacing ===')
    for i, p in enumerate(d.paragraphs):
        if not p.text.strip():
            continue
        pf = p.paragraph_format
        print('[%2d] %-24s %-22s before=%-9s after=%-9s line=%-7s align=%s'
              % (i, p.style.name, p.text.strip()[:22],
                 fmt(pf.space_before), fmt(pf.space_after),
                 str(pf.line_spacing),
                 str(pf.alignment).split()[0] if pf.alignment else '-'))

    print()
    print('=== the template\'s Normal style as XML, which is where double spacing lives ===')
    try:
        n = d.styles['Normal']
        print(n.element.xml[:1400])
    except KeyError:
        print('no Normal style')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
