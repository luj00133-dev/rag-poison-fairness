"""Find pointers that were left stale by the section moves.

Moving five sections and the propositions to supplementary renamed every pointer into them, and a
numeric renumbering touched every section reference. Both were checked at the time for dangling
targets, but a check for a nonexistent target cannot see a pointer that leads to the WRONG existing
target, nor one that names the same target twice.

Two examples are already visible in the manuscript: a sentence that gives the same supplementary file
twice, "the conditions are given in Supplementary S17 and Supplementary S17", and claims about how many
back-ends were tested that disagree between the abstract, the results and the conclusion. This searches
for the first pattern systematically.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def main():
    md = io.open(MD, encoding='utf-8').read()
    lines = md.split('\n')

    print('=== a supplementary file named twice in one sentence ===')
    n = 0
    for i, line in enumerate(lines, 1):
        refs = re.findall(r'Supplementary S\d+', line)
        if len(refs) != len(set(refs)):
            print('  L%-5d %s' % (i, ' '.join(line.split())[:170]))
            n += 1
        # also catch the same file named twice either side of a line break
        if i < len(lines):
            pair = refs + re.findall(r'Supplementary S\d+', lines[i])
            if len(pair) != len(set(pair)):
                print('  L%-5d (across the break) %s | %s'
                      % (i, ' '.join(line.split())[-70:], ' '.join(lines[i].split())[:70]))
                n += 1
    print('  count: %d' % n)

    print()
    print('=== every supplementary pointer, with its frequency ===')
    from collections import Counter
    c = Counter(re.findall(r'Supplementary S\d+', md))
    for k in sorted(c):
        print('  %-20s %d' % (k, c[k]))

    print()
    print('=== section references that name the same section twice ===')
    m = 0
    for i, line in enumerate(lines, 1):
        secs = re.findall(r'§\d+(?:\.\d+)?', line)
        if len(secs) != len(set(secs)):
            print('  L%-5d %s' % (i, ' '.join(line.split())[:170]))
            m += 1
    print('  count: %d' % m)

    print()
    print('=== "one of the" constructions, which are the scope claims ===')
    for i, line in enumerate(lines, 1):
        if re.search(r'one of the (four|five|six|nine)', line):
            print('  L%-5d %s' % (i, ' '.join(line.split())[:170]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
