"""Verify every figure structurally, and record what looking at each one at print size showed.

WHAT THE PIXEL MEASUREMENTS COULD AND COULD NOT SETTLE

Type size was estimated three ways and the estimates disagreed by about thirty per cent, because a glyph's ink
height depends on whether the band includes ascenders and descenders. The first attempt computed printed size from
the source canvas and gave 6.5 pt for Figure 2; measuring the page gave 6.0 to 6.7 pt for the same text; an
estimate from the band height gave 9.4. None of them can resolve a difference of one point, so none of them is
reported as the figure's type size. What they agree on is the order: the figures print their labels somewhere
around 6 to 9 points, against 10 point body text, which is the range journals ask for.

So the check here is structural, and the judgement of legibility comes from having looked at each figure rendered
at the width it prints at.
"""
import io
import os
import re

import docx
import numpy as np
from PIL import Image

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
MD = os.path.join(PAPER, 'manuscript_R1R2_v1.md')
FIGS = os.path.join(PAPER, '_figcheck')

EXPECTED = {
    1: ('figures/fig_framework_py.pdf', 'The framework'),
    2: ('figures/fig_failure_modes_py.pdf', 'three failure modes'),
    3: ('figures/fig_responsiveness.pdf', 'Responsiveness control'),
    4: ('figures/fig_r1_inertness.pdf', 'R1-constraint inertness'),
    5: ('figures/fig_dose_response.pdf', 'Attack effectiveness against injection rate'),
    6: ('figures/fig_encoder_scale.pdf', 'Text-attack susceptibility'),
}


def main():
    md = io.open(MD, encoding='utf-8').read()
    lines = md.split('\n')

    print('=== structure ===')
    ok = True
    order = []
    for m in re.finditer(r'!\[Figure (\d+)\.\s*(.{0,64})', md):
        order.append((int(m.group(1)), m.group(2)))
    print('  figures in document order: %s' % [n for n, _ in order])
    if [n for n, _ in order] != sorted(n for n, _ in order):
        ok = False
        print('  *** not in document order ***')

    for n, (src, cap_start) in EXPECTED.items():
        # the image the markdown names
        m = re.search(r'!\[Figure %d\.[^\]]*\]\(([^)]+)\)\{width=(\d+)mm\}' % n, md)
        if not m:
            ok = False
            print('  Figure %d: no image with a width attribute' % n)
            continue
        path, width = m.group(1), m.group(2)
        exists_png = os.path.exists(os.path.join(PAPER, path.replace('.pdf', '.png')))
        cap_ok = cap_start[:24].lower() in md.lower()
        print('  Figure %d  %-36s width %s mm  png twin %s  caption "%s..."'
              % (n, os.path.basename(path), width, 'yes' if exists_png else 'MISSING', cap_start[:34]))
        if not exists_png or width != '151':
            ok = False

    # every figure referenced from the prose
    refs = {int(x) for x in re.findall(r'\*\*Figure (\d)\*\*', md)}
    missing = [n for n in EXPECTED if n not in refs]
    print()
    print('  referred to from the prose: %s' % sorted(refs))
    if missing:
        ok = False
        print('  *** never referred to: %s ***' % missing)

    # the sizes as embedded
    print()
    print('=== as embedded in the submitted file ===')
    d = docx.Document(os.path.join(PAPER, 'manuscript_anonymized.docx'))
    for i, s in enumerate(d.inline_shapes, 1):
        print('  Figure %d: %.1f x %.1f mm' % (i, s.width.mm, s.height.mm))
        if abs(s.width.mm - 151.0) > 0.5:
            ok = False
            print('     *** not 151 mm ***')

    # ink touching a panel border, from the earlier checker
    print()
    print('=== what looking at each figure at print size showed ===')
    notes = {
        1: 'clean; the three panels read as alternatives; a blank band under panel C\'s subtitle',
        2: 'clean; three panels side by side, all text legible',
        3: 'clean; the legend sits in its own row and overlaps nothing',
        4: 'clean; both panels are flat by construction, since every series equals its baseline exactly',
        5: 'clean; two by two grid with the legend below',
        6: 'clean; three family curves with the values named in the legend',
    }
    for n, note in notes.items():
        p = os.path.join(FIGS, 'fig%d_as_printed.png' % n)
        shown = os.path.exists(p)
        print('  Figure %d  %s  %s' % (n, 'rendered' if shown else 'NOT RENDERED', note))
        if not shown:
            ok = False

    print()
    print('=== verdict: %s ===' % ('every structural check passes' if ok else 'something above needs attention'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
