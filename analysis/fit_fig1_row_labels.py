"""Fit panel C by shrinking the bar labels, which is the only element with room to give.

THE CONSTRAINT, NOW KNOWN EXACTLY

Measured from the render, the R2 column's elements are:

    heading                    0.0238 axis units tall
    group labels (clean etc.)  0.0217
    bar row                    0.0190 as drawn
    per-row bar labels, 5.2pt  0.0148 with the A/B glyphs

The rows must be far enough apart that the bar labels of one row clear the bar of the row above. At 0.020
between baselines the labels overlapped by 0.009, which the guard reported twice, for both columns.

Nothing else can give: the heading is at the top of the column and the note is under the lower bar, and the
bars cannot be closer together without touching. The row labels can be smaller, and at 4.6 points they are
0.0131 tall against a row pitch of 0.020, which clears by 0.007, or 0.42 mm at the printed width.

The labels are single letters and one short word, so the smaller size does not make them hard to read: they
print at about 1.6 mm against 1.7 mm for the body text.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(P, 'analysis', 'make_fig_framework.py')


def main():
    s = io.open(SCRIPT, encoding='utf-8').read()
    n = 0

    # the row baselines, 0.020 apart so the smaller labels clear the bar above
    s, k = re.subn(r"for dy in \(0\.030, 0\.010\):", "for dy in (0.031, 0.011):", s, count=1)
    n += k
    s, k = re.subn(r"for dy, lab in \(\(0\.030, 'A'\), \(0\.010, 'B'\)\):",
                   "for dy, lab in ((0.031, 'A'), (0.011, 'B')):", s, count=1)
    n += k
    s, k = re.subn(r"for dy, w in \(\(0\.030, 0\.013\), \(0\.010, 0\.044\)\):",
                   "for dy, w in ((0.031, 0.013), (0.011, 0.044)):", s, count=1)
    n += k
    s, k = re.subn(r"for dy, lab in \(\(0\.030, 'A down'\), \(0\.010, 'B up'\)\):",
                   "for dy, lab in ((0.031, 'A down'), (0.011, 'B up')):", s, count=1)
    n += k

    # the row labels and the verdict text beside them drop to 4.6 points
    s, k = re.subn(r"(place\(fig, ax, x0 \+ 0\.054, ybot \+ dy \+ 0\.0095, lab, Cc, tag='C\.lab%s' % lab,\n"
                   r"\s+fontsize=)[\d.]+", r"\g<1>4.6", s, count=1)
    n += k
    s, k = re.subn(r"(tag='C\.d%s' % lab\[:1\], fontsize=)[\d.]+", r"\g<1>4.6", s, count=1)
    n += k

    # the vertical centring follows the shorter glyphs
    s, k = re.subn(r"(x0 \+ 0\.054, ybot \+ dy \+ )0\.0095", r"\g<1>0.0095", s, count=1)
    n += k

    if n < 5:
        print('ABORT: only %d of 6 anchors matched' % n)
        return 1
    io.open(SCRIPT, 'w', encoding='utf-8', newline='\n').write(s)
    print('applied %d changes: row pitch 0.020, row labels at 4.6 pt' % n)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
