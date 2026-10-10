"""Check whether the response letter cites table and figure numbers the manuscript still has.

WHY THIS IS NEEDED NOW

Every table was renumbered into document order and the orphaned caption was removed, so the manuscript
went from tables numbered 1 to 7 with gaps to a contiguous 1 to 15. The response letter was written
before that and cites the manuscript by number, so any reference it makes may now point at a different
table.

The editor's instruction was explicit that the response must stand on its own: "I should not have to look
at your manuscript to see what you did". A response that names the wrong table fails that instruction in
the way that costs the most, because the editor checks the claim against the manuscript and finds
something else.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
RESP = os.path.join(PAPER, 'Response_to_the_Editor.md')
MD = os.path.join(PAPER, 'manuscript_R1R2_v1.md')


def main():
    resp = io.open(RESP, encoding='utf-8').read()
    md = io.open(MD, encoding='utf-8').read()

    caps = {}
    for m in re.finditer(r'\*\*Table\s+(\d+)\.\*\*(.{0,70})', md):
        caps[int(m.group(1))] = ' '.join(m.group(2).split())
    figs = sorted({int(m.group(1)) for m in re.finditer(r'Figure\s+(\d+)\.', md)})

    print('the manuscript now has %d tables and %d figures' % (len(caps), len(figs)))
    print()

    problems = []
    print('=== table references in the response letter ===')
    n_tab = 0
    for m in re.finditer(r'\bTables?\s+(\d+)', resp):
        n_tab += 1
        n = int(m.group(1))
        ln = resp[:m.start()].count('\n') + 1
        cap = caps.get(n)
        print('  L%-5d Table %-3d -> %s' % (ln, n, cap[:58] if cap else 'NO SUCH TABLE'))
        if cap is None:
            problems.append('L%d cites Table %d, which does not exist' % (ln, n))
    if not n_tab:
        print('  none')

    print()
    print('=== figure references in the response letter ===')
    n_fig = 0
    for m in re.finditer(r'\bFigures?\s+(\d+)', resp):
        n_fig += 1
        n = int(m.group(1))
        ln = resp[:m.start()].count('\n') + 1
        print('  L%-5d Figure %d  %s' % (ln, n, 'exists' if n in figs else 'NO SUCH FIGURE'))
        if n not in figs:
            problems.append('L%d cites Figure %d, which does not exist' % (ln, n))
    if not n_fig:
        print('  none')

    print()
    print('=== section references, which also moved ===')
    secs = {m.group(1) for m in re.finditer(r'^#+\s+(\d+(?:\.\d+)*)', md, re.M)}
    bad_sec = []
    for m in re.finditer(r'§\s*(\d+(?:\.\d+)*)', resp):
        s = m.group(1)
        ln = resp[:m.start()].count('\n') + 1
        ok = any(x == s or x.startswith(s + '.') for x in secs)
        if not ok:
            bad_sec.append((ln, s))
    if bad_sec:
        for ln, s in bad_sec:
            print('  L%-5d section %s not found in the manuscript' % (ln, s))
        problems += ['section %s not in the manuscript' % s for _, s in bad_sec]
    else:
        print('  all %d section references resolve' % len(re.findall(r'§\s*\d', resp)))

    print()
    print('=== problems: %d ===' % len(problems))
    for p in problems:
        print('  - %s' % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
