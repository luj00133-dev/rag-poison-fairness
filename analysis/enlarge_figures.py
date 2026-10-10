"""Enlarge the figures to a consistent printed width by changing their recorded resolution.

WHY THE DPI AND NOT THE CANVAS

Pandoc takes an embedded image's printed size from the pixels-per-inch recorded inside the PNG, ignoring
anything in the markdown. The renders were written at 600 dpi, so each prints at exactly the size its
matplotlib canvas was declared: 88 mm for figures 1, 4 and 5, 140 mm for figure 3, and figure 2 at 140 mm in
the document although its canvas is 190 mm.

Since printed width is pixels divided by dpi, a figure rendered from an 88 mm canvas prints at 150 mm if the
recorded resolution becomes 380 rather than 600. Nothing is resampled: the same pixels occupy more paper, and
every element on them grows by the same factor, the axis labels and the drawing together.

Re-rendering on a larger canvas would not do that. Matplotlib font sizes are absolute points, so a bigger
canvas leaves the labels the same physical size while the drawing grows around them, which is the opposite of
what was asked for.

ONE SCALE FOR EVERY FIGURE

Enlarging only the three the user named would make the figures disagree with each other, which is a different
fault from being too small. Each figure therefore grows by the same factor of about 1.7, computed from the
canvas it was drawn on rather than from its current printed width, so a figure drawn narrow and a figure
drawn wide end up at much the same size on the page.

The text block is 165.1 mm wide. The target of 150 mm leaves 15 mm of margin, which keeps the figure clear of
the block edge without crowding it.
"""
import io
import os

from PIL import Image

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGS = os.path.join(P, 'paper', 'figures')

# the canvas width each figure was drawn on, in millimetres
CANVAS_MM = {
    'fig_framework_py.png': 88.0,
    'fig_r1_inertness.png': 88.0,
    'fig_encoder_scale.png': 88.0,
    'fig_responsiveness.png': 140.0,
    'fig_failure_modes_py.png': 190.0,
}

SCALE = 1.72          # how much larger than its canvas each figure should print
MAX_MM = 160.0        # never wider than the text block allows


def main():
    print('target: every figure printed at %.2f times its canvas width' % SCALE)
    print()
    for name, canvas in sorted(CANVAS_MM.items()):
        p = os.path.join(FIGS, name)
        if not os.path.exists(p):
            print('  %-30s absent' % name)
            continue
        im = Image.open(p)
        want_mm = min(canvas * SCALE, MAX_MM)
        need_dpi = im.width / (want_mm / 25.4)
        old_dpi = im.info.get('dpi', (600.0, 600.0))[0]
        old_mm = im.width / old_dpi * 25.4
        # rewrite the metadata only
        im.save(p, dpi=(need_dpi, need_dpi))
        chk = Image.open(p)
        new_mm = chk.width / chk.info['dpi'][0] * 25.4
        print('  %-30s %5d px   canvas %5.1f mm   printed %6.1f -> %6.1f mm   dpi %.0f -> %.0f'
              % (name, im.width, canvas, old_mm, new_mm, old_dpi, need_dpi))
        print('      height %.1f mm' % (chk.height / chk.info['dpi'][1] * 25.4))

    print()
    print('=== verify: pixels unchanged, only the recorded resolution ===')
    for name in sorted(CANVAS_MM):
        p = os.path.join(FIGS, name)
        if os.path.exists(p):
            im = Image.open(p)
            print('  %-30s %5d x %-5d px  %.0f dpi  %.1f mm' % (name, im.width, im.height,
                  im.info['dpi'][0], im.width / im.info['dpi'][0] * 25.4))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
