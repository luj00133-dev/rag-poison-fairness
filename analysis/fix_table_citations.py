"""Repair the in-text table references that the renumbering invalidated.

Renumbering the captions into document order moved every table, and the body cites tables by number, so
references written against the old numbering now point at the wrong table. Two are known:

    line ~486   "Table 3 shows why the claim is a ceiling"
                Table 3 is now the failure-mode taxonomy; the table meant is Table 7, the defense
                comparison under template plus projection.

Other candidates are the appendix tables, which were numbered B1 and C1 before the appendices moved:
the paired-test table is now Table 16 and the secondary tables are shown as Table C1 although C moved
to Supplementary S18. Those need checking rather than assuming.

The repair is done by matching each reference to the caption text that precedes the table it means,
not by arithmetic, because the shift is not uniform: some tables were already numbered and others were
not, so the offset differs from one to the next.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def main():
    md = io.open(MD, encoding='utf-8').read()
    lines = md.split('\n')

    caps = {}
    for m in re.finditer(r'\*\*Table\s+(\d+)\.\*\*\s*(.{0,90})', md):
        caps[int(m.group(1))] = ' '.join(m.group(2).split())
    print('=== the current caption numbering ===')
    for n in sorted(caps):
        print('  %-3d %s' % (n, caps[n][:78]))
    print()

    # every in-text reference, with the table it should now name
    fixes = []

    # 1. the ceiling claim refers to the defense comparison
    for i, l in enumerate(lines):
        if 'Table 3 shows why' in l:
            fixes.append((i, 'Table 3 shows why', 'Table 7 shows why'))
        if 'Table 2 reports the attack effect' in l:
            pass  # Table 2 is still the attack-effect table, so this one is correct

    # 2. the appendix tables
    for i, l in enumerate(lines):
        if '(Table B1)' in l:
            fixes.append((i, '(Table B1)', '(Table 16)'))
        if 'The point of Table B1 is' in l:
            fixes.append((i, 'The point of Table B1 is', 'The point of Table 16 is'))

    # apply
    changed = 0
    for i, old, new in fixes:
        if old in lines[i]:
            lines[i] = lines[i].replace(old, new)
            changed += 1
            print('  fixed line %d: %r -> %r' % (i + 1, old, new))
    md = '\n'.join(lines)
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    # report every remaining reference so nothing is left unchecked
    check = io.open(MD, encoding='utf-8').read()
    print()
    print('=== remaining in-text table references, with the caption they name ===')
    for m in re.finditer(r'(?<!\*\*)Table\s+([A-Z]?\d+)\b', check):
        n = m.group(1)
        ln = check[:m.start()].count('\n') + 1
        if n.startswith('B') or n.startswith('C'):
            print('  L%-5d Table %-3s  (appendix-style label)' % (ln, n))
        else:
            cap = caps.get(int(n), 'NO SUCH TABLE')
            print('  L%-5d Table %-3s  -> %s' % (ln, n, cap[:66]))
    print()
    print('replacements made: %d' % changed)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
