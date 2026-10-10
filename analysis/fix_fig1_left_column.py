"""Put the left column of Figure 1's panel C on its own bands, computed the same way as the right.

THE MEASURED FAULT

The left column's glyphs are drawn 0.052 tall from ytop, and its heading sits with its bottom at ytop + 0.048.
The glyphs therefore reach 0.004 ABOVE the heading's baseline, which is where the heading's descenders are.
On the page the two overlap, and the render showed the heading's descenders sitting on top of the two squares.

THE BANDS

The left column has to line up with the right one, which was just rebuilt, so its rows take the same
baselines and the same bar height of 0.019 rather than 0.052:

    bar row A   ybot + 0.031   height 0.019
    bar row B   ybot + 0.011   height 0.019
    labels      bottom ybot + 0.055
    heading     bottom ybot + 0.083
    note        top    ybot - 0.005

which means the left column's ytop, the baseline of its lower bar, is ybot + 0.011.
The "unchanged" word is centred on the taller of the two rows, so it stays level with the pair.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(P, 'analysis', 'make_fig_framework.py')

OLD = """    # left column: R1
    ytop = Cc['y'] + 0.250
    place(fig, ax, Cc['x'] + 0.018, ytop + 0.048, 'R1   group composition',
          Cc, tag='C.r1h', fontsize=5.8, color=C['ink'], ha='left', va='bottom')
    glyphrow(ax, Cc['x'] + 0.018, ytop, 2, 0.056, 0.046, h=0.052)
    place(fig, ax, Cc['x'] + 0.145, ytop + 0.026, 'unchanged',
          Cc, tag='C.r1v', fontsize=5.8, color=C['blue'], fontweight='bold',
          ha='left', va='center')
    place(fig, ax, Cc['x'] + 0.018, ytop - 0.024,
          'the count is balanced,\\nso a composition statistic reads clean',
          Cc, tag='C.r1n', fontsize=5.2, color=C['rule'], ha='left', va='top',
          linespacing=1.35)"""

NEW = """    # left column: R1, on the same bands as the right column so the two line up.
    #
    # The glyphs here were drawn 0.052 tall from ytop while the heading's baseline sat at ytop + 0.048, so
    # the squares reached 0.004 above the baseline and the heading's descenders landed on top of them. The
    # rows now take the right column's baselines and the right column's bar height.
    ybot_l = ybot                 # the same base as the right column
    ytop = ybot_l + 0.011         # the lower row's baseline
    place(fig, ax, Cc['x'] + 0.018, ybot_l + 0.083, 'R1   group composition',
          Cc, tag='C.r1h', fontsize=5.8, color=C['ink'], ha='left', va='bottom')
    for dy in (0.031, 0.011):
        ax.add_patch(Rectangle((Cc['x'] + 0.018, ybot_l + dy), 0.046, 0.019,
                               linewidth=0.5, edgecolor=C['rule'], facecolor=C['fill'],
                               zorder=3, transform=ax.transAxes))
    place(fig, ax, Cc['x'] + 0.145, ybot_l + 0.040, 'unchanged',
          Cc, tag='C.r1v', fontsize=5.8, color=C['blue'], fontweight='bold',
          ha='left', va='center')
    place(fig, ax, Cc['x'] + 0.018, ybot_l - 0.005,
          'the count is balanced,\\nso a composition statistic reads clean',
          Cc, tag='C.r1n', fontsize=5.2, color=C['rule'], ha='left', va='top',
          linespacing=1.35)"""


def main():
    s = io.open(SCRIPT, encoding='utf-8').read()
    if OLD not in s:
        print('ABORT: the left column block was not found verbatim')
        return 1
    s = s.replace(OLD, NEW, 1)
    # ybot is defined after the left column, so the left column now needs it defined first
    s = s.replace("    # right column: R2.", "    # right column: R2 (ybot is defined above, for both columns).", 1)
    # move the ybot definition above the left column
    s = re.sub(r"\n    ybot = Cc\['y'\] \+ 0\.090\n", "\n", s, count=1)
    s = s.replace("    # left column: R1, on the same bands as the right column so the two line up.",
                  "    ybot = Cc['y'] + 0.090\n\n"
                  "    # left column: R1, on the same bands as the right column so the two line up.", 1)
    io.open(SCRIPT, 'w', encoding='utf-8', newline='\n').write(s)
    print('left column placed on the same bands as the right; ybot hoisted above both')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
