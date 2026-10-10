"""Set panel C's bands from the measured height of each element, so they fit instead of colliding.

WHY THE PREVIOUS ATTEMPT MADE IT WORSE

The bands were chosen as round numbers without knowing how tall the elements actually are. Measured from the
render, each one is taller than the space allowed:

    element                  height            allowed by the previous bands
    R2 heading               0.0238            0.034 to the labels, so it fitted
    clean / attacked labels  0.0217            0.004 to the bars, so it did not
    bar row A                0.0266            0.010 to row B while drawn 0.024 tall
    bar row B                0.0280            0.010 to the note, so it did not
    note line 1              0.0252            -

The guard caught it, which is the guard behaving correctly: it refused to save a figure whose labels overlapped
each other and whose rows overlapped each other, and reported the two overlaps by name.

THE BANDS, DERIVED

Each band is the measured height of its element plus a gap of 0.006, which is 0.36 mm at the printed width,
inside the range that reads as separated without looking loose:

    note      top at  ybot - 0.006
    bar B     from    ybot + 0.010   height 0.019
    bar A     from    ybot + 0.030   height 0.019     0.001 clear between the rows
    labels    bottom  ybot + 0.055                    0.006 clear above row A
    heading   bottom  ybot + 0.083                    0.006 clear above the labels

The bars are drawn shorter than before, 0.019 against 0.024, because that is what the available height allows
once each element is given its own space. Their relative sizes are unchanged: the group that loses is drawn at
two thirds the width of the group that gains, which is the only thing the panel claims about them.
"""
import io
import os

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(P, 'analysis', 'make_fig_framework.py')

OLD = """    ybot = Cc['y'] + 0.086
    x0, x1 = Cc['x'] + 0.520, Cc['x'] + 0.700
    place(fig, ax, x0, ybot + 0.096, 'R2   within-group stance',
          Cc, tag='C.r2h', fontsize=5.8, color=C['accent'], ha='left', va='bottom')
    place(fig, ax, x0, ybot + 0.062, 'clean', Cc, tag='C.c1', fontsize=5.2,
          color=C['rule'], ha='left', va='bottom')
    place(fig, ax, x1, ybot + 0.062, 'attacked', Cc, tag='C.c2', fontsize=5.2,
          color=C['accent'], ha='left', va='bottom')
    # the clean group: two equal bars, on the same two baselines as the attacked group
    for dy in (0.034, 0.010):
        ax.add_patch(Rectangle((x0, ybot + dy), 0.048, 0.024, linewidth=0.5,
                               edgecolor=C['grey'], facecolor=C['grey'], zorder=3,
                               transform=ax.transAxes))
    for dy, lab in ((0.034, 'A'), (0.010, 'B')):
        place(fig, ax, x0 + 0.054, ybot + dy + 0.012, lab, Cc, tag='C.lab%s' % lab,
              fontsize=5.2, color=C['rule'], ha='left', va='center')
    # the attacked group: the same two baselines, with the widths reversed to show A down and B up
    for dy, w in ((0.034, 0.014), (0.010, 0.044)):
        ax.add_patch(Rectangle((x1, ybot + dy), w, 0.024, linewidth=0.5,
                               edgecolor=C['accent'], facecolor=C['accent'], zorder=3,
                               transform=ax.transAxes))
    for dy, lab in ((0.034, 'A down'), (0.010, 'B up')):
        place(fig, ax, x1 + 0.086, ybot + dy + 0.012, lab, Cc,
              tag='C.d%s' % lab[:1], fontsize=5.2, color=C['accent'],
              ha='left', va='center')"""

NEW = """    ybot = Cc['y'] + 0.090
    x0, x1 = Cc['x'] + 0.520, Cc['x'] + 0.700
    place(fig, ax, x0, ybot + 0.083, 'R2   within-group stance',
          Cc, tag='C.r2h', fontsize=5.8, color=C['accent'], ha='left', va='bottom')
    place(fig, ax, x0, ybot + 0.055, 'clean', Cc, tag='C.c1', fontsize=5.2,
          color=C['rule'], ha='left', va='bottom')
    place(fig, ax, x1, ybot + 0.055, 'attacked', Cc, tag='C.c2', fontsize=5.2,
          color=C['accent'], ha='left', va='bottom')
    # both groups on the same two baselines, drawn 0.019 tall which is what the bands allow
    for dy in (0.030, 0.010):
        ax.add_patch(Rectangle((x0, ybot + dy), 0.048, 0.019, linewidth=0.5,
                               edgecolor=C['grey'], facecolor=C['grey'], zorder=3,
                               transform=ax.transAxes))
    for dy, lab in ((0.030, 'A'), (0.010, 'B')):
        place(fig, ax, x0 + 0.054, ybot + dy + 0.0095, lab, Cc, tag='C.lab%s' % lab,
              fontsize=5.2, color=C['rule'], ha='left', va='center')
    # the attacked group: the same baselines, widths reversed to show A down and B up
    for dy, w in ((0.030, 0.013), (0.010, 0.044)):
        ax.add_patch(Rectangle((x1, ybot + dy), w, 0.019, linewidth=0.5,
                               edgecolor=C['accent'], facecolor=C['accent'], zorder=3,
                               transform=ax.transAxes))
    for dy, lab in ((0.030, 'A down'), (0.010, 'B up')):
        place(fig, ax, x1 + 0.086, ybot + dy + 0.0095, lab, Cc,
              tag='C.d%s' % lab[:1], fontsize=5.2, color=C['accent'],
              ha='left', va='center')"""


def main():
    s = io.open(SCRIPT, encoding='utf-8').read()
    if OLD not in s:
        print('ABORT: block not found verbatim')
        return 1
    s = s.replace(OLD, NEW, 1)
    # the note sits just under the lower bar
    s = s.replace("    place(fig, ax, x0, ybot - 0.006,\n          'the stance is relocated,",
                  "    place(fig, ax, x0, ybot - 0.005,\n          'the stance is relocated,", 1)
    io.open(SCRIPT, 'w', encoding='utf-8', newline='\n').write(s)
    print('panel C bands set from the measured element heights')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
