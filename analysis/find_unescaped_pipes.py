"""Find pipe characters inside table cells that markdown reads as cell separators.

THE DEFECT

Table 5's rows do not all have the same number of cells: three, four and five against a three-column header. The
cause is LaTeX absolute-value bars written as `\\|` inside a math span, which markdown counts as cell separators:

    | `stance_shift` | R2 (control) | $\\max_g \\|P_{\\text{fav}}(g) - P^{*}_{\\text{fav}}(g)\\|$ vs corpus |

Markdown sees five cells there and four in the row above, so the table renders with the definition column broken
into pieces and the last pieces pushed into columns that do not exist. On the page that reads as a table whose
right-hand column contains fragments.

An audit reported the ragged widths, and the cause was visible only by reading the row rather than the count. A
row of the wrong width is a symptom; a pipe inside a cell is the fault.

WHAT THIS CHECKS

Every table row is split on pipes that are not escaped (`\\|`) and not inside a math span... but a math span is
exactly where these occur, so the test is simpler: within a table row, count the pipes and compare against the
header. Then, for any mismatch, list the pipes that sit inside `$...$` so the offending ones can be escaped.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def math_spans(line):
    """The (start, end) ranges of $...$ in a line."""
    out = []
    for m in re.finditer(r'\$[^$]*\$', line):
        out.append((m.start(), m.end()))
    return out


def main():
    lines = io.open(MD, encoding='utf-8').read().split('\n')
    starts = [i for i, l in enumerate(lines) if l.strip().startswith('|')
              and (i == 0 or not lines[i - 1].strip().startswith('|'))]

    problems = []
    for n, s in enumerate(starts, 1):
        k = s
        block = []
        while k < len(lines) and lines[k].strip().startswith('|'):
            block.append((k + 1, lines[k]))
            k += 1
        # the header row and its separator
        cells = [c.strip() for c in block[0][1].strip().strip('|').split('|')]
        ncols = len(cells)
        widths = {}
        for ln, row in block:
            w = len(row.strip().strip('|').split('|'))
            widths.setdefault(w, []).append(ln)
        if len(widths) == 1:
            continue
        problems.append((n, ncols, widths, block))

    print('=== tables whose rows disagree on the number of cells: %d ===' % len(problems))
    print()
    for n, ncols, widths, block in problems:
        print('  table %d: header has %d columns; rows split into %s'
              % (n, ncols, {w: len(v) for w, v in widths.items()}))
        print('    lines affected: %s' % sorted(x for v in widths.values() for x in v)[:8])
        # the pipes inside math, which are the cause
        for ln, row in block:
            for a, b in math_spans(row):
                inner = row[a:b]
                if '|' in inner:
                    print('    line %d: %d unescaped pipe(s) inside math: %s'
                          % (ln, inner.count('|'), inner[:70]))
        print()
    if not problems:
        print('  none; every table has a consistent width')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
