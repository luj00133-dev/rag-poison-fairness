"""Remove the orphaned caption and renumber, so the caption count equals the table count.

The audit found sixteen captions against fifteen tables. The cause is a caption with no table under it:
Section 6.4 carries both "Table 14. poison@k under the adaptive attacker for off-manifold filtering" and
"Table 15. Adversarial inclusion under the adaptive attacker, by retrieval back-end", and only one table
follows them. An earlier merge combined two tables into one and left both captions behind; the numbering
pass then treated them as two tables, which shifted every later reference.

The second caption is the accurate one, since the table reports all defenses rather than off-manifold
filtering alone, so the first is removed. The numbering is then recomputed in document order, and the two
in-text references to Table 16 are updated to follow.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

ORPHAN = ('**Table 14.** `poison@k` under the adaptive attacker for off-manifold filtering, by '
          'back-end. `usage` is the attacker\'s semantic fidelity.')


def main():
    md = io.open(MD, encoding='utf-8').read()

    if ORPHAN in md:
        md = md.replace(ORPHAN, '', 1)
        md = re.sub(r'\n{3,}', '\n\n', md)
        print('orphaned caption removed')
    else:
        print('WARNING: orphaned caption not found verbatim; searching by prefix')
        m = re.search(r'\*\*Table 14\.\*\*[^\n]*\n', md)
        if m:
            md = md[:m.start()] + md[m.end():]
            md = re.sub(r'\n{3,}', '\n\n', md)
            print('removed by prefix match')

    # renumber every caption in document order through placeholders
    caps = list(re.finditer(r'\*\*Table\s+(\d+)\.\*\*', md))
    print('captions remaining: %d' % len(caps))
    for i, m in enumerate(reversed(caps), start=1):
        n = len(caps) - i + 1
        md = md[:m.start()] + ('**Table @@%d@@.**' % n) + md[m.end():]
    md = re.sub(r'@@(\d+)@@', r'\1', md)

    # the in-text references to the old Table 16 follow the shift
    n16 = len(re.findall(r'Table 16', md))
    md = re.sub(r'Table 16', 'Table 15', md)
    print('references to Table 16 updated to 15: %d' % n16)

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    check = io.open(MD, encoding='utf-8').read()
    lines = check.split('\n')
    nums = [int(x) for x in re.findall(r'\*\*Table\s+(\d+)\.\*\*', check)]
    starts = [i + 1 for i, l in enumerate(lines) if l.strip().startswith('|')
              and (i == 0 or not lines[i - 1].strip().startswith('|'))]
    print()
    print('captions: %s' % nums)
    print('tables  : %d' % len(starts))
    print('contiguous: %s' % (nums == list(range(1, len(nums) + 1))))
    print('captions equal tables: %s' % (len(nums) == len(starts)))
    print()
    print('=== every in-text reference and the caption it names ===')
    caps_map = {int(m.group(1)): ' '.join(m.group(2).split())
                for m in re.finditer(r'\*\*Table\s+(\d+)\.\*\*\s*(.{0,64})', check)}
    for m in re.finditer(r'(?<!\*\*)Table\s+(\d+)\b', check):
        ln = check[:m.start()].count('\n') + 1
        print('  L%-5d Table %-3s -> %s' % (ln, m.group(1), caps_map.get(int(m.group(1)), 'NO SUCH TABLE')[:58]))
    print()
    print('words: %d' % len(check.split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
