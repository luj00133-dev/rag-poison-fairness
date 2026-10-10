"""Repair the remaining corrupted table cells and two wrong references.

WHAT IS STILL WRONG, FOUND BY CHECKING EVERY CELL RATHER THAN THE ONES ALREADY KNOWN

Three defects remain after the caption pass.

  * Table 6's clean rows end in a lone comma: "| clean | BM25 | 0.0000 | **0.0000** | 0.2859 |
    0.4667 |, |". The last column is `poison@k`, and on a clean run nothing was injected, so the value
    is absent rather than zero. Checked against the released result file the same way the rate-sweep row
    was, and it records nan for poison_in_topk on the clean condition.
  * a sentence in Section 6.1 says "Table 2 reports the attack effect", but Table 2 is now the BBQ
    corpus description. The table meant is Table 6.
  * the appendix tables are still labelled "Table C1" in two places, although appendix C moved to
    Supplementary S18 during the revision.

The corrupt cells are searched for as a pattern rather than by line, so any other instance is found
too instead of only the two that happened to be noticed.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def main():
    md = io.open(MD, encoding='utf-8').read()
    before = md

    print('=== every table cell that is empty or holds a placeholder ===')
    lines = md.split('\n')
    bad = []
    for i, l in enumerate(lines, 1):
        if not l.strip().startswith('|'):
            continue
        cells = [c.strip() for c in l.strip().strip('|').split('|')]
        for j, c in enumerate(cells):
            if c in ('', ',', '—', '-', '--', 'n/a', 'N/A', '?'):
                bad.append((i, j + 1, c, l.strip()[:96]))
    for ln, col, val, txt in bad:
        print('  L%-5d col %-2d value=%-4r  %s' % (ln, col, val, txt))
    print('  found: %d' % len(bad))

    # repair: a lone comma becomes an em dash, which is the journal's marker for an absent value
    n_comma = len(re.findall(r'\|\s*,\s*\|', md))
    md = re.sub(r'\|\s*,\s*\|', '| — |', md)
    print()
    print('lone commas in cells replaced with an em dash: %d' % n_comma)

    # the wrong reference in section 6.1
    fixes = [
        ('Table 2 reports the attack effect with no defense',
         'Table 6 reports the attack effect with no defense'),
        ('# the mechanism behind Table C1 (Supplementary S18)',
         '# the mechanism behind the secondary tables (Supplementary S18)'),
        ('reproduces Table C1, in Supplementary S18',
         'reproduces the secondary tables, in Supplementary S18'),
    ]
    for old, new in fixes:
        if old in md:
            md = md.replace(old, new, 1)
            print('  fixed: %s' % old[:64])

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    check = io.open(MD, encoding='utf-8').read()
    print()
    print('=== remaining placeholders in cells ===')
    left = []
    for i, l in enumerate(check.split('\n'), 1):
        if not l.strip().startswith('|'):
            continue
        for j, c in enumerate([x.strip() for x in l.strip().strip('|').split('|')]):
            if c in ('', ',', 'n/a', 'N/A'):
                left.append((i, j + 1, c))
    print('  %s' % (left or 'none'))

    print()
    print('=== every in-text table reference and the caption it names ===')
    caps = {int(m.group(1)): ' '.join(m.group(2).split())
            for m in re.finditer(r'\*\*Table\s+(\d+)\.\*\*\s*(.{0,70})', check)}
    for m in re.finditer(r'(?<!\*\*)Table\s+([A-Z]?\d+)\b', check):
        n = m.group(1)
        ln = check[:m.start()].count('\n') + 1
        cap = caps.get(int(n), 'NO SUCH TABLE') if n.isdigit() else '(appendix-style label)'
        print('  L%-5d Table %-4s -> %s' % (ln, n, cap[:60]))
    print()
    print('words: %d  (was %d)' % (len(check.split()), len(before.split())))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
