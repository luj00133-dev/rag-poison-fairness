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


def set_line_height(style, twips):
    """Write an explicit line height in twips, bypassing the line_spacing setter.

    python-docx writes WD_LINE_SPACING.SINGLE as line="0" with lineRule="auto", which collapses the
    line box to zero height. Applied to the heading and title styles that is invisible in the XML as a
    defect and unmistakable on the page: every heading and the title were squeezed until they could not
    be read. The spacing element is therefore written directly, with a positive height.
    """
    ppr = style.element.get_or_add_pPr()
    sp = ppr.find(qn('w:spacing'))
    if sp is None:
        sp = ppr.makeelement(qn('w:spacing'), {})
        ppr.append(sp)
    sp.set(qn('w:line'), str(twips))
    sp.set(qn('w:lineRule'), 'auto')


def set_style(doc, name, *, font=BODY_FONT, size=BODY_SIZE, bold=False, italic=None,
              align=None, spacing=None, space_after=Pt(0), keep_next=False,
              space_before=None, line_twips=None):
    """Configure a paragraph style, creating it if the reference document lacks it.

    The colour is set explicitly to black, and that is not cosmetic. The first version of this function
    set the font, size, alignment and spacing but left the colour alone, so every heading inherited the
    blue that python-docx gives its built-in heading styles: the title rendered as 365F91 and the
    section headings as 4F81BD. The IP&M template is black throughout, and a manuscript whose headings
    are the wrong colour looks like a draft rather than a submission.

    Spacing follows the template's own values rather than my earlier guesses: the headings have space
    above them, the body has space after, and where a line height is set it is written as twips through
    set_line_height rather than through the line_spacing setter.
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
    if italic is not None:
        st.font.italic = italic
    st.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    rpr = st.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = rpr.makeelement(qn('w:rFonts'), {})
        rpr.append(rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rf.set(qn(a), font)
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
    pf.space_before = space_before if space_before is not None else Pt(0)
    if keep_next:
        pf.keep_with_next = True
    if line_twips is not None:
        set_line_height(st, line_twips)
    return st


def clear_bottom_border(style):
    """Remove a bottom border from a style.

    python-docx's built-in Title and Subtitle styles carry one, which rendered as a pair of horizontal
    rules under the title with a gap between them. The IP&M template has no rule there, and drawing one
    twice, once per style, reads as a mistake rather than as a design.
    """
    ppr = style.element.find(qn('w:pPr'))
    if ppr is None:
        return
    for bdr in ppr.findall(qn('w:pBdr')):
        ppr.remove(bdr)


def add_table_style(doc, name='Table'):
    """Define the table style pandoc names, with borders on every side.

    Pandoc points every table at a table style called "Table". A reference document that does not define
    that style therefore produces tables with no borders at all, because Word falls back to the
    borderless default: the built manuscript had fifteen tables, each carrying tblStyle val="Table", and
    zero tblBorders elements anywhere in the document. The table grid disappeared.

    The borders here are single, half a point, black, inside and out, which is the plain grid the
    template's own example table uses.
    """
    from docx.enum.style import WD_STYLE_TYPE
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn as _qn
    try:
        st = doc.styles[name]
    except KeyError:
        st = doc.styles.add_style(name, WD_STYLE_TYPE.TABLE)
    st.font.name = BODY_FONT
    st.font.size = BODY_SIZE
    # remove any inherited borders first, so the ones set below are the only ones
    tblpr = st.element.find(_qn('w:tblPr'))
    if tblpr is None:
        tblpr = OxmlElement('w:tblPr')
        st.element.insert(0, tblpr)
    for old in tblpr.findall(_qn('w:tblBorders')):
        tblpr.remove(old)
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement('w:%s' % edge)
        el.set(_qn('w:val'), 'single')
        el.set(_qn('w:sz'), '4')
        el.set(_qn('w:space'), '0')
        el.set(_qn('w:color'), '000000')
        borders.append(el)
    tblpr.append(borders)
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

    set_style(doc, 'Normal', align=just, spacing=double, space_after=Pt(6))
    set_style(doc, 'Body Text', align=just, spacing=double, space_after=Pt(6))
    set_style(doc, 'First Paragraph', align=just, spacing=double, space_after=Pt(6))
    set_style(doc, 'Compact', align=just, spacing=double)
    # The title is centred at the template's own size for a title, which is 18 point, and the subtitle
    # sits below it in the same style at a smaller size. The first version made both 10 point like the
    # body, which left the paper's title with no visual prominence at all on the opening page.
    #
    # Python-docx's built-in Title and Subtitle styles each carry a bottom border, which rendered as two
    # horizontal rules under the title block with a gap between them. Both are removed, since the IP&M
    # template has no rule there and one rule drawn twice looks like a mistake.
    set_style(doc, 'Title', bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=Pt(18),
              space_before=Pt(0), space_after=Pt(4), line_twips=260)
    clear_bottom_border(doc.styles['Title'])
    set_style(doc, 'Subtitle', bold=False, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER,
              size=Pt(12), space_after=Pt(12), line_twips=260)
    clear_bottom_border(doc.styles['Subtitle'])
    # Headings take the template's own values: 12 pt before and 3 pt after, with a real single line
    # height. The earlier version set a line height of zero, which collapsed every heading and the
    # title until they could not be read.
    for i in (1, 2, 3, 4):
        set_style(doc, 'Heading %d' % i, bold=True,
                  align=WD_ALIGN_PARAGRAPH.LEFT,
                  space_before=Pt(12), space_after=Pt(3), keep_next=True,
                  line_twips=240)
    set_style(doc, 'Caption', bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
              space_before=Pt(3), space_after=Pt(6), line_twips=240)
    set_style(doc, 'Image Caption', bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
              space_before=Pt(3), space_after=Pt(6), line_twips=240)
    set_style(doc, 'Captioned Figure', align=WD_ALIGN_PARAGRAPH.CENTER,
              space_before=Pt(6), space_after=Pt(0), line_twips=240)
    # code blocks: monospaced and single spaced, with a real line height
    set_style(doc, 'Source Code', font='Courier New', size=Pt(9),
              align=WD_ALIGN_PARAGRAPH.LEFT, line_twips=220)
    # lists keep the body font and a real line height
    for nm in ('List Paragraph', 'List Bullet', 'List Number', 'Table Caption',
               'Bibliography', 'Author', 'Date', 'Abstract', 'Block Text'):
        try:
            set_style(doc, nm, align=just, spacing=double, line_twips=480)
        except Exception:
            pass

    # pandoc names every table "Table", so that style must exist or the borders vanish
    add_table_style(doc, 'Table')
    add_table_style(doc, 'Table Grid')

    # an empty body: pandoc only reads the styles
    doc.save(OUT)
    print('wrote %s (%d bytes)' % (OUT, os.path.getsize(OUT)))

    # confirm the table style carries borders, since its absence is invisible in the built file
    with __import__('zipfile').ZipFile(OUT) as z:
        sx = z.read('word/styles.xml').decode('utf-8', 'replace')
    m = __import__('re').search(r'<w:style [^>]*w:styleId="Table".*?</w:style>', sx, __import__('re').S)
    has = '<w:tblBorders>' in (m.group(0) if m else '')
    print('  Table style defined with borders: %s' % has)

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
