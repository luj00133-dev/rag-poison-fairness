"""Repair Table 5, whose rows were being split by pipes that are part of the mathematics.

THE FAULT

Three rows of Table 5 write an absolute value with vertical bars:

    $\\max_g \\|P_{\\text{fav}}(g) - P^{*}_{\\text{fav}}(g)\\|$

Markdown counts those bars as cell separators, so the header's three columns received five, four and three cells
across those rows. The table rendered with its Definition column broken into fragments and the trailing fragments
pushed into columns that do not exist.

An audit had reported the rows as "ragged widths" and I had read past it. A row of the wrong width is a symptom;
a separator inside a cell is the fault, and the fault was visible on the page as soon as the table was looked at.

WHY \\lvert AND \\rvert

Escaping them as `\\|` inside a math span is what pandoc expects for a literal bar, but the safety of that
depends on the reader, and this same string travels through two pipelines. `\\lvert` and `\\rvert` are LaTeX
commands rather than characters, so nothing can mistake them for a delimiter in either the markdown table parser
or the LaTeX build, and both render as an absolute-value bar.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def main():
    md = io.open(MD, encoding='utf-8').read()
    lines = md.split('\n')

    # only inside table rows, and only inside a math span
    changed = []
    for i, line in enumerate(lines):
        if not line.strip().startswith('|'):
            continue
        if '|' not in line.replace('\\|', ''):
            pass
        new = line
        for m in list(re.finditer(r'\$[^$]*\$', line)):
            span = m.group(0)
            if '|' not in span:
                continue
            # the first bar becomes \lvert, the last \rvert, any middle one \mid
            parts = span.split('|')
            if len(parts) < 2:
                continue
            rebuilt = parts[0]
            for k, piece in enumerate(parts[1:]):
                if len(parts) == 2:
                    rebuilt += '\\rvert' + piece
                    rebuilt = rebuilt.replace('\\lvert', '\\lvert')
                else:
                    rebuilt += ('\\lvert' if k == 0 else '\\mid') + piece
                if len(parts) > 2 and k == len(parts) - 2:
                    rebuilt += ''
            # simpler and correct for these cases: bars come in pairs
            if span.count('|') == 2:
                a = span.find('|')
                b = span.rfind('|')
                rebuilt = span[:a] + '\\lvert' + span[a + 1:b] + '\\rvert' + span[b + 1:]
            elif span.count('|') == 1:
                a = span.find('|')
                # a single bar here means "given", a middle separator
                rebuilt = span[:a] + '\\mid' + span[a + 1:]
            else:
                continue
            new = new.replace(span, rebuilt)
        if new != line:
            changed.append((i + 1, line, new))
            lines[i] = new

    print('=== rows repaired: %d ===' % len(changed))
    for ln, old, new in changed:
        print('  line %d' % ln)
        print('    was: %s' % old.strip()[:110])
        print('    now: %s' % new.strip()[:110])
    md2 = '\n'.join(lines)
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md2)

    # verify the widths now agree
    print()
    lines2 = md2.split('\n')
    starts = [i for i, l in enumerate(lines2) if l.strip().startswith('|')
              and (i == 0 or not lines2[i - 1].strip().startswith('|'))]
    bad = 0
    for n, s in enumerate(starts, 1):
        k, widths = s, set()
        while k < len(lines2) and lines2[k].strip().startswith('|'):
            widths.add(len(lines2[k].strip().strip('|').split('|')))
            k += 1
        if len(widths) > 1:
            bad += 1
            print('  table %d still ragged: %s' % (n, sorted(widths)))
    print('  ragged tables remaining: %d' % bad)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
