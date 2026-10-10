"""Build a pandoc reference document from the IP&M template's stated formatting.

WHAT THE AUDIT FOUND

Measured against the template, the current Word file meets almost none of its formatting requirements:

    Times New Roman throughout      not set   (pandoc's default styles are used)
    10 point body text              not set
    line spacing                    NOT MET
    double spacing                  NOT MET
    right margins justified         NOT MET
    heading tiers                   4 used, template allows 3
    page size and margins           unset

The content is right and the file opens; the presentation is not what the journal asks for. Since the
editor's comment 10 asks specifically for the manuscript to follow the journal's structure and
presentation, this is worth fixing properly.

HOW IT IS FIXED

Pandoc takes a --reference-doc whose styles it applies to the output. So a reference document is built
here with the template's requirements expressed as styles, and pandoc then produces a manuscript already
in that format. That is better than post-processing the output, because the styles remain named and
editable rather than being direct formatting over a pandoc document.

The styles set, following the template:

  Normal            Times New Roman 10 pt, double spaced, justified
  Heading 1 to 3    Times New Roman 10 pt bold, for numbered sections and their subsections
  Title             the title, Times New Roman 10 pt bold, centred
  Caption           Times New Roman 10 pt bold, for figure and table captions
  Body Text         used by pandoc for ordinary paragraphs
  Source Code       monospaced, for the reproduction commands

Page size is left at the template's own geometry rather than guessed, since the template's page setup is
what the journal expects.
"""
import copy
import os

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.shared import Pt

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(P, 'paper', '_ipm_reference.docx')
TEMPLATE = ('C:/Users/Administrator/.dsh/attachments/v1/files/ec/'
            'ec9c289a2643d62f4121327068e486804c857c1bb2fa0cdd9060450c1ff4c23f/'
            '2110071135_ip_m-template-instructions.docx')

BODY_FONT = 'Times New Roman'
BODY_SIZE = Pt(10)


def set_style(doc, name, *, font=BODY_FONT, size=BODY_SIZE, bold=False,
              align=None, spacing=None, space_after=Pt(0), keep_next=False):
    """Configure a paragraph style, creating it if the reference document lacks it.

    The colour is set explicitly to black, and that is not cosmetic. The first version of this function
    set the font, size, alignment and spacing but left the colour alone, so every heading inherited the
    blue that python-docx gives its built-in heading styles: the title rendered as 365F91 and the
    section headings as 4F81BD. The IP&M template is black throughout, and a manuscript whose headings
    are the wrong colour looks like a draft rather than a submission.
    """
    from docx.shared import RGBColor
    try:
        st = doc.styles[name]
    except KeyError:
        from docx.enum.style import WD_STYLE_TYPE
        st = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    st.font.name = font
    st.font.size = size
    st.font.bold = bold
    st.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    rpr = st.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = rpr.makeelement(qn('w:rFonts'), {})
        rpr.append(rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rf.set(qn(a), font)
    # the colour goes into the style XML as well, because the rPr may already carry a colour element
    # inherited from the built-in style that setting font.color would not overwrite
    existing = rpr.find(qn('w:color'))
    if existing is None:
        existing = rpr.makeelement(qn('w:color'), {})
        rpr.append(existing)
    existing.set(qn('w:val'), '000000')
    pf = st.paragraph_format
    if align is not None:
        pf.alignment = align
    if spacing is not None:
        pf.line_spacing = spacing
    if space_after is not None:
        pf.space_after = space_after
    pf.space_before = Pt(0)
    if keep_next:
        pf.keep_with_next = True
    return st


def main():
    doc = docx.Document()

    # page geometry comes from the template rather than being guessed
    try:
        t = docx.Document(TEMPLATE)
        ts = t.sections[0]
        ds = doc.sections[0]
        for attr in ('page_width', 'page_height', 'top_margin', 'bottom_margin',
                     'left_margin', 'right_margin'):
            v = getattr(ts, attr, None)
            if v is not None:
                setattr(ds, attr, v)
        print('page geometry taken from the template')
    except Exception as e:
        print('could not read the template geometry (%s); using defaults' % str(e)[:60])

    just = WD_ALIGN_PARAGRAPH.JUSTIFY
    double = WD_LINE_SPACING.DOUBLE

    set_style(doc, 'Normal', align=just, spacing=double)
    set_style(doc, 'Body Text', align=just, spacing=double)
    set_style(doc, 'First Paragraph', align=just, spacing=double)
    set_style(doc, 'Compact', align=just, spacing=double)
    set_style(doc, 'Title', bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
              spacing=WD_LINE_SPACING.SINGLE, space_after=Pt(6))
    set_style(doc, 'Subtitle', bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
              spacing=WD_LINE_SPACING.SINGLE, space_after=Pt(6))
    for i in (1, 2, 3):
        set_style(doc, 'Heading %d' % i, bold=True,
                  align=WD_ALIGN_PARAGRAPH.LEFT,
                  spacing=WD_LINE_SPACING.SINGLE, space_after=Pt(2), keep_next=True)
    set_style(doc, 'Heading 4', bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
              spacing=WD_LINE_SPACING.SINGLE, space_after=Pt(2), keep_next=True)
    set_style(doc, 'Caption', bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
              spacing=WD_LINE_SPACING.SINGLE, space_after=Pt(6))
    set_style(doc, 'Image Caption', bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
              spacing=WD_LINE_SPACING.SINGLE, space_after=Pt(6))
    set_style(doc, 'Captioned Figure', align=WD_ALIGN_PARAGRAPH.CENTER,
              spacing=WD_LINE_SPACING.SINGLE)
    # code blocks: monospaced, single spaced, so the reproduction commands stay readable
    set_style(doc, 'Source Code', font='Courier New', size=Pt(9),
              align=WD_ALIGN_PARAGRAPH.LEFT, spacing=WD_LINE_SPACING.SINGLE)
    # lists keep the body font
    for nm in ('List Paragraph', 'List Bullet', 'List Number', 'Table Caption',
               'Bibliography', 'Author', 'Date', 'Abstract', 'Block Text'):
        try:
            set_style(doc, nm, align=just, spacing=double)
        except Exception:
            pass

    # an empty body: pandoc only reads the styles
    doc.save(OUT)
    print('wrote %s (%d bytes)' % (OUT, os.path.getsize(OUT)))

    # verify the styles landed
    check = docx.Document(OUT)
    for nm in ('Normal', 'Body Text', 'Heading 1', 'Heading 2', 'Heading 3', 'Caption'):
        try:
            st = check.styles[nm]
            pf = st.paragraph_format
            print('  %-14s font=%-16s size=%-5s bold=%-5s align=%-9s spacing=%s'
                  % (nm, st.font.name, st.font.size.pt if st.font.size else '-',
                     st.font.bold, str(pf.alignment).split()[0] if pf.alignment else '-',
                     pf.line_spacing))
        except KeyError:
            print('  %-14s MISSING' % nm)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
