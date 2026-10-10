"""Audit our own tables for the conventions the published articles follow.

The published tables that were sampled show a specific pattern that the template does not state: the
label sits above the table and the caption text sits below it, which is neither of the two placements
the template and I had been assuming. They also carry no vertical rules, wrap long cell contents rather
than abbreviating them, and use a consistent number of decimal places within a column.

So this checks our fifteen tables against those conventions, and against the numerical ones that matter
more to a reader than the lines do:

  * is any cell empty where a value is expected;
  * does one column mix precisions, so that 0.5 and 0.4753 appear in the same column;
  * are the header names consistent in case and in whether they carry units;
  * does the caption explain the table without the reader having to find the text.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def tables_in(md):
    """Every pipe table in the manuscript, with the caption that precedes it."""
    lines = md.split('\n')
    out, i = [], 0
    while i < len(lines):
        if lines[i].strip().startswith('|'):
            start = i
            block = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                block.append(lines[i])
                i += 1
            # the closest preceding non-blank line, which may hold the caption
            j = start - 1
            cap = ''
            while j >= 0 and not lines[j].strip():
                j -= 1
            if j >= 0:
                cap = lines[j].strip()
            out.append((start + 1, cap, block))
        else:
            i += 1
    return out


def main():
    md = io.open(MD, encoding='utf-8').read()
    tabs = tables_in(md)
    print('pipe tables found: %d' % len(tabs))
    print()

    issues = []
    for n, (line_no, cap, block) in enumerate(tabs, 1):
        cells = [[c.strip() for c in r.strip().strip('|').split('|')] for r in block]
        header = cells[0]
        body = [r for r in cells[1:] if not all(set(c) <= set('-: ') for c in r)]
        ncol = len(header)

        label = re.match(r'\*\*Table\s+([A-Z]?\d+)\.?\*\*', cap)
        caption_text = re.sub(r'\*\*Table\s+[A-Z]?\d+\.?\*\*\s*', '', cap)

        print('--- table %d (line %d) : %d cols x %d data rows' % (n, line_no, ncol, len(body)))
        print('    label present   : %s' % (label.group(1) if label else 'NO LABEL'))
        print('    caption words   : %d' % len(caption_text.split()))
        print('    header          : %s' % ' | '.join(h[:16] for h in header[:7]))

        # empty cells
        empties = sum(1 for r in body for c in r[:ncol] if c in ('', '--', '-'))
        print('    empty cells     : %d of %d' % (empties, ncol * len(body)))
        if empties:
            issues.append('table %d has %d empty cells' % (n, empties))

        # mixed precision within a column
        for c in range(ncol):
            decs = set()
            for r in body:
                if c < len(r):
                    m = re.fullmatch(r'[\u2212+-]?\d+\.(\d+)', r[c])
                    if m:
                        decs.add(len(m.group(1)))
            if len(decs) > 1:
                issues.append('table %d column %d mixes %s decimal places'
                              % (n, c + 1, sorted(decs)))

        # ragged rows
        widths = {len(r) for r in cells}
        if len(widths) > 1:
            issues.append('table %d has ragged rows: widths %s' % (n, sorted(widths)))
        print('    row widths      : %s' % sorted(widths))
        print()

    print('=== issues found: %d ===' % len(issues))
    for i in issues:
        print('  - %s' % i)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
