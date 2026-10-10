"""Measure the overlap in Figure 3's second panel, using the data and the axis limits.

The figure was regenerated with an audit that checks text against card borders, so text inside a panel is
not flagged. What can collide in a line chart is the LEGEND and the DATA, which is a different check: it
needs the y-value of each series and the y-extent the legend occupies.

The left panel is a bar chart of one series, so the risk is only there. The right panel plots four series
over five x positions, and its legend occupies the upper part of the axes. If any series sits inside that
band, the line crosses the legend.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(P, 'analysis', 'make_fig_responsiveness.py')


def main():
    if not os.path.exists(SCRIPT):
        print('figure script not found: %s' % SCRIPT)
        for f in sorted(os.listdir(os.path.join(P, 'analysis'))):
            if 'respons' in f.lower():
                print('  candidate: %s' % f)
        return 1

    s = io.open(SCRIPT, encoding='utf-8').read()
    print('=== the script, %d lines ===' % len(s.split('\n')))
    print()
    for m in re.finditer(r'.*(legend|ylim|set_ylim|axhline|plot\(|bar\(|label=|figsize|subplot|add_axes).*',
                         s):
        t = m.group(0).strip()
        if t and not t.startswith('#'):
            print('  %s' % t[:110])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
