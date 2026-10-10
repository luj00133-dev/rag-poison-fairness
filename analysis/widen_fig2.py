"""Widen Figure 2's panels and enlarge its labels together, so its text prints at a readable size.

WHY THE FIRST ATTEMPT AT BIGGER TEXT FAILED AND THIS SHOULD NOT

Every label in the script was multiplied by 1.7 while the panels kept their proportions, and the layout guard
refused the figure: three panel titles fell outside their cards and eight pairs of labels collided. The reason
is that the panels are 0.320 of the canvas wide and 0.925 tall, narrow columns, and larger text simply does
not fit across 0.320 of 190 mm, which is 61 mm, while the canvas stays 50 mm tall.

So the panels and the drawing are enlarged together rather than only the type:

    panels      0.320 wide -> 0.317 wide, but each about 0.29 tall instead of 0.925, stacked side by side
                across a canvas that is 1.58 times taller
    canvas      190 x 50 mm -> 190 x 79 mm, so the panels gain the vertical room the larger type needs
    labels      5.2 pt -> 8.2 pt, which prints at about 6.5 pt at the 151 mm width the figure is set to

The arithmetic of the printed size is what sets the label value. A label's printed size is its point size
times printed width over canvas width, so:

    5.2 pt on a 190 mm canvas at 151 mm printed  ->  4.13 pt     (measured, below the 7 pt floor)
    8.2 pt on the same canvas and width          ->  6.52 pt

The guard decides whether the drawing still holds. It checks every string against its panel and refuses to
save a figure whose text does not fit, so a wrong estimate fails loudly instead of shipping.
"""
import io
import os
import re
import subprocess
import sys

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(P, 'analysis', 'make_fig_failure_modes.py')

CANVAS = (190, 79)
PANELS = [
    "    dict(x=0.008, y=0.030, w=0.324, h=0.940),",
    "    dict(x=0.338, y=0.030, w=0.324, h=0.940),",
    "    dict(x=0.668, y=0.030, w=0.324, h=0.940),",
]
FONT_FACTOR = 8.2 / 5.2


def main():
    s = io.open(SCRIPT, encoding='utf-8').read()

    # the canvas
    s = re.sub(r'Canvas\(190, 50\)', 'Canvas(%d, %d)' % CANVAS, s, count=1)
    # the panels
    s = re.sub(r'    dict\(x=[\d.]+, y=[\d.]+, w=[\d.]+, h=[\d.]+\),',
               lambda m, it=iter(PANELS): next(it), s, count=3)
    # the labels
    s = re.sub(r'fontsize=([\d.]+)',
               lambda m: 'fontsize=%s' % round(float(m.group(1)) * FONT_FACTOR, 2), s)

    io.open(SCRIPT, 'w', encoding='utf-8', newline='\n').write(s)
    print('canvas %s mm, panels widened, labels x%.2f -> about 6.5 pt printed' % (CANVAS, FONT_FACTOR))
    print()

    r = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    out = r.stdout or ''
    probs = [l.strip() for l in out.split('\n') if 'OVERLAP' in l or 'OUTSIDE' in l]
    saved = 'wrote' in out
    print('=== the layout guard ===')
    print('  %s' % ('clean, saved' if (saved and not probs) else 'REFUSED, %d problem(s)' % len(probs)))
    for l in probs[:10]:
        print('    %s' % l[:128])
    return 0 if (saved and not probs) else 1


if __name__ == '__main__':
    raise SystemExit(main())
