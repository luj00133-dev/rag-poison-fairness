"""Choose the legend's y position by measuring the rendered image, not by guessing.

THE PATTERN THIS AVOIDS

Three attempts at Figure 3's legend each moved the overlap rather than removing it, and each was checked
by looking at the result afterwards. The first two left the legend over a data line; the third cropped it
at the top edge, because the legend is anchored in figure coordinates and no margin check existed.

THE METHOD

The only reliable statement about whether ink is inside the canvas is a measurement of the canvas. So the
figure is rendered at a series of legend anchors, and for each one the top rows of the image are counted
for dark pixels. The first anchor whose top margin is clear is kept. The reference data is untouched; only
the legend's position changes.
"""
import io
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(P, 'analysis', 'make_figures.py')
PNG = os.path.join(P, 'paper', 'figures', 'fig_responsiveness.png')

CANDIDATES = [0.94, 0.90, 0.87, 0.84]
SAFE_ROWS = 12          # the number of clear rows required at the very top


def set_anchor(y):
    s = io.open(SCRIPT, encoding='utf-8').read()
    s = re.sub(r'bbox_to_anchor=\(0\.5, [\d.]+\)\)', 'bbox_to_anchor=(0.5, %s))' % y, s, count=1)
    io.open(SCRIPT, 'w', encoding='utf-8', newline='\n').write(s)


def render():
    r = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    return r.returncode == 0


def top_ink(png):
    """The row index of the first dark pixel, scanning from the top."""
    a = np.array(Image.open(png).convert('L'))
    rows = (a < 128).sum(axis=1)
    nz = np.nonzero(rows)[0]
    return int(nz[0]) if len(nz) else a.shape[0]


def main():
    print('choosing the legend anchor by measurement')
    print('  safe margin required at the top: %d rows' % SAFE_ROWS)
    print()
    for y in CANDIDATES:
        set_anchor(y)
        if not render():
            print('  anchor %.2f: render failed' % y)
            continue
        first = top_ink(PNG)
        ok = first >= SAFE_ROWS
        print('  anchor %.2f: first ink at row %-4d  %s' % (y, first, 'OK' if ok else 'still clipping'))
        if ok:
            print()
            print('  kept anchor %.2f' % y)
            return 0
    print()
    print('  none of the anchors cleared the top; the figure needs more headroom')
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
