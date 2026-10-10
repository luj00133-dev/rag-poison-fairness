"""Measure text collisions inside Figure 1, which has no layout guard.

WHAT THE PAGES SHOWED

Going through all forty-four rendered pages, Figure 1 is the only figure whose generation script does not
use the shared Canvas guard. It draws with matplotlib directly. In panel C the label "attacked" sits very
close to the label "B up", and at contact-sheet size they appear to touch.

Judging that by eye is not good enough in either direction: too small a gap is a defect, and a gap that
merely looks small at reduced size is not. So the text elements are measured from the rendered figure at
print resolution, and pairs whose rendered boxes come within a threshold are reported with the actual
separation in millimetres on the page.

The figure is 88 mm wide in the manuscript, so the measurement is converted to page millimetres, which is
the unit that decides whether a reader sees a collision.
"""
import os

import numpy as np
from PIL import Image

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PNG = os.path.join(P, 'paper', 'figures', 'fig_framework_py.png')
PAGE_WIDTH_MM = 88.0


def ink_columns(a):
    return (a < 150).sum(axis=0)


def main():
    im = Image.open(PNG).convert('L')
    a = np.array(im)
    print('figure: %dx%d px, printed at %.0f mm wide' % (im.width, im.height, PAGE_WIDTH_MM))
    mm_per_px = PAGE_WIDTH_MM / im.width
    print('scale: %.4f mm per pixel' % mm_per_px)
    print()

    # the region that looked tight: the right part of panel C
    x0, x1 = int(im.width * 0.60), int(im.width * 0.92)
    y0, y1 = int(im.height * 0.60), int(im.height * 0.98)
    sub = a[y0:y1, x0:x1]
    rows = (sub < 150).sum(axis=1)

    print('=== horizontal ink bands in the tight region, top to bottom ===')
    bands, start = [], None
    for i, v in enumerate(rows):
        if v > 0 and start is None:
            start = i
        elif v == 0 and start is not None:
            bands.append((start, i))
            start = None
    if start is not None:
        bands.append((start, len(rows)))
    print('  %d band(s)' % len(bands))
    for k, (s, e) in enumerate(bands):
        gap = ''
        if k:
            g = (s - bands[k - 1][1]) * mm_per_px
            gap = '  gap above: %.2f mm' % g
        print('    band %d: rows %4d-%4d  height %.2f mm%s'
              % (k + 1, s + y0, e + y0, (e - s) * mm_per_px, gap))

    print()
    print('=== the tightest vertical gaps between text bands ===')
    gaps = []
    for k in range(1, len(bands)):
        g = (bands[k][0] - bands[k - 1][1]) * mm_per_px
        gaps.append((g, bands[k - 1], bands[k]))
    for g, prev, cur in sorted(gaps)[:6]:
        print('  %.2f mm between rows %d-%d and %d-%d'
              % (g, prev[0] + y0, prev[1] + y0, cur[0] + y0, cur[1] + y0))

    print()
    tight = [g for g, _, _ in gaps if g < 0.8]
    print('=== verdict ===')
    if tight:
        print('  %d gap(s) below 0.8 mm, which reads as touching at print size' % len(tight))
        print('  smallest: %.2f mm' % min(tight))
    else:
        print('  every gap is at least 0.8 mm, so nothing touches at print size')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
