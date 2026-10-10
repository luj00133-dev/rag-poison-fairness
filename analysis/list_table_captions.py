"""List every table with the line before it, so the ones lacking a caption are unambiguous."""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def main():
    lines = io.open(MD, encoding='utf-8').read().split('\n')
    starts = [i for i, l in enumerate(lines) if l.strip().startswith('|')
              and (i == 0 or not lines[i - 1].strip().startswith('|'))]
    print('pipe tables: %d' % len(starts))
    print()
    missing = []
    for n, s in enumerate(starts, 1):
        # the closest preceding non-blank line
        j = s - 1
        while j >= 0 and not lines[j].strip():
            j -= 1
        prev = lines[j].strip() if j >= 0 else ''
        has_label = bool(re.search(r'\*\*Table\s+[A-Z]?\d+\.?\*\*', prev))
        header = lines[s]
        cols = header.count('|') - 1
        print('%-3d line %-5d cols %-2d  %s' % (n, s + 1, cols,
                                                'CAPTIONED' if has_label else 'NO CAPTION'))
        print('     prev: %s' % (prev[:100] or '(blank)'))
        if not has_label:
            missing.append((n, s + 1, prev[:80]))
    print()
    print('tables without a caption: %d' % len(missing))
    for n, ln, prev in missing:
        print('  table %-3d line %-5d  prev=%r' % (n, ln, prev))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
