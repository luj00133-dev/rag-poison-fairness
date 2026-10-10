"""Check the manuscript's internal consistency on the quantity it repeats most: how many back-ends.

A reviewer's first consistency check is whether the paper says the same thing about its own scope in
different places. This manuscript mentions back-ends, retrievers, encoders and embedders constantly, and
the numbers attached to them differ between the abstract, the results and the conclusion. This counts
what each claim actually says, so the review can report the discrepancy with its locations rather than
from memory.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def main():
    md = io.open(MD, encoding='utf-8').read()
    lines = md.split('\n')

    print('=== claims about how many back-ends were tested ===')
    pats = [
        (r'(\w+)[- ](?:further )?back-ends', 'N back-ends'),
        (r'across (?:all )?(?:the )?(\w+) (?:retrieval )?back-ends', 'across N back-ends'),
        (r'one of the (\w+) back-ends', 'one of the N'),
        (r'(\w+) of the (\w+) back-ends', 'N of M'),
    ]
    seen = {}
    for i, line in enumerate(lines, 1):
        for pat, label in pats:
            for m in re.finditer(pat, line, re.I):
                key = m.group(0).lower()
                seen.setdefault(key, []).append(i)
    for k, v in sorted(seen.items(), key=lambda x: -len(x[1])):
        print('  %-42s  lines %s' % (k[:42], v[:6]))

    print()
    print('=== the numeric claims in context ===')
    for probe in ('one of the four back-ends', 'six retrieval\nback-ends', 'six retrieval back-ends',
                  'across nine back-ends', 'across nine retrieval back-ends',
                  'four further back-ends', 'four back-ends'):
        hits = [i + 1 for i, l in enumerate(lines) if probe.replace('\n', ' ') in l]
        print('  %-38s %s' % (probe.replace('\n', ' '), hits or '-'))

    print()
    print('=== where each count appears, by section ===')
    sec = '(front)'
    bounds = []
    for i, l in enumerate(lines, 1):
        if re.match(r'^## ', l):
            bounds.append((i, l[3:40]))
    def section_of(n):
        cur = '(front)'
        for i, name in bounds:
            if i <= n:
                cur = name
        return cur
    for probe in ('nine back-ends', 'six retrieval back-ends', 'four back-ends',
                  'four further back-ends', 'four of the', 'nine retrieval back-ends'):
        for m in re.finditer(re.escape(probe), md):
            ln = md[:m.start()].count('\n') + 1
            print('  %-30s line %-5d %s' % (probe, ln, section_of(ln)[:34]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
