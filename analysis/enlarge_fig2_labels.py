"""Enlarge Figure 2's labels, which is the only way to make its text match the other figures.

THE MEASUREMENT THAT PROMPTED THIS

Setting every figure to 151 mm wide did not make them agree, because a label's point size is absolute on the
canvas it was drawn on and the canvases are not the same width:

    Figure 1   88 mm canvas, 5.2 pt label, printed at 151 mm  ->  appears as  8.92 pt
    Figure 2  190 mm canvas, 5.2 pt label, printed at 151 mm  ->  appears as  4.13 pt
    Figure 3  140 mm canvas, 7.0 pt label, printed at 151 mm  ->  appears as  7.55 pt
    Figure 4   88 mm canvas, 7.0 pt label, printed at 151 mm  ->  appears as 12.01 pt
    Figure 5   88 mm canvas, 7.0 pt label, printed at 151 mm  ->  appears as 12.01 pt

Figure 2's text is a third the size of Figure 4's on the same page, and 4.13 pt is below the 7 pt that
journals require in figures. The width is not the problem and cannot be, since the figure is a 3.77 to 1
strip: at the text block's 165 mm its labels would still only reach 4.5 pt.

WHY THE CANVAS IS NOT SIMPLY NARROWED

Shrinking the canvas from 190 to 130 mm and keeping the label sizes would raise the effective size to 6.0 pt,
which is still short, and would compress the drawing itself, so the three panels would each fit in less space
than the text they carry.

Enlarging the labels is the direct fix. Every point size in the script is multiplied by 1.7, which takes the
ordinary labels from 5.2 to 8.8 pt and their printed appearance from 4.13 to about 7.0 pt. The layout guard
then decides whether the drawing still holds: it checks every string against the panel that contains it and
refuses to save a figure whose text no longer fits.
"""
import io
import os
import re
import subprocess
import sys

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(P, 'analysis', 'make_fig_failure_modes.py')

FACTOR = 1.7


def scale_fonts(s, factor):
    def repl(m):
        return 'fontsize=%s' % round(float(m.group(1)) * factor, 2)
    return re.sub(r'fontsize=([\d.]+)', repl, s)


def main():
    s = io.open(SCRIPT, encoding='utf-8').read()
    before = sorted({float(x) for x in re.findall(r'fontsize=([\d.]+)', s)})
    s2 = scale_fonts(s, FACTOR)
    after = sorted({float(x) for x in re.findall(r'fontsize=([\d.]+)', s2)})
    io.open(SCRIPT, 'w', encoding='utf-8', newline='\n').write(s2)
    print('font sizes %.2f -> %.2f' % (before[0] if before else 0, after[0] if after else 0))
    print('  before: %s' % before)
    print('  after : %s' % after)
    print()

    r = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    out = r.stdout or ''
    probs = [l.strip() for l in out.split('\n') if 'OVERLAP' in l or 'OUTSIDE' in l]
    saved = 'wrote' in out
    print('=== the layout guard verdict ===')
    print('  %s' % ('saved with no problems' if (saved and not probs) else 'REFUSED'))
    for l in probs[:8]:
        print('    %s' % l[:130])
    return 0 if (saved and not probs) else 1


if __name__ == '__main__':
    raise SystemExit(main())
