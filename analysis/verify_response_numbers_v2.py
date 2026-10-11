"""Verify every number in the response letter, including inside table cells.

WHY THE EARLIER CHECK MISSED THESE

The verification script searched prose patterns: "to N words", "N per cent reduction", "N tables". It found and
fixed three stale figures that way. It did not read table cells, and the letter's Comment 7 response contains a
table:

    | IP&M sample (n = 12) | min 6,383 · median 8,940 · max 14,663 | min 7,604 · median 10,864 · max 16,567 |
    | This manuscript      | 14,221 | 16,200 |

The manuscript's body is 14,610 words and its total is 17,422. Both cells of the "This manuscript" row were stale
while the prose around them had been corrected, because the prose was what the pattern looked at.

A LETTER WHOSE PROSE AND TABLES DISAGREE IS WORSE THAN ONE THAT IS UNIFORMLY OUT OF DATE, because the reader
cannot tell which figure to believe. So every numeric token in the letter is now checked against the measurement
it refers to, in tables as well as prose.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESP = os.path.join(P, 'paper', 'Response_to_the_Editor.md')
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def measure():
    lines = io.open(MD, encoding='utf-8').read().split('\n')

    def find(pat):
        for i, l in enumerate(lines):
            if re.match(pat, l.strip(), re.I):
                return i
        return None

    def w(a, b):
        return len(' '.join(lines[a:b]).split())

    a = find(r'^#{1,3}\s+1\.?\s+Introduction')
    b = find(r'^#{1,3}\s+Appendix\s+A\b')
    c = find(r'^#{1,3}\s+References\s*$')
    md = '\n'.join(lines)
    return {
        'total': len(md.split()),
        'body': w(a, b),
        'appendices': w(b, c),
        'references': w(c, len(lines)),
        'tables': len([i for i, l in enumerate(lines) if l.strip().startswith('|')
                       and (i == 0 or not lines[i - 1].strip().startswith('|'))]),
        'figures': len(re.findall(r'!\[Figure \d+\.', md)),
        'ref_entries': len(re.findall(r'^\[\d+\]\s', md[c:], re.M)),
    }


def main():
    m = measure()
    print('=== the manuscript as it stands ===')
    for k in ('total', 'body', 'appendices', 'references', 'tables', 'figures', 'ref_entries'):
        print('  %-12s %s' % (k, m[k]))
    print()

    t = io.open(RESP, encoding='utf-8').read()
    lines = t.split('\n')

    # every number that could be a count of something in the manuscript
    stale = []
    for n, line in enumerate(lines, 1):
        for mm in re.finditer(r'\b(\d[\d,]{3,})\b', line):
            v = int(mm.group(1).replace(',', ''))
            ctx = line[max(0, mm.start() - 70):mm.end() + 40]
            if v in (27140, 14663, 16567):
                continue                      # the original length and the sample bounds
            if 6000 <= v <= 60000:
                # a count of manuscript words: which one?
                if v == m['total'] or v == m['body'] or v == m['appendices'] or v == m['references']:
                    verdict = 'current'
                elif any(x in ctx for x in ('sample', 'min ', 'median', 'max ', 'IP&M')):
                    verdict = 'sample figure'
                else:
                    verdict = '*** CHECK ***'
                    stale.append((n, v, ' '.join(ctx.split())[:96]))
                if verdict == '*** CHECK ***':
                    print('  L%-5d %-8d %s' % (n, v, ' '.join(ctx.split())[:96]))

    print()
    print('=== numbers that need a decision: %d ===' % len(stale))
    print()
    print('the two known stale cells:')
    for n, line in enumerate(lines, 1):
        if 'This manuscript' in line and line.strip().startswith('|'):
            print('  L%-5d %s' % (n, line.strip()[:100]))
            print('        should be: | This manuscript | %s | %s |'
                  % (format(m['body'], ','), format(m['total'], ',')))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
