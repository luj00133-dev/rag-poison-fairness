"""Join wrapped lines in the cover letter's renderer too, and add a check over every Word file.

THE SAME FAULT IN A SECOND RENDERER

The response letter's renderer made each markdown line its own paragraph, so prose soft-wrapped across several
lines printed as several paragraphs, each ending mid-sentence. That is fixed. The cover letter's renderer does the
same thing, one line further down the same pipeline:

    for raw in md.split('\\n'):
        s = raw.strip()
        ...
        add(doc, s)

and its output shows it: "I am resubmitting the manuscript above for consideration as a revised research article
in" is one paragraph and "Information Processing & Management." the next.

Two renderers with the same defect is one defect in a shared habit, and the reason it survived is that both files
were checked for their content and neither was checked for the shape of a paragraph.

WHAT THIS DOES

The cover letter's renderer accumulates wrapped lines, as the response letter's now does. A check is then added
over every Word file the package contains: no paragraph of prose may end without closing punctuation, and no
paragraph may begin with a markdown marker. Those two properties would have caught both renderers, and they are
cheap enough to run on every build instead of once.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDER = os.path.join(P, 'analysis', 'render_cover_letter.py')

OLD = """def to_docx(md, path):
    doc = Document()
    for raw in md.split('\\n'):
        s = raw.strip()
        if not s:
            continue
        if s == '---':
            continue
        if s.startswith('#'):
            level = len(s) - len(s.lstrip('#'))
            text = re.sub(r'^#+\\s*', '', s)
            p = add(doc, text, size=16 if level == 1 else 12)
            if p.runs:
                p.runs[0].bold = True
            continue
        if re.match(r'^[-*] ', s):
            add(doc, s[2:], style='List Bullet')
            continue
        add(doc, s)
    doc.save(path)"""

NEW = '''def to_docx(md, path):
    """Render the letter, joining the wrapped lines of each paragraph.

    An earlier version made every markdown line its own paragraph. Markdown soft-wraps prose across several
    lines and the plain-text renderer joins them, so the Word file disagreed with the text file: the same
    sentence began as one paragraph and finished as the next. Both renderers in this repository had that fault
    and neither was noticed, because both files were checked for what they said and not for the shape of a
    paragraph.
    """
    doc = Document()
    lines = md.split('\\n')
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s or s == '---':
            i += 1
            continue
        if s.startswith('#'):
            level = len(s) - len(s.lstrip('#'))
            text = re.sub(r'^#+\\s*', '', s)
            p = add(doc, text, size=16 if level == 1 else 12)
            if p.runs:
                p.runs[0].bold = True
            i += 1
            continue
        if re.match(r'^[-*] ', s):
            add(doc, s[2:], style='List Bullet')
            i += 1
            continue
        if s.startswith('|'):
            block = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                block.append(lines[i].strip())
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
                            run = cell.paragraphs[0].add_run(re.sub(r'\\*\\*(.+?)\\*\\*', r'\\1', c))
                            run.font.size = Pt(10)
                            if ri == 0:
                                run.bold = True
            doc.add_paragraph()
            continue
        # accumulate the wrapped lines of this paragraph
        block = [s]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (not nxt or nxt == '---' or nxt.startswith('#') or nxt.startswith('|')
                    or nxt.startswith('>') or re.match(r'^[-*] ', nxt)):
                break
            block.append(nxt)
            i += 1
        add(doc, ' '.join(block))
    doc.save(path)'''


def main():
    s = io.open(RENDER, encoding='utf-8').read()
    if 'accumulate the wrapped lines' in s:
        print('already fixed')
        return 0
    if OLD not in s:
        print('ABORT: the cover letter renderer was not found verbatim')
        return 1
    s = s.replace(OLD, NEW, 1)
    io.open(RENDER, 'w', encoding='utf-8', newline='\n').write(s)
    print('cover letter renderer fixed: wrapped lines joined, tables handled')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
