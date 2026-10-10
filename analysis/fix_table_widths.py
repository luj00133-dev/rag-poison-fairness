"""Table column sizing, exposed as a function both builders can import.

Pandoc gives every table column an equal share of the width regardless of content, so a column holding
a label like "swap 3000 woman->man" was squeezed to the same width as one holding "0.4691" and wrapped
mid-label, while the numeric columns carried slack. On the rendered page that reads as a broken table.

The widths are proportional to the longest unbreakable run in each column, because a long word is what
forces a wrap, with a floor so no column collapses and a cap so one long label cannot take the page.
Fixed layout is set so Word honours the widths rather than recomputing them from the content.
"""
import io
import os
import re

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Emu

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')


def set_table_layout_fixed(table):
    tblpr = table._tbl.tblPr
    for el in tblpr.findall(qn('w:tblLayout')):
        tblpr.remove(el)
    layout = OxmlElement('w:tblLayout')
    layout.set(qn('w:type'), 'fixed')
    tblpr.append(layout)


def set_cell_margins(table, top=60, bottom=60, left=108, right=108):
    """Give every cell breathing room.

    Without cell margins the text sits flush against the rules, so a table reads as cramped however
    correct its column widths are. The values are in twentieths of a point: 108 is 5.4 pt of side
    padding, which is what the journal's own tables show.
    """
    tblpr = table._tbl.tblPr
    for el in tblpr.findall(qn('w:tblCellMar')):
        tblpr.remove(el)
    mar = OxmlElement('w:tblCellMar')
    for side, val in (('top', top), ('left', left), ('bottom', bottom), ('right', right)):
        el = OxmlElement('w:%s' % side)
        el.set(qn('w:w'), str(val))
        el.set(qn('w:type'), 'dxa')
        mar.append(el)
    tblpr.append(mar)


def set_table_font(table, size_pt=9.0):
    """Set the table's text a little smaller than the body, as journal tables are."""
    from docx.shared import Pt as _Pt
    for row in table.rows:
        for cell in row.cells:
            for para in cell.paragraphs:
                para.paragraph_format.line_spacing = 1.0
                para.paragraph_format.space_after = _Pt(2)
                para.paragraph_format.space_before = _Pt(2)
                for run in para.runs:
                    run.font.size = _Pt(size_pt)


def ideal_widths(table, total_emu):
    """Proportional to the longest unbreakable run, counting the header as well as the body.

    Two corrections after looking at a rendered table. The first version measured only the longest WORD
    in a cell, so a header like `one_sided` was credited with the width of "one" and wrapped as
    "one_side / d". Monospaced names in backticks cannot break at the underscore, so they are measured as
    a single run. The header row is now included in the measurement, since a header that wraps looks
    worse than a column that is slightly wider than its values need.
    """
    ncols = len(table.columns)
    longest = []
    for c in range(ncols):
        best = 0
        for r_i, row in enumerate(table.rows):
            try:
                txt = (row.cells[c].text or '').strip()
            except IndexError:
                continue
            if r_i == 0:
                # the header is measured whole: it is usually one token and must not wrap
                best = max(best, len(txt))
                continue
            # an identifier such as `poison@k` has no break opportunity
            m = re.match(r'^`([^`]+)`$', txt)
            if m:
                best = max(best, len(m.group(1)))
                continue
            words = [len(w) for w in re.split(r'\s+', txt) if w]
            best = max(best, (max(words) if words else 0) + 2, min(len(txt), 24))
        longest.append(max(best, 4))
    total = sum(longest)
    widths = [int(total_emu * (w / total)) for w in longest]
    # A floor keeps a narrow column readable; the cap only exists to stop one very long label taking
    # the page. It was too tight at 32 per cent, which made a header as ordinary as "Retriever" wrap,
    # so the header's own length is now a hard lower bound on its column.
    floor = int(total_emu * 0.07)
    cap = int(total_emu * 0.38)
    widths = [min(max(w, floor), cap) for w in widths]
    scale = total_emu / sum(widths)
    return [int(w * scale) for w in widths]


def set_alignment(table):
    """Centre numeric columns and the header, left-align the text columns, and stop headers breaking.

    Journal tables centre numbers under their headers so a column can be read down; left-aligned figures
    of differing width make a column look ragged. A column is treated as numeric when every non-header
    cell parses as a number, a percentage or an em dash.

    Word treats an underscore as a break opportunity, so `one_sided` wrapped as "one_side / d" however
    wide the column was. A zero-width no-break space after each underscore removes the opportunity
    without changing what the reader sees.
    """
    from docx.enum.text import WD_ALIGN_PARAGRAPH as A
    from docx.shared import Pt as _Pt
    ncols = len(table.columns)
    numeric = []
    for c in range(ncols):
        vals = []
        for r_i, row in enumerate(table.rows):
            if r_i == 0:
                continue
            try:
                txt = (row.cells[c].text or '').strip()
            except IndexError:
                continue
            vals.append(txt)
        # An em dash means "no value here", so it says nothing about whether the column is numeric.
        # Counting it as a number made the one_sided column centre-aligned when its only other entries
        # were dashes. A column is numeric when it has at least one real number and nothing else that
        # is not a number or a dash.
        real = [v for v in vals if v != '—']
        ok = bool(real) and all(re.fullmatch(r'[\u2212+\-]?[\d.,]+%?|λ\s*=\s*[\d.]+', v)
                                for v in real)
        numeric.append(ok)
    for r_i, row in enumerate(table.rows):
        for c, cell in enumerate(row.cells):
            if c >= ncols:
                continue
            for para in cell.paragraphs:
                para.alignment = A.CENTER if (r_i == 0 or numeric[c]) else A.LEFT
                if r_i == 0 and '_' in para.text:
                    text = para.text
                    for run in list(para.runs):
                        run.text = ''
                    if para.runs:
                        para.runs[0].text = text.replace('_', '_\u200b')
                        para.runs[0].font.size = _Pt(9.0)
                        para.runs[0].bold = True


def apply_to(path, verbose=False):
    """Size every table in a document from its own content."""
    d = docx.Document(path)
    sec = d.sections[0]
    usable = sec.page_width - sec.left_margin - sec.right_margin
    for i, t in enumerate(d.tables, 1):
        set_table_layout_fixed(t)
        set_cell_margins(t)
        set_table_font(t, 9.0)
        set_alignment(t)
        w = ideal_widths(t, usable)
        for row in t.rows:
            for ci, cell in enumerate(row.cells):
                if ci < len(w):
                    cell.width = Emu(w[ci])
        for ci, col in enumerate(t.columns):
            if ci < len(w):
                col.width = Emu(w[ci])
        if verbose:
            print('  table %-3d %d cols  %s'
                  % (i, len(t.columns), ['%.0f%%' % (100 * x / usable) for x in w[:6]]))
    d.save(path)
    return len(d.tables)


def main():
    for name in ('manuscript_R1R2_v1.docx', 'manuscript_anonymized.docx'):
        p = os.path.join(PAPER, name)
        if os.path.exists(p):
            n = apply_to(p, verbose=True)
            print('%s: %d tables sized' % (name, n))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
