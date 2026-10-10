"""Audit every figure for text that touches or crosses a panel border.

THE DEFECT THIS LOOKS FOR

F1's caption in Figure 2 ran past its panel edge, and the guard missed it because matplotlib clips text at the
axes edge: a clipped box can never exceed the axes that clipped it, so the guard's test for "beyond the border"
can never fire. The tighter the clip, the more exactly the text appears to fit.

The fault is visible in the pixels, whatever the guard thinks. So every figure is examined directly: the ink is
found, the panel borders are found, and any text block that touches a border is reported. A block with margin on
both sides is fine; a block whose edge coincides with a border has been cut off there.

This is a case where the render is the authority and the guard is not, because the guard's measurement is
derived from the same clipping that causes the fault.
"""
import os

import numpy as np
from PIL import Image

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGS = os.path.join(P, 'paper', 'figures')

FIGURES = [
    'fig_framework_py.png',
    'fig_failure_modes_py.png',
    'fig_responsiveness.png',
    'fig_r1_inertness.png',
    'fig_dose_response.png',
    'fig_encoder_scale.png',
]

MIN_MARGIN_PX = 4


def blocks(cols, merge=25):
    """Ink runs along x, with runs closer than `merge` joined, since letters are separate runs."""
    runs, start = [], None
    for i, v in enumerate(cols):
        if v > 0 and start is None:
            start = i
        elif v == 0 and start is not None:
            runs.append((start, i))
            start = None
    if start is not None:
        runs.append((start, len(cols)))
    merged = []
    for s0, e0 in runs:
        if merged and s0 - merged[-1][1] < merge:
            merged[-1] = (merged[-1][0], e0)
        else:
            merged.append((s0, e0))
    return merged


def main():
    print('=== ink against the panel borders, figure by figure ===')
    print()
    for name in FIGURES:
        p = os.path.join(FIGS, name)
        if not os.path.exists(p):
            print('  %-28s absent' % name)
            continue
        a = np.array(Image.open(p).convert('L'))
        H, W = a.shape
        # a border is a vertical line present through most of the height
        colsum = (a < 100).sum(axis=0)
        borders = [i for i in range(1, W)
                   if colsum[i] > H * 0.45 and colsum[i - 1] <= H * 0.45]
        # ink rows: find text bands, then their x extents
        ink = (a < 150)
        rowsum = ink.sum(axis=1)
        bands, start = [], None
        for i, v in enumerate(rowsum):
            if v > 0 and start is None:
                start = i
            elif v == 0 and start is not None:
                bands.append((start, i))
                start = None
        if start is not None:
            bands.append((start, H))

        touching = []
        for y0, y1 in bands:
            if y1 - y0 < 6:
                continue
            for s0, e0 in blocks(ink[y0:y1, :].sum(axis=0)):
                if e0 - s0 < 10:
                    continue
                # is this block a border itself
                if any(abs(s0 - b) <= 3 for b in borders):
                    continue
                for b in borders:
                    if abs(e0 - b) <= 2 or abs(s0 - b) <= 2:
                        touching.append((y0, y1, s0, e0, b))
        print('  %-28s %4dx%-5d %2d border(s), %2d text band(s), %s'
              % (name, W, H, len(borders), len(bands),
                 'TOUCHES A BORDER: %d' % len(touching) if touching else 'clear'))
        for y0, y1, s0, e0, b in touching[:6]:
            print('        band y %4d-%4d  ink x %4d-%4d  border x %4d' % (y0, y1, s0, e0, b))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
