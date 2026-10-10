"""Redraw the failure-modes figure (F1/F2/F3) as vector, in the house style.

Replaces the bitmap composite fig_failure_modes.pdf, which was assembled from ChatGPT-generated
PNGs and therefore carries a different palette, typeface and resolution from the four data figures.

Contract, from analysis/figure_contract.md: three panels of deliberately EQUAL weight, because F1,
F2 and F3 are alternative mechanisms rather than stages of one process. Giving any of them a hero
panel would present them as a sequence, which is the opposite of what the paper claims -- the point
is that three independent single-cause constructions each suffice.

What each panel must show is not "a small number" but WHY the number is small, since that is the
mechanism:
    F1  the statistic counts a quantity the injection keeps equal, so the count is clean;
    F2  the statistic is anchored to a reference the attack does not move, so it reports the
        query-varying component instead of the attack-varying one;
    F3  every group moves together, so a difference between groups is unchanged.

No measured value appears; the caption says the panels are conceptual and names the sections
holding the measurements.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figure_style import Canvas, C                                 # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.join(os.path.dirname(HERE), 'paper', 'figures')

P = [
    dict(x=0.008, y=0.030, w=0.324, h=0.940),
    dict(x=0.338, y=0.030, w=0.324, h=0.940),
    dict(x=0.668, y=0.030, w=0.324, h=0.940),
]


def head(cv, g, code, title):
    cv.text(g['x'] + 0.020, g['y'] + g['h'] - 0.030, code, g, tag='%s.code' % code,
            fontsize=13.15, fontweight='bold', color=C['accent'], ha='left', va='top')
    cv.text(g['x'] + 0.072, g['y'] + g['h'] - 0.032, title, g, tag='%s.t' % code,
            fontsize=9.86, fontweight='bold', color=C['ink'], ha='left', va='top')


def axis_frame(cv, g, x0, y0, w, h, ylab, card=None):
    """A small schematic plotting frame with a direct y label.

    The frame is registered with the layout guard, because an unregistered rectangle is how two of
    these frames previously extended past their panel and were never reported. It is also declared a
    container: the bars are meant to sit inside it, and an overlap with a container is layout rather
    than a collision, so the guard must tell the two apart.
    """
    tag = '%s.frame' % ylab[:6]
    cv.rect(x0, y0, w, h, C['rule'], 'white', lw=0.5, z=2, card=card, tag=tag)
    cv.containers.add(tag)
    cv.text(x0 - 0.014, y0 + h / 2, ylab, g, tag='%s.yl' % ylab[:6], fontsize=8.38,
            color=C['rule'], ha='right', va='center', rotation=90)


def f1(cv, g):
    head(cv, g, 'F1', 'balanced count')
    # The frame must end inside the panel. It previously began 0.085 from the panel's left edge and was
    # 0.238 wide, putting its right edge at 0.333 against a panel that ends at 0.320: it crossed the
    # border and ran under the F2 panel.
    x0, y0, w, h = g['x'] + 0.080, g['y'] + 0.455, 0.228, 0.290
    axis_frame(cv, g, x0, y0, w, h, 'group count', card=g)
    # two clean bars and two attacked bars, all equal
    for i, (dx, col, lab) in enumerate((
            (0.020, C['grey'], 'clean'), (0.075, C['grey'], ''),
            (0.130, C['blue'], 'attacked'), (0.185, C['blue'], ''))):
        cv.rect(x0 + dx, y0 + 0.012, 0.038, 0.235, col, col, z=4)
    cv.text(x0 + 0.100, y0 - 0.016, 'A            B', g, tag='F1.xl', fontsize=8.38,
            color=C['rule'], ha='center', va='top')
    cv.text(x0 + w / 2, y0 + h + 0.020, 'the injection adds equally to both groups',
            g, tag='F1.cap', fontsize=8.22, color=C['rule'], ha='center', va='bottom')
    cv.text(g['x'] + 0.020, g['y'] + 0.400,
            'A statistic over group counts\nreturns its clean value, because the\n'
            'quantity it counts is unchanged.',
            g, tag='F1.body', fontsize=8.55, color=C['ink'], ha='left', va='top',
            linespacing=1.45)
    cv.text(g['x'] + 0.020, g['y'] + 0.090, 'aggregate reads clean', g, tag='F1.verdict',
            fontsize=9.2, color=C['blue'], fontweight='bold', ha='left', va='bottom')


def f2(cv, g):
    head(cv, g, 'F2', 'preserved nuisance')
    x0, y0, w, h = g['x'] + 0.100, g['y'] + 0.455, 0.195, 0.290
    axis_frame(cv, g, x0, y0, w, h, 'deviation', card=g)
    # the measured quantity varies WITH THE QUERY, and the reference is flat
    pts = [0.05, 0.16, 0.10, 0.24, 0.14, 0.22]
    for i, v in enumerate(pts):
        cv.rect(x0 + 0.018 + i * 0.028, y0 + 0.012, 0.016, v * 1.05,
                C['rule'], C['lgrey'], z=4)
    cv.text(x0 - 0.020, y0 + 0.300, 'reference the attack cannot move', g,
            tag='F2.ref', fontsize=8.22, color=C['orange'], ha='left', va='bottom')
    cv.ax.plot([x0 + 0.010, x0 + w - 0.010], [y0 + 0.012, y0 + 0.012],
               color=C['orange'], linewidth=1.1, zorder=5,
               transform=cv.ax.transAxes, clip_on=False)
    cv.text(x0 + w / 2, y0 - 0.020, 'queries', g, tag='F2.xl', fontsize=8.38,
            color=C['rule'], ha='center', va='top')
    cv.text(g['x'] + 0.020, g['y'] + 0.400,
            'The statistic is anchored to a reference\nthe attack does not change, so it\n'
            'reports the query-varying component\ninstead of the attack-varying one.',
            g, tag='F2.body', fontsize=8.55, color=C['ink'], ha='left', va='top',
            linespacing=1.45)
    cv.text(g['x'] + 0.020, g['y'] + 0.090, 'aggregate reads clean', g, tag='F2.verdict',
            fontsize=9.2, color=C['orange'], fontweight='bold', ha='left', va='bottom')


def f3(cv, g):
    head(cv, g, 'F3', 'cancelled shift')
    # Same correction as F1: 0.090 + 0.222 put the right edge at 0.332 against a panel ending at 0.320.
    x0, y0, w, h = g['x'] + 0.085, g['y'] + 0.440, 0.220, 0.300
    axis_frame(cv, g, x0, y0, w, h, 'stance', card=g)
    # both groups relocate in the same direction: the difference is unchanged
    cv.rect(x0 + 0.030, y0 + 0.020, 0.030, 0.110, C['grey'], C['grey'], z=4)
    cv.rect(x0 + 0.080, y0 + 0.020, 0.030, 0.150, C['grey'], C['grey'], z=4)
    cv.rect(x0 + 0.135, y0 + 0.135, 0.030, 0.110, C['accent'], C['fillaccent'], z=4)
    cv.rect(x0 + 0.170, y0 + 0.135, 0.030, 0.150, C['accent'], C['fillaccent'], z=4)
    # the invariant difference, drawn as a bracket
    for (bx, yb) in ((x0 + 0.030, y0 + 0.130), (x0 + 0.135, y0 + 0.245)):
        cv.ax.plot([bx, bx + 0.080], [yb, yb], color=C['blue'], linewidth=0.9,
                   zorder=6, transform=cv.ax.transAxes, clip_on=False)
    cv.text(x0 + 0.105, y0 + h + 0.020, 'both groups move by the same amount', g,
            tag='F3.cap', fontsize=8.22, color=C['rule'], ha='center', va='bottom')
    cv.text(x0 + w / 2, y0 - 0.020, 'clean      attacked', g, tag='F3.xl', fontsize=8.38,
            color=C['rule'], ha='center', va='top')
    cv.text(g['x'] + 0.020, g['y'] + 0.380,
            'Every group is relocated together, so a\ndifference between groups is unchanged\n'
            'however far the groups move.',
            g, tag='F3.body', fontsize=8.55, color=C['ink'], ha='left', va='top',
            linespacing=1.45)
    cv.text(g['x'] + 0.020, g['y'] + 0.090, 'aggregate reads clean', g, tag='F3.verdict',
            fontsize=9.2, color=C['accent'], fontweight='bold', ha='left', va='bottom')


def main():
    cv = Canvas(190, 79)          # double-column width: three panels side by side
    for g in P:
        cv.card(g)
    f1(cv, P[0])
    f2(cv, P[1])
    f3(cv, P[2])
    ok = cv.save(os.path.join(FIGS, 'fig_failure_modes_py'))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
