"""Work out how to enlarge the figures without blurring them.

HOW THE SIZE IS DECIDED

Pandoc sets an embedded image's physical size from the pixels per inch recorded in the PNG itself, not from
the markdown. The 600 dpi renders therefore print at exactly the size their matplotlib canvas was declared:
88 mm for the three narrow figures and 140 mm for the two wide ones.

WHAT THAT MEANS FOR ENLARGING

Changing the printed width therefore means changing the recorded resolution, because:

    printed width = pixels / dpi

A figure rendered at 600 dpi from an 88 mm canvas can be printed at 140 mm by recording 377 dpi instead. The
pixel data is untouched, so nothing is resampled and nothing blurs; the same pixels simply occupy more paper
and every element on them, text included, grows by the same factor. That is the opposite of stretching a
bitmap, which would interpolate new pixels.

The alternative, re-rendering each figure on a larger canvas, would also work but changes the relationship
between the figure's text and its drawing, because matplotlib font sizes are absolute points rather than
fractions of the canvas. Enlarging the canvas would leave the labels the same physical size while growing the
drawing around them.

THE LIMIT

The text block is 165.1 mm wide. The journal's own two-column layout suggests 140 mm for a double-column
figure, and a small margin below the full width is prudent because Word's own layout adds nothing but a
printer may. This reports the dpi each figure needs for a chosen width and checks the result fits.
"""
import os

import docx
from PIL import Image

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
FIGS = os.path.join(PAPER, 'figures')
MAN = os.path.join(PAPER, 'manuscript_R1R2_v1.docx')

# the figures the user named, and their current printed widths in the manuscript
TARGETS = {
    'fig_framework_py.png': 140.0,
    'fig_failure_modes_py.png': 150.0,
    'fig_r1_inertness.png': 140.0,
}


def main():
    d = docx.Document(MAN)
    sec = d.sections[0]
    from docx.shared import Emu
    usable = Emu(sec.page_width - sec.left_margin - sec.right_margin).mm
    print('text block: %.1f mm wide, %.1f mm tall' % (usable,
          Emu(sec.page_height - sec.top_margin - sec.bottom_margin).mm))
    print()
    print('=== what the manuscript embeds now ===')
    for i, s in enumerate(d.inline_shapes, 1):
        print('  figure %d: %6.1f x %6.1f mm' % (i, s.width.mm, s.height.mm))

    print()
    print('=== the files, and what each needs for the target width ===')
    for name, target_mm in TARGETS.items():
        p = os.path.join(FIGS, name)
        if not os.path.exists(p):
            print('  %-30s absent' % name)
            continue
        im = Image.open(p)
        dpi_x, dpi_y = im.info.get('dpi', (600.0, 600.0))
        cur_mm = im.width / dpi_x * 25.4
        need_dpi = im.width / (target_mm / 25.4)
        new_mm_h = im.height / need_dpi * 25.4
        print('  %-30s %5d x %-5d px' % (name, im.width, im.height))
        print('      now %.1f mm wide at %.0f dpi -> height %.1f mm' % (cur_mm, dpi_x, im.height / dpi_y * 25.4))
        print('      target %.1f mm needs %.0f dpi -> height %.1f mm   %s'
              % (target_mm, need_dpi, new_mm_h,
                 'fits the text block' if target_mm <= usable else 'TOO WIDE'))
    print()
    print('=== the two figures the user did not name ===')
    for name in ('fig_encoder_scale.png', 'fig_aggregate_vs_pergroup.png'):
        p = os.path.join(FIGS, name)
        if os.path.exists(p):
            im = Image.open(p)
            dpi_x = im.info.get('dpi', (600.0, 600.0))[0]
            print('  %-30s %.1f mm wide now (%d px at %.0f dpi)'
                  % (name, im.width / dpi_x * 25.4, im.width, dpi_x))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
