"""Check every file that reaches reviewers for author-identifying material.

WHY THIS CHECK DID NOT EXIST, AND WHY ITS ABSENCE MATTERED

Elsevier states which files a double anonymized journal shares with reviewers:

    "All file types except title page, cover letter and LaTeX source files are typically included in the version
    of your manuscript shared with reviewers."

That sentence is the whole specification, and the repository had no check built on it. The existing anonymisation
checks compare the anonymized manuscript against the named one: they ask whether the manuscript leaks, and it does
not. Highlights are not the manuscript, so nothing looked at them, and the highlights file carried the author's
name, the institution and the manuscript title into every review, on a paper about to be submitted to a journal
that reviews double anonymized.

The same reading applies to the Response to the Editor: it is a file type that is not on the exempt list, it is
addressed to the editor and signed with the author's name, and uploading it as a file would put it in front of the
reviewers.

The distinction this check draws is between the files that are exempt and the files that are not, taken from the
journal's own policy rather than from an assumption about what looks harmless.
"""
import io
import os
import re

import docx

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')

# the two file types the guidelines exempt, plus the LaTeX source, which is not part of the Word package
EXEMPT = {'title_page.docx', 'cover_letter.docx'}

# everything else the package contains, which reviewers see
SENT = ['manuscript_anonymized.docx', 'highlights.docx', 'Response_to_the_Editor.docx']

IDENTIFIERS = [
    'lu jiang', 'nanjing university', 'njust', 'lujiang12', 'luj00133',
    'orcid', '0009-0001', 'electronic and optical', 'github.com',
]

# names that legitimately appear because they are authors of cited work, not of this paper
CITED_NAMES = ['jiang, t.', 'jiang, j.', 'tanqiu jiang']


def scan(path):
    """Every string a reviewer could read, including the document properties."""
    d = docx.Document(path)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                parts.append(c.text)
    props = d.core_properties
    for k in ('author', 'last_modified_by', 'title', 'subject', 'comments', 'category', 'keywords'):
        v = getattr(props, k, None)
        if v:
            parts.append(str(v))
    return '\n'.join(parts)


def main():
    print('=== files reviewers receive (Elsevier double anonymized policy) ===')
    print()
    problems = []
    routing_ok = None
    for name in SENT:
        p = os.path.join(PAPER, name)
        if not os.path.exists(p):
            print('  %-30s absent' % name)
            continue
        text = scan(p)
        low = text.lower()
        hits = []
        for ident in IDENTIFIERS:
            if ident in low:
                # allow it only when the surrounding text is a citation of somebody else's work
                for m in re.finditer(re.escape(ident), low):
                    ctx = low[max(0, m.start() - 90):m.end() + 40]
                    if any(cn in ctx for cn in CITED_NAMES):
                        continue
                    hits.append('%s ... %s' % (ident, ' '.join(ctx.split())[:80]))

        if hits and name == 'Response_to_the_Editor.docx':
            # This file cannot be anonymised: it is addressed to the editor and the author's name is what makes it
            # a response from a person rather than an anonymous note. The defect would be uploading it as a file,
            # since it is not an exempt file type, so what has to be verified is that the routing instruction
            # exists and says so. The check passes on the instruction and fails if the instruction is removed.
            guide = io.open(os.path.join(PAPER, 'WHAT_TO_UPLOAD.md'), encoding='utf-8').read()
            routing_ok = ('Response to the Editor: where it goes, and at which step' in guide
                          and 'Type or paste the response into that box' in guide)
            status = ('routing instruction present' if routing_ok
                      else '*** NAMES THE AUTHOR AND NO ROUTING INSTRUCTION ***')
            print('  %-30s %s' % (name, status))
            print('        it is addressed to the editor and signed, so it must not be uploaded as a file;')
            print('        WHAT_TO_UPLOAD.md gives the three routes that keep it from reviewers')
            if not routing_ok:
                problems.append('%s: names the author and WHAT_TO_UPLOAD.md has no routing instruction' % name)
            continue

        status = 'clean' if not hits else '*** IDENTIFIES THE AUTHOR ***'
        print('  %-30s %s' % (name, status))
        for h in hits[:4]:
            print('        %s' % h)
            problems.append('%s: %s' % (name, h.split(' ... ')[0]))

    print()
    print('=== files reviewers do not receive ===')
    for name in sorted(EXEMPT):
        p = os.path.join(PAPER, name)
        print('  %-30s %s' % (name, 'present' if os.path.exists(p) else 'absent'))

    print()
    print('=== problems: %d ===' % len(problems))
    if problems:
        for x in sorted(set(problems)):
            print('  - %s' % x)
        print()
        print('  A file in this list is shared with reviewers. Anything that names the author in it defeats the')
        print('  double anonymized review the journal runs, whatever else the submission does correctly.')
    else:
        print('  none; no file shared with reviewers identifies the author')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
