"""Measure the printed type size in every figure from the rendered page, not from the sources.

WHY THE MEASUREMENT HAS TO COME FROM THE PAGE

An earlier attempt computed the printed size as the label's point size on its canvas times the printed width over
the canvas width. That gave 6.5 points for Figure 2's labels and 12 for Figure 4's, which is a ratio of nearly two
within one paper, and it was used to justify rebuilding Figure 2.

Measuring from the rendered manuscript gives a very different picture, because a figure's printed height is set by
its aspect ratio and not by its canvas: a figure drawn 3.77 to 1 prints as a thin strip, and everything in it,
text included, is scaled by the width alone. So the honest measurement is the cap height of a lower-case letter as
it appears in the page image, converted to points.

The page was rendered at 88 dpi, so 88 pixels span 25.4 mm.
"""
import os

import numpy as np
from PIL import Image

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREVIEW = os.path.join(P, 'paper', '_preview')
FIGS = os.path.join(P, 'paper', '_figcheck')

DPI = 88.0                      # the resolution the page images were rendered at
PT_PER_PX = 72.0 / DPI
BODY_PT = 10.0


def text_height(im, x0f, x1f, y0f, y1f):
    """The height in pixels of the horizontal ink bands inside a region."""
    a = np.array(im.convert('L'))
    H, W = a.shape
    sub = (a[int(H * y0f):int(H * y1f), int(W * x0f):int(W * x1f)] < 150)
    rows = sub.sum(axis=1)
    bands, start = [], None
    for i, v in enumerate(rows):
        if v > 0 and start is None:
            start = i
        elif v == 0 and start is not None:
            bands.append(i - start)
            start = None
    if start is not None:
        bands.append(len(rows) - start)
    return bands


def main():
    print('=== printed type in the manuscript, measured from the page ===')
    print('  the page was rendered at %.0f dpi, so one pixel is %.3f pt' % (DPI, PT_PER_PX))
    print('  body text in the same pages renders at about 10 pt for comparison')
    print()

    # the manuscript pages carrying the figures
    for n, label in ((15, 'Figure 1'), (16, 'Figure 2'), (18, 'Figure 3'),
                     (23, 'Figure 4'), (26, 'Figure 5'), (30, 'Figure 6')):
        p = os.path.join(PREVIEW, 'p-%02d.png' % n)
        if not os.path.exists(p):
            print('  %-10s page image absent' % label)
            continue
        im = Image.open(p)
        # the whole page below the top margin, so the figure is inside the region
        bands = text_height(im, 0.0, 1.0, 0.10, 0.95)
        # a lower-case x-height band is a few pixels; the taller bands are headings
        body_like = [b for b in bands if 8 <= b <= 22]
        if not body_like:
            print('  %-10s no text bands found' % label)
            continue
        # the most common small band is the body text; the figure's own text is harder to isolate
        from collections import Counter
        common = Counter(bands).most_common(4)
        print('  %-10s band heights in px: %s  ->  the 10 pt body is a %.0f px band'
              % (label, [b for b, _ in common], round(BODY_PT / PT_PER_PX)))

    print()
    print('=== the figures as rendered at their printed size ===')
    for i in range(1, 7):
        p = os.path.join(FIGS, 'fig%d_as_printed.png' % i)
        if not os.path.exists(p):
            continue
        im = Image.open(p)
        bands = text_height(im, 0.0, 1.0, 0.0, 1.0)
        body_like = sorted(b for b in bands if 6 <= b <= 60)
        if not body_like:
            continue
        import statistics
        med = statistics.median(body_like)
        # an all-capitals or mixed-case band is roughly 1.4 times a lower-case x-height
        pt = med * PT_PER_PX / 1.4
        print('  Figure %d  median text band %4.0f px  ->  about %4.1f pt of lowercase height'
              % (i, med, pt))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
