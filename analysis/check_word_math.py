"""Check whether the mathematics survives into the Word document.

WHY THIS WAS NOT CHECKED BEFORE, AND WHY IT MATTERS

Every verification in this project has been over text: passages present, numbers unchanged, references
resolved, pointers valid. Mathematics is the one class of content that is neither plain text nor a
number, and a pipeline that converts markdown to Word can lose it in ways that leave the surrounding
prose intact. A formula that renders as raw LaTeX is a visible defect on the first page a reviewer
reads.

WHAT IS CHECKED

  * how many inline and display formulas the manuscript contains;
  * how the renderer treats them, by reading its code rather than assuming;
  * what the built Word document actually contains where a formula should be, including whether any
    LaTeX markup leaked through as literal text, and whether the document carries real OMML equations
    rather than the plain-text fallback.
"""
import io
import os
import re
import zipfile

import docx

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
MD = os.path.join(PAPER, 'manuscript_R1R2_v1.md')
DOCX = os.path.join(PAPER, 'manuscript_R1R2_v1.docx')
RENDERER = os.path.join(PAPER, 'make_docx.py')

DOLLAR = chr(36)


def main():
    md = io.open(MD, encoding='utf-8').read()

    # count formulas, avoiding escaped dollars
    inline = re.findall(r'(?<![' + DOLLAR + r'])' + DOLLAR + r'([^' + DOLLAR + r'\n]+)' +
                        DOLLAR + r'(?![' + DOLLAR + r'])', md)
    display = re.findall(DOLLAR * 2 + r'(.+?)' + DOLLAR * 2, md, re.S)
    print('manuscript: %d inline formulas, %d display blocks' % (len(inline), len(display)))
    print()
    print('--- sample inline formulas ---')
    for x in inline[:6]:
        print('    %s' % x.strip()[:76])
    print()
    print('--- display blocks ---')
    for x in display[:3]:
        print('    %s' % ' '.join(x.split())[:104])

    print()
    print('=== how the renderer handles them ===')
    src = io.open(RENDERER, encoding='utf-8').read()
    hits = [l for l in src.split('\n')
            if re.search(r'math|latex|omml|formula|rightarrow|to_unicode|sup|sub', l, re.I)]
    if hits:
        for l in hits[:14]:
            print('    %s' % l.strip()[:96])
    else:
        print('    no math handling found in the renderer')

    # what the document actually contains
    print()
    print('=== what the built Word file contains ===')
    d = docx.Document(DOCX)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                parts.append(c.text)
    txt = '\n'.join(parts)

    # OMML equations live in the document xml, not in the paragraph text
    with zipfile.ZipFile(DOCX) as z:
        xml = z.read('word/document.xml').decode('utf-8', 'replace')
    n_omml = xml.count('<m:oMath')
    print('  OMML equation elements    : %d' % n_omml)
    print('  literal $ signs in text   : %d' % txt.count(DOLLAR))
    print('  literal \\frac or \\text    : %d' % (txt.count(chr(92) + 'frac') +
                                                 txt.count(chr(92) + 'text')))
    print('  literal \\mathcal or ^     : %d' % (txt.count(chr(92) + 'mathcal') + txt.count('^')))

    print()
    print('--- a passage where a formula should appear ---')
    for probe in ('P(\\text{group}', 'drift', 'stance_gap', '='):
        i = txt.find(probe)
        if i > 0:
            print('    ...%s...' % ' '.join(txt[max(0, i - 120):i + 120].split())[:230])
            break

    print()
    print('--- the definitions paragraph, as it renders ---')
    i = txt.find('group composition')
    if i > 0:
        print('    %s' % ' '.join(txt[i:i + 420].split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
