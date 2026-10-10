"""Measure Figure 1's panel C one column at a time, which the first attempt did not do.

WHY THE EARLIER MEASUREMENTS WERE MEANINGLESS

Panel C has two label-and-bar columns side by side, the clean group on the left and the attacked group on
the right. The crop used for measuring spanned both, so each row of the image contained ink from the left
column, a horizontal gap, then ink from the right column. Counting ink per image row therefore split a
single text line into several bands wherever the two columns did not overlap in x, and every one of those
splits was reported as a vertical gap of a tenth of a millimetre.

That is why four different bar heights produced the same "smallest gap" figures, 0.08 and 0.17 and 0.25
recurring across every candidate: they were the gaps BETWEEN the columns, which no change to the bars could
affect. A measurement that does not respond to the change being made is measuring the wrong thing.

So each column is cropped to its own x-range and its rows counted within that range alone.
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(P, 'analysis', 'make_fig_framework.py')
PNG = os.path.join(P, 'paper', 'figures', 'fig_framework_py.png')
PAGE_WIDTH_MM = 88.0

# panel C occupies x 0.014 to 0.988 of the figure; the R2 column starts at its own x0
COLUMNS = {
    'clean (left)': (0.60, 0.72),
    'attacked (right)': (0.72, 0.86),
}


def bands_for(a, mm, x0f, x1f, y0f=0.55, y1f=0.99, thresh=150):
    im_h, im_w = a.shape
    sub = a[int(im_h * y0f):int(im_h * y1f), int(im_w * x0f):int(im_w * x1f)]
    rows = (sub < thresh).sum(axis=1)
    out, start = [], None
    for i, v in enumerate(rows):
        if v > 0 and start is None:
            start = i
        elif v == 0 and start is not None:
            out.append((start, i))
            start = None
    if start is not None:
        out.append((start, len(rows)))
    return out


def report():
    im = Image.open(PNG).convert('L')
    a = np.array(im)
    mm = PAGE_WIDTH_MM / im.width
    print('  figure %dx%d px, %.0f mm wide, %.4f mm/px' % (im.width, im.height, PAGE_WIDTH_MM, mm))
    worst = 99.0
    for name, (x0f, x1f) in COLUMNS.items():
        b = bands_for(a, mm, x0f, x1f)
        gaps = [(b[k][0] - b[k - 1][1]) * mm for k in range(1, len(b))]
        print('    %-18s %d band(s), %d gap(s)' % (name, len(b), len(gaps)))
        for k, (s, e) in enumerate(b):
            g = ('%5.2f mm above' % gaps[k - 1]) if k else '             '
            print('        band %d rows %4d-%4d  %s' % (k + 1, s, e, g))
        if gaps:
            worst = min(worst, min(gaps))
    return worst


def main():
    print('=== current state, measured per column ===')
    worst = report()
    print()
    print('  smallest gap in either column: %.2f mm' % worst)
    print()
    if worst >= 0.55:
        print('  acceptable: nothing touches at print size')
    else:
        print('  below 0.55 mm, so glyphs from adjacent bands merge at print size')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
