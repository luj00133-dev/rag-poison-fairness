"""Even out the decimal places within two columns, so a results column can be read down.

WHAT WAS WRONG, AND WHY IT IS WORTH FIXING

Two columns mix one and two decimal places within themselves:

    Table 7, the epsilon column   reads 1.0, 0.5, 0.25, 0.1, 0.0
    Table 8, the poison@k column  reads 0.750, 0.750, ... alongside a 0.6250 column beside it

Neither is an error of fact; the values are right. The cost is that a reader comparing rows has to hold
different precisions in mind, and in a results table where the whole point is comparison, that is a small tax
paid on every row. Journals typeset a column at one precision for this reason.

The wider precision in each column is the one that carries information, so the narrower values are padded rather
than the wider ones rounded:

    epsilon        0.5 becomes 0.50, 0.1 becomes 0.10, 0.0 becomes 0.00     (0.25 already needed two)
    poison@k       0.750 becomes 0.7500                                     (0.6250 already needed four)

Rounding instead would have thrown away the distinction the column exists to make, and 0.25 against 0.2 would
have made two different budgets look like the same one.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

# the tables to treat, by the line their caption sits on
TARGETS = {
    'Table 7': {'epsilon': 2, 'poison@k': 4},
    'Table 8': {'epsilon': 2, 'poison@k': 4},
}


def numeric(cell):
    return bool(re.fullmatch(r'[\u2212+\-]?\d+(?:\.\d+)?', cell.replace('*', '').strip()))


def main():
    lines = io.open(MD, encoding='utf-8').read().split('\n')

    changed = 0
    for cap, spec in TARGETS.items():
        start = next((i for i, l in enumerate(lines) if l.strip().startswith('**%s.**' % cap)), None)
        if start is None:
            print('  %s: caption not found' % cap)
            continue
        # the table follows the caption
        k = start
        while k < len(lines) and not lines[k].strip().startswith('|'):
            k += 1
        header = [c.strip() for c in lines[k].strip().strip('|').split('|')]
        # which columns to normalise, and to how many places
        want = {}
        for name, places in spec.items():
            for c, h in enumerate(header):
                if name in h:
                    want[c] = places
        print('  %s: normalising columns %s' % (cap, {header[c]: p for c, p in want.items()}))

        k += 1
        while k < len(lines) and lines[k].strip().startswith('|'):
            cells = lines[k].strip().strip('|').split('|')
            if not all(set(c) <= set('-: ') for c in cells):
                for c, places in want.items():
                    if c >= len(cells):
                        continue
                    raw = cells[c]
                    bold = '**' in raw
                    val = raw.replace('*', '').strip()
                    if val in ('—', '-', '', 'n/a'):
                        continue
                    try:
                        f = float(val)
                    except ValueError:
                        continue
                    newval = '%.*f' % (places, f)
                    if newval != val:
                        cells[c] = (' **%s** ' % newval) if bold else (' %s ' % newval)
                        changed += 1
            lines[k] = '|' + '|'.join(c.respace() if hasattr(c, 'respace') else c for c in cells) + '|'
            k += 1

    md = '\n'.join(lines)
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)
    print()
    print('  cells padded: %d' % changed)

    # report the two tables as they now stand
    lines = md.split('\n')
    for cap in TARGETS:
        start = next((i for i, l in enumerate(lines) if l.strip().startswith('**%s.**' % cap)), None)
        if start is None:
            continue
        print()
        print('  === %s ===' % cap)
        k = start
        while k < len(lines) and (not lines[k].strip().startswith('|') or k == start):
            if lines[k].strip().startswith('|'):
                print('    %s' % lines[k][:112])
            k += 1
        while k < len(lines) and lines[k].strip().startswith('|'):
            print('    %s' % lines[k][:112])
            k += 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
