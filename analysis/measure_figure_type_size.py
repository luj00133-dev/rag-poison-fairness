"""Measure the effective type size of each figure, which is what decides whether they agree.

WHY THIS RATHER THAN WIDTH

Making every figure 151 mm wide does not make them agree, because they were drawn on canvases of different
widths and their label sizes are absolute points on those canvases. A label of 5.2 pt on an 88 mm canvas that
prints at 151 mm appears at 5.2 x 151 / 88 = 8.9 pt. The same 5.2 pt label on the 190 mm canvas of Figure 2,
printed at the same 151 mm, appears at 4.1 pt. So Figure 2's text is less than half the size of Figure 1's on
the same page, which is the disagreement the user is describing.

This computes the effective size for every label in every figure, from the canvas width the figure was drawn
on and the width it is printed at, so the comparison is arithmetic rather than a matter of opinion.
"""
import io
import os
import re

from PIL import Image

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
FIGS = os.path.join(PAPER, 'figures')
MD = os.path.join(PAPER, 'manuscript_R1R2_v1.md')

# the canvas width each figure was drawn on, in millimetres, taken from its generation script
CANVAS_MM = {
    'fig_framework_py': 88.0,
    'fig_r1_inertness': 88.0,
    'fig_encoder_scale': 88.0,
    'fig_responsiveness': 140.0,
    'fig_failure_modes_py': 190.0,
    'fig_dose_response': 151.0,
}

# the label size each figure's script uses for its ordinary text
BASE_PT = {
    'fig_framework_py': 5.2,
    'fig_r1_inertness': 7.0,
    'fig_encoder_scale': 7.0,
    'fig_responsiveness': 7.0,
    'fig_failure_modes_py': 8.22,
    'fig_dose_response': 7.2,
}


def main():
    md = io.open(MD, encoding='utf-8').read()
    widths = {}
    for m in re.finditer(r'!\[(Figure (\d+))[^\]]*\]\(([^)]+)\)\{width=(\d+)mm\}', md):
        name = os.path.basename(m.group(3)).replace('.pdf', '').replace('.png', '')
        widths[m.group(2)] = (name, float(m.group(4)))

    print('=== effective type size in each figure, as printed ===')
    print('  %-10s %-24s %8s %8s %10s %10s' % ('figure', 'file', 'canvas', 'printed', 'label pt', 'appears as'))
    print('  ' + '-' * 76)
    rows = []
    for fig, (name, printed) in sorted(widths.items(), key=lambda x: int(x[0])):
        canvas = CANVAS_MM.get(name)
        base = BASE_PT.get(name)
        if canvas is None:
            print('  %-10s %-24s  canvas width unknown' % ('Figure ' + fig, name))
            continue
        eff = base * printed / canvas
        rows.append((int(fig), name, canvas, printed, base, eff))
        print('  %-10s %-24s %6.0f mm %6.0f mm %8.1f pt %8.2f pt'
              % ('Figure ' + fig, name, canvas, printed, base, eff))

    print()
    if rows:
        effs = [r[5] for r in rows]
        print('  smallest %.2f pt   largest %.2f pt   ratio %.2f' % (min(effs), max(effs),
                                                                     max(effs) / min(effs)))
        print()
        print('=== the disagreement ===')
        worst = min(rows, key=lambda r: r[5])
        best = max(rows, key=lambda r: r[5])
        print('  Figure %d prints its labels at %.2f pt; Figure %d at %.2f pt.'
              % (worst[0], worst[5], best[0], best[5]))
        print('  Body text is 10 pt, so the journal minimum for figure text of 7 pt is met by %d of %d.'
              % (sum(1 for e in effs if e >= 7.0), len(effs)))
        small = [r[0] for r in rows if r[5] < 7.0]
        if small:
            print('  Below 7 pt: %s' % ['Figure %d' % f for f in small])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
