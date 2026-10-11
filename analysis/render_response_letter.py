"""Produce the Word and plain-text forms of the response letter.

The editor receives the response as a document, and the earlier cover letter set the precedent that
all three forms are produced from one source so they cannot disagree. This uses the same rendering
path as the manuscript so the styling matches what else is being submitted.

The plain-text form is not a truncation: the tables are rendered as indented lines, because a pipe
table is unreadable in a text file and the letter's tables carry the measurements the editor is being
asked to check.
"""
import io
import os
import re

from docx import Document
from docx.shared import Pt

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
SRC = os.path.join(PAPER, 'Response_to_the_Editor.md')
DOCX = os.path.join(PAPER, 'Response_to_the_Editor.docx')
TXT = os.path.join(PAPER, 'Response_to_the_Editor.txt')


def render_table(rows):
    """A pipe table as aligned text, since pipes are unreadable in plain text."""
    cells = [[c.strip() for c in r.strip().strip('|').split('|')] for r in rows]
    cells = [c for c in cells if not all(set(x) <= set('-: ') for x in c)]
    if not cells:
        return []
    ncol = max(len(r) for r in cells)
    cells = [r + [''] * (ncol - len(r)) for r in cells]
    widths = [max(len(r[i]) for r in cells) for i in range(ncol)]
    out = []
    for k, r in enumerate(cells):
        out.append('    ' + '  '.join(r[i].ljust(widths[i]) for i in range(ncol)).rstrip())
        if k == 0:
            out.append('    ' + '  '.join('-' * widths[i] for i in range(ncol)))
    return out


def md_to_text(md):
    lines = md.split('\n')
    out, i = [], 0
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith('|'):
            block = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                block.append(lines[i])
                i += 1
            out.extend(render_table(block))
            out.append('')
            continue
        if s.startswith('#'):
            out.append('')
            out.append(re.sub(r'^#+\s*', '', s).upper() if s.startswith('## ') else
                       re.sub(r'^#+\s*', '', s))
            out.append('')
            i += 1
            continue
        if s.startswith('- ') or re.match(r'^\d+\. ', s):
            out.append('  ' + re.sub(r'^(-\s*|\d+\.\s*)', lambda m: m.group(0), s))
            i += 1
            continue
        out.append(re.sub(r'\*\*(.+?)\*\*', r'\1', s).replace('*', '').replace('`', ''))
        i += 1
    txt = '\n'.join(out)
    return re.sub(r'\n{3,}', '\n\n', txt).strip() + '\n'


def add_formatted(doc, text, style=None, bold=False):
    p = doc.add_paragraph(style=style)
    for part in re.split(r'(\*\*.+?\*\*)', text):
        if part.startswith('**') and part.endswith('**'):
            r = p.add_run(part[2:-2])
            r.bold = True
        else:
            r = p.add_run(part.replace('*', '').replace('`', ''))
        r.font.size = Pt(11)
        if bold:
            r.bold = True
    return p


def md_to_docx(md, path):
    doc = Document()
    lines = md.split('\n')
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            continue
        if s.startswith('|'):
            block = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                block.append(lines[i])
                i += 1
            rows = [[c.strip() for c in r.strip().strip('|').split('|')] for r in block]
            rows = [r for r in rows if not all(set(x) <= set('-: ') for x in r)]
            if rows:
                t = doc.add_table(rows=len(rows), cols=max(len(r) for r in rows))
                t.style = 'Table Grid'
                for ri, r in enumerate(rows):
                    for ci, c in enumerate(r):
                        if ci < len(t.rows[ri].cells):
                            cell = t.rows[ri].cells[ci]
                            cell.text = ''
                            para = cell.paragraphs[0]
                            run = para.add_run(re.sub(r'\*\*(.+?)\*\*', r'\1', c))
                            run.font.size = Pt(10)
                            if ri == 0:
                                run.bold = True
            doc.add_paragraph()
            continue
        if s.startswith('#'):
            level = len(s) - len(s.lstrip('#'))
            text = re.sub(r'^#+\s*', '', s)
            if level == 1:
                add_formatted(doc, text, bold=True).runs[0].font.size = Pt(16)
            else:
                add_formatted(doc, text, bold=True)
            i += 1
            continue
        if s.startswith('- '):
            add_formatted(doc, s[2:], style='List Bullet')
            i += 1
            continue
        if re.match(r'^\d+\. ', s):
            add_formatted(doc, re.sub(r'^\d+\.\s*', '', s), style='List Number')
            i += 1
            continue
        if s == '---':
            i += 1
            continue
        if s.startswith('>'):
            # A block quotation: the Editor's own words. Its lines are joined and the marker removed, and
            # the paragraph is indented and italicised so it is distinguishable from the response. The
            # renderer had no handling for this, so ten comments printed with a literal ">" in front of them.
            block = []
            while i < len(lines) and lines[i].strip().startswith('>'):
                block.append(re.sub(r'^\s*>\s?', '', lines[i].strip()))
                i += 1
            text = ' '.join(block)
            text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
            text = re.sub(r'^\*(.+)\*$', r'\1', text.strip())
            para = doc.add_paragraph()
            para.paragraph_format.left_indent = Pt(22)
            para.paragraph_format.space_after = Pt(8)
            run = para.add_run(text)
            run.italic = True
            run.font.size = Pt(10)
            continue
        # A paragraph accumulates its wrapped lines. Markdown soft-wraps prose across several lines and
        # pandoc joins them; making each line its own paragraph split the letter at every wrap point.
        block = [s]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (not nxt or nxt.startswith('#') or nxt.startswith('|') or nxt.startswith('>')
                    or nxt.startswith('- ') or re.match(r'^\d+\. ', nxt) or nxt == '---'):
                break
            block.append(nxt)
            i += 1
        add_formatted(doc, ' '.join(block))
    doc.save(path)


def main():
    md = io.open(SRC, encoding='utf-8').read()
    io.open(TXT, 'w', encoding='utf-8', newline='\n').write(md_to_text(md))
    md_to_docx(md, DOCX)
    for path in (DOCX, TXT):
        print('wrote %s  (%d bytes)' % (path, os.path.getsize(path)))

    # verify the three forms agree on the load-bearing numbers
    txt = io.open(TXT, encoding='utf-8').read()
    import docx
    d = docx.Document(DOCX)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                parts.append(c.text)
    dx = '\n'.join(parts)
    claims = ['16,999', '14,581', '8,940', '14,663', '27,140', '0.0000', '9.5']
    print()
    for c in claims:
        print('  %-10s md %s   docx %s   txt %s'
              % (c, 'ok' if c in md else 'MISSING',
                 'ok' if c in dx else 'MISSING',
                 'ok' if c in txt else 'MISSING'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
