"""Renumber the two figures whose order was wrong, so the numbers run in document order.

THE DEFECT

The dose-response figure was inserted at line 595 and numbered 6, but the encoder-scale figure sits at line
692 and is numbered 5. A reader meeting Figure 6 and then Figure 5 has to decide whether a figure is missing
or the numbering is careless, and the same question reaches the list of figure captions.

The two are swapped rather than renumbering everything after them, because only these two are out of order:
figures 1 to 4 are in order, and the remainder is empty.

The swap goes through a placeholder. A direct substitution would re-match its own output, turning every 5
into a 6 and then every 6, including the ones just written, into a 5.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def main():
    md = io.open(MD, encoding='utf-8').read()
    lines = md.split('\n')

    order = [(i + 1, int(m.group(1)))
             for i, l in enumerate(lines)
             for m in [re.search(r'!\[Figure (\d)\.', l)] if m]
    print('figure images in document order: %s' % order)
    nums = [n for _, n in order]
    if nums == sorted(nums):
        print('already in order')
        return 0

    print('out of order: %s' % nums)
    # swap the two labels by position in the document
    for pos, (ln, n) in enumerate(order):
        want = pos + 1
        if n != want:
            lines[ln - 1] = lines[ln - 1].replace('![Figure %d.' % n, '![Figure @@%d@@.' % want, 1)
            print('  line %d: Figure %d -> Figure %d' % (ln, n, want))
    md2 = '\n'.join(lines)
    md2 = re.sub(r'@@(\d+)@@', r'\1', md2)
    # the in-text reference to the dose-response figure follows its number
    md2 = md2.replace('**Figure 6** shows both findings', '**Figure 5** shows both findings')
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md2)

    check = io.open(MD, encoding='utf-8').read()
    after = [int(m.group(1)) for m in re.finditer(r'!\[Figure (\d)\.', check)]
    print()
    print('after: %s   in order: %s' % (after, after == sorted(after)))
    print('contiguous 1..n: %s' % (after == list(range(1, len(after) + 1))))

    print()
    print('=== in-text references, and the caption each names ===')
    caps = {int(m.group(1)): ' '.join(m.group(2).split())[:52]
            for m in re.finditer(r'!\[Figure (\d)\.\s*(.{0,60})', check)}
    for m in re.finditer(r'\*\*Figure (\d)\*\*', check):
        n = int(m.group(1))
        ln = check[:m.start()].count('\n') + 1
        print('  L%-5d Figure %d -> %s' % (ln, n, caps.get(n, 'NO SUCH FIGURE')))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
