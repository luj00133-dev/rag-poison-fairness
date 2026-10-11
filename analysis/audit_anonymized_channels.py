"""Audit the anonymized manuscript for every channel that can carry an identity, not just its prose.

WHY A SECOND, DIFFERENT AUDIT

The previous pass read the rendered pages and reported the body text clean. That pass missed a disclosure in the
supplementary archive, found later by checking each file rather than reading the manuscript. So the lesson is not
that the manuscript needs reading again but that "the text is clean" is one channel among several, and the ones
not yet tested are the ones most likely to still hold something.

The channels a .docx can carry an identity through, none of which appears on a printed page:

  * the body text and the tables, already checked;
  * headers and footers, which sit on every page and are not in the paragraph list a reader inspects;
  * footnotes and endnotes;
  * comments and tracked revisions, which can survive an edit and are invisible in the printed output;
  * custom document properties, which are a standard place for an author name or an institution;
  * the app.xml and core.xml metadata;
  * every URL anywhere in the package, since a personal link discloses as surely as a name;
  * the embedded images, whose pixels cannot be searched but whose file names and counts can be compared against
    what the named version embeds.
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

IDENTIFIERS = ['lujiang', 'luj00133', 'lu jiang', 'njust', 'nanjing',
               'github', 'orcid', '0009-0001', 'gmail']
# a URL that is not a DOI, a standard or a publisher is worth looking at
BENIGN = re.compile(r'doi\.org|arxiv\.org|acm\.org|ieee\.org|elsevier|sciencedirect|'
                    r'springer|w3\.org|iso\.org|nist\.gov|aclanthology|openreview|'
                    r'proceedings\.|neurips|icml|semanticscholar|aclanthology\.org', re.I)


def parts(path):
    with zipfile.ZipFile(path) as z:
        return {n: z.read(n) for n in z.namelist()}


def scan(label, text, hits):
    low = text.lower()
    for w in IDENTIFIERS:
        for m in re.finditer(re.escape(w), low):
            hits.append((label, w, ' '.join(text[max(0, m.start() - 60):m.end() + 60].split())))


def main():
    ap = parts(ANON)
    np_ = parts(NAMED)
    findings = []

    print('=== the XML parts present in each file ===')
    print('  anonymized: %s' % ', '.join(sorted(n for n in ap if n.endswith('.xml'))))
    print()

    print('=== 1. document properties ===')
    for part in ('docProps/core.xml', 'docProps/app.xml', 'docProps/custom.xml'):
        if part in ap:
            t = ap[part].decode('utf-8', 'replace')
            interesting = re.findall(r'<(?:dc:creator|cp:lastModifiedBy|dc:title|dc:subject|'
                                     r'Company|Manager|Template)>([^<]*)</', t)
            print('  %-22s %s' % (part, [x for x in interesting if x] or 'empty'))
            scan(part, t, findings)
        else:
            print('  %-22s absent' % part)

    print()
    print('=== 2. headers and footers ===')
    hf = sorted(n for n in ap if re.match(r'word/(header|footer)\d*\.xml', n))
    print('  parts: %s' % (hf or 'none'))
    for n in hf:
        t = ap[n].decode('utf-8', 'replace')
        words = re.findall(r'<w:t[^>]*>([^<]*)</w:t>', t)
        print('    %-22s text: %s' % (n.split('/')[-1], words or '(empty)'))
        scan(n, t, findings)

    print()
    print('=== 3. footnotes, endnotes, comments, revisions ===')
    for n in sorted(k for k in ap if re.search(r'footnotes|endnotes|comments', k)):
        t = ap[n].decode('utf-8', 'replace')
        words = re.findall(r'<w:t[^>]*>([^<]*)</w:t>', t)
        print('    %-30s %d text run(s)' % (n.split('/')[-1], len(words)))
        scan(n, t, findings)
    doc = ap['word/document.xml'].decode('utf-8', 'replace')
    print('    tracked insertions/deletions: %d / %d'
          % (doc.count('<w:ins '), doc.count('<w:del ')))

    print()
    print('=== 4. every URL in the package ===')
    urls = set()
    for n, data in ap.items():
        if not n.endswith(('.xml', '.rels')):
            continue
        for m in re.finditer(r'https?://[^\s"\'<>)]+', data.decode('utf-8', 'replace')):
            urls.add(m.group(0).rstrip('.,;'))
    for u in sorted(urls):
        print('    %-64s %s' % (u[:64], 'benign' if BENIGN.search(u) else '*** CHECK ***'))
        if not BENIGN.search(u):
            findings.append(('url', u, 'URL in the package'))

    print()
    print('=== 5. embedded images, against the named version ===')
    am = sorted(n for n in ap if n.startswith('word/media/'))
    nm = sorted(n for n in np_ if n.startswith('word/media/'))
    print('  anonymized: %d image(s), named: %d' % (len(am), len(nm)))
    same = sum(1 for a, b in zip(am, nm) if ap[a] == np_[b])
    print('  identical image bytes: %d of %d' % (same, min(len(am), len(nm))))

    print()
    print('=== 6. body text and tables, for completeness ===')
    d = docx.Document(ANON)
    body = '\n'.join(p.text for p in d.paragraphs)
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                body += '\n' + c.text
    scan('body', body, findings)
    print('  identifier matches in body and tables: %d'
          % len([f for f in findings if f[0] == 'body']))

    print()
    print('=== findings: %d ===' % len(findings))
    for where, what, ctx in findings:
        print('  %-10s %-14s %s' % (where, what, ctx[:96]))
    if not findings:
        print('  none')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
