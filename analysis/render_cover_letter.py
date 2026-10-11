"""Render the cover letter to Word and plain text from its markdown, so the three cannot disagree.

WHY THIS EXISTS RATHER THAN REUSING WHAT WAS THERE

The cover letter's three forms were produced by two different scripts, and updating the markdown left
the Word and text versions describing the previous submission: both still said "I am submitting"
rather than "I am resubmitting", and neither carried the revision section. Three forms of one document
that disagree is the same defect as the stale highlight found earlier in this pass, and it was found the
same way, by checking the artefact rather than the script that wrote it.

This renders all three from the markdown source, which is the pattern already used for the response
letter, and then verifies that the load-bearing claims appear in all three.
"""
import io
import os
import re

import docx
from docx import Document
from docx.shared import Pt

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
SRC = os.path.join(PAPER, 'cover_letter.md')
DOCX = os.path.join(PAPER, 'cover_letter.docx')
TXT = os.path.join(PAPER, 'cover_letter.txt')

# claims that must survive into every form
CHECKS = ['resubmitting', 'This is a revision', '17,222', '37 per cent', '14,385',
          'Response to the Editor', 'double anonymized', 'Research objectives', 'Section 3, Data']


def render_table(rows):
    cells = [[c.strip() for c in r.strip().strip('|').split('|')] for r in rows]
    cells = [c for c in cells if not all(set(x) <= set('-: ') for x in c)]
    if not cells:
        return []
    n = max(len(r) for r in cells)
    cells = [r + [''] * (n - len(r)) for r in cells]
    w = [max(len(r[i]) for r in cells) for i in range(n)]
    out = []
    for k, r in enumerate(cells):
        out.append('    ' + '  '.join(r[i].ljust(w[i]) for i in range(n)).rstrip())
        if k == 0:
            out.append('    ' + '  '.join('-' * w[i] for i in range(n)))
    return out


def to_text(md):
    out, i = [], 0
    lines = md.split('\n')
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
            out.append(re.sub(r'^#+\s*', '', s).upper() if s.startswith('## ')
                       else re.sub(r'^#+\s*', '', s))
            out.append('')
            i += 1
            continue
        if re.match(r'^[-*] ', s):
            out.append('  ' + s)
            i += 1
            continue
        out.append(re.sub(r'\*\*(.+?)\*\*', r'\1', s).replace('*', '').replace('`', ''))
        i += 1
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(out)).strip() + '\n'


def add(doc, text, style=None, size=11):
    p = doc.add_paragraph(style=style)
    for part in re.split(r'(\*\*.+?\*\*)', text):
        if part.startswith('**') and part.endswith('**'):
            r = p.add_run(part[2:-2])
            r.bold = True
        else:
            r = p.add_run(part.replace('*', '').replace('`', ''))
        r.font.size = Pt(size)
    return p


def to_docx(md, path):
    doc = Document()
    for raw in md.split('\n'):
        s = raw.strip()
        if not s:
            continue
        if s == '---':
            continue
        if s.startswith('#'):
            level = len(s) - len(s.lstrip('#'))
            text = re.sub(r'^#+\s*', '', s)
            p = add(doc, text, size=16 if level == 1 else 12)
            if p.runs:
                p.runs[0].bold = True
            continue
        if re.match(r'^[-*] ', s):
            add(doc, s[2:], style='List Bullet')
            continue
        add(doc, s)
    doc.save(path)


def main():
    md = io.open(SRC, encoding='utf-8').read()
    io.open(TXT, 'w', encoding='utf-8', newline='\n').write(to_text(md))
    to_docx(md, DOCX)

    print('rendered three forms from %s' % os.path.basename(SRC))
    print()
    parts = {'md': md, 'txt': io.open(TXT, encoding='utf-8').read()}
    d = docx.Document(DOCX)
    pts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                pts.append(c.text)
    parts['docx'] = '\n'.join(pts)

    print('%-28s %-8s %-8s %s' % ('claim', 'md', 'txt', 'docx'))
    bad = 0
    for c in CHECKS:
        # Compared case-insensitively. The plain-text form uppercases headings, so a literal match
        # reported "This is a revision" as missing from the .txt when it was present as "THIS IS A
        # REVISION". A guard that raises false alarms gets ignored, which is worse than not having it.
        row = ['ok' if c.lower() in parts[k].lower() else 'MISSING'
               for k in ('md', 'txt', 'docx')]
        if 'MISSING' in row:
            bad += 1
        print('%-28s %-8s %-8s %s' % (c[:28], *row))
    print()
    for k in ('md', 'txt', 'docx'):
        print('  %-5s %d words' % (k, len(parts[k].split())))
    print()
    print('RESULT: %s' % ('all three forms agree' if bad == 0
                          else '%d claim(s) missing from some form' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
