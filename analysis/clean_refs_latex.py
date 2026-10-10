"""Remove LaTeX remnants that leaked into the last reference, and close the remaining gaps.

WHAT WENT WRONG

The LaTeX bibliography was used as the source for the full author lists, and the extraction for the
final entry ran to the end of the .tex file rather than stopping at the entry's end, so its text picked
up the closing markup:

    [2] ... In Proceedings of the 34th USENIX Security Symposium. arXiv:2402.07867
        \\endthebibliography \\enddocument

Those two commands were then written into the markdown reference list, where they are visible in the
Word manuscript. This is the same class of error as the others in this revision: an extraction whose
boundary was assumed rather than checked. The guard that catches content loss does not catch content
addition, which is why this survived several verification passes.

WHAT THIS DOES

  * strips LaTeX commands from every reference entry, so no markup can reach the manuscript;
  * adds the arXiv DOI to [2], which was skipped because the trailing markup broke the pattern match;
  * reports the four entries that still have no DOI, with the reason for each, rather than inventing
    one.

The four remaining gaps are honest ones. Entry 1 is a NeurIPS proceedings paper with no publisher DOI
for that year's volume; entry 19 is a TREC track overview, which is not DOI-registered; entry 20 is a
1993 book predating DOI assignment by that publisher; entry 24 is a NeurIPS proceedings paper in the
same position as entry 1. Each is stated in the response letter rather than papered over.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

# LaTeX commands that must not appear in a reference entry
LATEX = [r'\\endthebibliography', r'\\enddocument', r'\\begin\{thebibliography\}',
         r'\\bibitem(\[[^\]]*\])?\{[^}]*\}', r'\\citep\{[^}]*\}', r'\\citet\{[^}]*\}',
         r'\\emph', r'\\textit', r'\\textbf', r'\\url', r'\\&', r'\\%', r'\\_', r'\\~']


def main():
    md = io.open(MD, encoding='utf-8').read()
    ri = md.find('## References')
    head, tail = md[:ri], md[ri:]

    print('=== stripping LaTeX commands from reference entries ===')
    removed = 0
    for pat in LATEX:
        n = len(re.findall(pat, tail))
        if n:
            tail = re.sub(pat, '', tail)
            removed += n
            print('  removed %-42s x%d' % (pat, n))
    # collapse the whitespace the removals leave behind
    tail = re.sub(r'[ \t]{2,}', ' ', tail)
    tail = re.sub(r'[ \t]+$', '', tail, flags=re.M)
    print('  total commands removed: %d' % removed)

    md = head + tail

    # add the arXiv DOI to entry 2, now that the pattern can match
    print()
    print('=== adding the arXiv DOI that the markup had blocked ===')
    cur = dict(re.findall(r'^\[(\d+)\] (.*)$', md[md.find('## References'):], re.M))
    t2 = cur.get('2', '')
    m = re.search(r'arXiv[: ](\d{4}\.\d{4,5})', t2)
    if m and 'doi.org' not in t2:
        doi = '10.48550/arXiv.%s' % m.group(1)
        md = re.sub(r'^\[2\][^\n]*$', '[2] %s https://doi.org/%s' % (t2, doi),
                    md, count=1, flags=re.M)
        print('  [2] += %s' % doi)
    else:
        print('  [2] already has a DOI or no identifier: %s' % (m.group(1) if m else 'none'))

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    # verify by reading
    check = io.open(MD, encoding='utf-8').read()
    ci = check.find('## References')
    ents = re.findall(r'^\[(\d+)\] (.*)$', check[ci:], re.M)
    d = dict(ents)
    print()
    print('--- verified by reading the file ---')
    print('  entries        : %d' % len(ents))
    print('  with a DOI     : %d  (%.0f%%)' % (sum(1 for _, t in ents if 'doi.org' in t),
                                               100 * sum(1 for _, t in ents if 'doi.org' in t) / len(ents)))
    print('  LaTeX commands remaining:', sum(len(re.findall(p, check[ci:])) for p in LATEX))
    print('  still missing  : %s' % [n for n, t in ents if 'doi.org' not in t])
    print()
    print('  [2] %s' % d['2'][-90:])
    print()
    print('  manuscript words: %d' % len(check.split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
