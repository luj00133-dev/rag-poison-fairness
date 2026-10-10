"""Move Figure 3's legend out of the plotting area, because there is nowhere clear inside it.

WHY ENLARGING THE AXES DID NOT WORK

The first attempt raised the y-limit so the legend would sit above the series. Rendering it showed the
overlap had only moved: the purple line for R2 one-sidedness passes through the "R2 one-sidedness"
legend text.

The reason is geometric. In the second panel the series occupy both the top of the axes, from 0.285 to
0.475, and the bottom, from 0 to 0.106, and both bands span the full width of the x-axis. A legend placed
anywhere inside the axes therefore sits either on a line or in the narrow gap between the two bands,
which is only 0.18 units tall and cannot hold four entries. Enlarging the axes does not create clear
space; it creates empty space above the data, which reads as a chart with a third of its height unused.

WHAT IS DONE INSTEAD

The legend is lifted out of the axes to the top of the figure, laid out in a single row, and the figure
is made taller to hold it. Nothing overlaps because nothing shares space: the plot area contains only
data, and the legend occupies its own band above it. This also lets both panels keep their natural
y-limits, so the data fills the axes as it should.

A CONSEQUENCE WORTH STATING

The figure is taller than before, 48 mm becoming 62 mm, so it occupies more vertical space on the page.
That is the cost of a legend that can be read.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(P, 'analysis', 'make_figures.py')


def main():
    s = io.open(SCRIPT, encoding='utf-8').read()
    changed = 0

    # 1. a taller figure to hold a legend band above the axes
    old = "    fig, axes = plt.subplots(1, 2, figsize=(140 * MM, 48 * MM),\n" \
          "                             gridspec_kw={'width_ratios': [1, 1.15]})"
    new = ("    # Taller than before so a single-row legend fits above the axes. Putting the legend\n"
           "    # inside the second panel does not work: its series occupy both the top and the bottom\n"
           "    # of the axes across the full width, so a legend anywhere inside sits on a line.\n"
           "    fig, axes = plt.subplots(1, 2, figsize=(140 * MM, 64 * MM),\n"
           "                             gridspec_kw={'width_ratios': [1, 1.15]})")
    if old in s:
        s = s.replace(old, new, 1)
        changed += 1
        print('figure made taller')

    # 2. drop the in-axes legends and collect their handles
    old1 = "    ax.legend(loc='upper left', handlelength=1.4, borderpad=0.1)\n"
    new1 = "    h1, l1 = ax.get_legend_handles_labels()\n"
    if old1 in s:
        s = s.replace(old1, new1, 1)
        changed += 1
        print('panel 1 legend replaced by handle capture')

    old2 = ("    ax.legend(loc='upper left', handlelength=1.8, borderpad=0.1,\n"
            "              labelspacing=0.18, fontsize=5.6, frameon=False)\n")
    new2 = "    h2, l2 = ax.get_legend_handles_labels()\n"
    if old2 in s:
        s = s.replace(old2, new2, 1)
        changed += 1
        print('panel 2 legend replaced by handle capture')

    # 3. one figure-level legend above the axes, with both panels' entries
    old3 = ("    save(fig, 'fig_responsiveness', bottom=0.38, left=0.13,\n"
            "         right=0.98, top=0.96, wspace=0.30)")
    new3 = ("    # A single row above the axes, carrying both panels' entries, so neither panel has a\n"
            "    # legend inside it.\n"
            "    fig.legend(h1 + h2, l1 + l2, loc='lower center', ncol=5, frameon=False,\n"
            "               fontsize=5.8, handlelength=1.6, columnspacing=1.3,\n"
            "               handletextpad=0.5, bbox_to_anchor=(0.5, 0.985))\n"
            "    save(fig, 'fig_responsiveness', bottom=0.30, left=0.13,\n"
            "         right=0.98, top=0.86, wspace=0.30)")
    if old3 in s:
        s = s.replace(old3, new3, 1)
        changed += 1
        print('figure-level legend added')

    # 4. restore the natural y-limits now that the legend is outside
    for old_y, new_y, tag in (
            ("    ax.set_ylim(-0.10, 1.30)",
             "    ax.set_ylim(-0.10, 1.12)", 'panel 1'),
            ("    ax.set_ylim(-0.03, 0.72)",
             "    ax.set_ylim(-0.03, 0.55)", 'panel 2')):
        if old_y in s:
            s = s.replace(old_y, new_y, 1)
            changed += 1
            print('%s y-limit restored to the natural range' % tag)

    if changed == 0:
        print('ABORT: no anchors matched, nothing changed')
        return 1
    io.open(SCRIPT, 'w', encoding='utf-8', newline='\n').write(s)
    print('applied %d change(s)' % changed)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
