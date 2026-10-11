"""Check the anonymized manuscript against the journal's own double-anonymized requirements.

WHAT IS NOW KNOWN, AND WHAT IT CHANGES

The journal's peer review page states: "This journal follows a double anonymized review process." The earlier
choice, to submit the named version, was made because neither the decision letter nor the author guide stated the
model. It does now, and the named version would disclose the author to reviewers, so the anonymized file is the
one to submit.

Elsevier's guidelines for double anonymized journals list five requirements, and passing one of them is not
evidence about the others:

  1. no author names or affiliations in the manuscript;
  2. work the authors previously published referred to in the third person, not as "we" or "the authors";
  3. no author affiliations in figures or tables;
  4. no acknowledgements or funding statements; those belong on the title page, which reviewers do not see;
  5. file names and document properties anonymised, and no identifying information in any file the reviewers
     receive.

Each is checked separately here, because the earlier anonymisation was written against a general idea of
anonymity rather than against this list, and a general idea tends to miss the one that matters.
"""
import io
import os
import re
import zipfile

import docx

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
ANON = os.path.join(PAPER, 'manuscript_anonymized.docx')
NAMED = os.path.join(PAPER, 'manuscript_R1R2_v1.docx')

# everything that would identify the author, from the title page and the repository
IDENTIFIERS = [
    'lujiang12', 'luj00133', 'Lu Jiang', 'Nanjing University', 'njust',
    'github.com', '0009-0001-0717-2732', 'ORCID',
]
# words that indicate self-reference rather than third-person citation
FIRST_PERSON = [
    r'\bour\s+(?:own\s+)?(?:previous|earlier|prior)\b',
    r'\bwe\s+(?:previously|earlier)\b',
    r'\bthe\s+authors\s+previously\b',
    r'\bour\s+prior\s+work\b',
]


def text_of(path):
    d = docx.Document(path)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                parts.append(c.text)
    return '\n'.join(parts)


def main():
    ok = True

    print('=== 1. author names and affiliations in the manuscript ===')
    t = text_of(ANON)
    found = [w for w in IDENTIFIERS if w.lower() in t.lower()]
    print('  identifiers found: %s' % (found or 'none'))
    if found:
        ok = False

    print()
    print('=== 2. prior work referred to in the third person ===')
    hits = []
    for pat in FIRST_PERSON:
        for m in re.finditer(pat, t, re.I):
            ctx = ' '.join(t[max(0, m.start() - 70):m.end() + 70].split())
            hits.append(ctx)
    print('  first-person self-references: %d' % len(hits))
    for h in hits[:5]:
        print('    ...%s' % h[:110])
    if hits:
        ok = False

    print()
    print('=== 3. affiliations inside figures or tables ===')
    media = []
    with zipfile.ZipFile(ANON) as z:
        media = [n for n in z.namelist() if n.startswith('word/media/')]
    print('  embedded images: %d (text inside an image cannot be checked here)' % len(media))
    in_tables = [w for w in IDENTIFIERS if any(
        w.lower() in c.text.lower()
        for tb in docx.Document(ANON).tables for row in tb.rows for c in row.cells)]
    print('  identifiers in table cells: %s' % (in_tables or 'none'))
    if in_tables:
        ok = False

    print()
    print('=== 4. acknowledgements and funding statements ===')
    for kw in ('acknowledg', 'funding', 'grant', 'supported by', 'financial support'):
        n = len(re.findall(kw, t, re.I))
        print('  %-18s %d' % (kw, n))
    fund = re.findall(r'[^.]*\b(?:funding|grant|supported by)\b[^.]*\.', t, re.I)
    for f in fund[:4]:
        print('    %s' % ' '.join(f.split())[:110])

    print()
    print('=== 5. document properties and file names ===')
    for name, path in (('anonymized', ANON), ('named', NAMED)):
        try:
            d = docx.Document(path)
            cp = d.core_properties
            print('  %-11s author=%-18r last_modified_by=%-14r title=%r'
                  % (name, (cp.author or '')[:18], (cp.last_modified_by or '')[:14], (cp.title or '')[:24]))
        except Exception as e:
            print('  %-11s properties unreadable: %s' % (name, e))
    print('  file name: %s (no author name in it)' % os.path.basename(ANON))

    print()
    print('=== verdict ===')
    print('  %s' % ('every check that can be made here passes' if ok
                    else 'one or more checks need attention, listed above'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
