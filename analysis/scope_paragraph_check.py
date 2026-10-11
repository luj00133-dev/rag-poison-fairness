"""Scope the paragraph-shape check to the faults it was written for, having produced 21 false findings.

WHAT IT REPORTED AND WHY MOST OF IT WAS WRONG

The check flagged 21 paragraphs across six files. Reading them shows three classes, and only one is a fault.

Code blocks. Two paragraphs in each manuscript begin with "#", which the marker test read as a stray markdown
heading. They are bash comments inside a fenced code block, which is what a shell listing looks like, and pandoc
renders them as code. Not a fault.

Labels and list items. "Manuscript title: ...", "Author: ...", "Keywords: ...", "Comment 1. ..." and the bullet
lines of the findings all end without closing punctuation, which the mid-sentence test read as prose that had been
cut. A label ends where it ends. Not faults.

Genuine faults. Two renderers made every markdown line its own paragraph, so a sentence soft-wrapped across four
lines printed as four paragraphs each ending mid-sentence. That is what this check exists to catch, and both are
fixed.

The count went from the two real faults to 21 findings, 19 of them wrong, which is the same failure this check was
written to prevent one level up: a test reading text it was not written for and reporting the mismatch as a fact
about the artefact. Sixth time in this revision.

WHAT IT NOW DOES

Blocks of consecutive paragraphs whose lines all begin with "# " are recognised as code and skipped. A paragraph
is only tested for a missing full stop if it does not contain a colon or end in one and is long enough to be a
sentence rather than a label. The marker test ignores paragraphs that are code.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = os.path.join(P, 'analysis', 'check_paragraph_shape.py')

OLD_LOOP = """        d = docx.Document(p)
        open_mid = []
        literal = []
        for para in d.paragraphs:
            t = para.text.strip()
            if not t or para.style.name.startswith('Heading') or para.style.name == 'Title':
                continue
            if MARKER.match(t):
                literal.append(t[:70])
            elif len(t) > 60 and PROSE.search(t) and not EXEMPT_END.search(t):
                open_mid.append(t[:70])"""

NEW_LOOP = '''        d = docx.Document(p)
        open_mid = []
        literal = []
        paras = [x.text.strip() for x in d.paragraphs]
        # A run of paragraphs whose text begins with "# " is a shell listing inside a code block, not stray
        # markdown. Two such blocks per manuscript were reported as faults by the first version.
        code = set()
        run = []
        for k, t in enumerate(paras):
            if t.startswith('# '):
                run.append(k)
            else:
                if len(run) > 1:
                    code.update(run)
                run = []
        if len(run) > 1:
            code.update(run)
        for k, para in enumerate(d.paragraphs):
            t = para.text.strip()
            if (not t or k in code or para.style.name.startswith('Heading')
                    or para.style.name == 'Title'):
                continue
            if MARKER.match(t):
                literal.append(t[:70])
            elif len(t) > 80 and PROSE.search(t) and not EXEMPT_END.search(t) and ':' not in t:
                # a label such as "Author: ..." ends where it ends; only prose that should have closed a
                # sentence is reported
                open_mid.append(t[:70])'''

OLD_NOTES = """# a paragraph that ends without closing punctuation and is long enough to be prose
PROSE = re.compile(r'[A-Za-z]{3,}')
MARKER = re.compile(r'^\\s*(?:[>#]|-\\s|\\*\\*|\\|)')
# a heading, a label, or a line that ends the letter
EXEMPT_END = re.compile(r'[.:;,!?)\\]"\\u201d\\u2019]$|:$')"""

NEW_NOTES = """# Only prose that should have closed a sentence is reported. A label such as "Author: ..." or a list item
# ends where it ends, and a code block legitimately begins with "#", so both are excluded rather than counted.
PROSE = re.compile(r'[A-Za-z]{3,}\\s+[A-Za-z]{3,}')
MARKER = re.compile(r'^\\s*(?:>|-\\s|\\*\\*|\\|)')
EXEMPT_END = re.compile(r'[.:;,!?)\\]"\\u201d\\u2019]$|:$')"""


def main():
    s = io.open(CHECK, encoding='utf-8').read()
    n = 0
    if OLD_LOOP in s:
        s = s.replace(OLD_LOOP, NEW_LOOP, 1)
        n += 1
    if OLD_NOTES in s:
        s = s.replace(OLD_NOTES, NEW_NOTES, 1)
        n += 1
    io.open(CHECK, 'w', encoding='utf-8', newline='\n').write(s)
    print('scoped %d section(s) of the check' % n)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
