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
    ncols = len(table.columns)
    longest = []
    for c in range(ncols):
        best = 0
        for row in table.rows:
            try:
                txt = row.cells[c].text or ''
            except IndexError:
                txt = ''
            words = [len(w) for w in re.split(r'\s+', txt.strip()) if w]
            best = max(best, max(words) if words else 0, min(len(txt), 28))
        longest.append(max(best, 4))
    total = sum(longest)
    widths = [int(total_emu * (w / total)) for w in longest]
    floor = int(total_emu * 0.08)
    cap = int(total_emu * 0.34)
    widths = [min(max(w, floor), cap) for w in widths]
    scale = total_emu / sum(widths)
    return [int(w * scale) for w in widths]


def apply_to(path, verbose=False):
    """Size every table in a document from its own content."""
    d = docx.Document(path)
    sec = d.sections[0]
    usable = sec.page_width - sec.left_margin - sec.right_margin
    for i, t in enumerate(d.tables, 1):
        set_table_layout_fixed(t)
        set_cell_margins(t)
        set_table_font(t, 9.0)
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
