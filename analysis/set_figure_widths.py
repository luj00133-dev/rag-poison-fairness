"""Enlarge the figures by setting their printed width where it is actually decided.

TWO MISTAKES IN THE FIRST ATTEMPT

The first was assuming the printed size came from the PNG's recorded resolution. It does not: every figure
carries an explicit width attribute in the markdown,

    ![Figure 1. ...](figures/fig_framework.png){width=88mm}

and pandoc honours that over anything in the image. Changing the dpi therefore did nothing to the document,
and an isolated pandoc test appeared to confirm the dpi theory only because the test markdown had no width
attribute. The evidence that settled it was the built document still reporting 88.0 mm after the pixels had
been re-tagged, which is a direct contradiction of the theory rather than a suggestive one.

The second was reading the sizes back before the rebuild had happened. The output was from the previous
document, so it showed the old widths and looked like confirmation of the first mistake.

WHAT IS DONE

The dpi is restored to 600, so the files are as they were rendered, and the width attributes are set to the
size that was actually wanted. One width for every figure, because the complaint was that some figures are
smaller than others as much as that they are small: at 88 mm for three of them and 140 mm for two, they
disagreed with each other on the page.

151 mm of the 165.1 mm text block leaves 14 mm of margin, enough that the figure reads as its own object
rather than as full-bleed, and close to the journal's own double-column width of about 140 mm.
"""
import io
import os
import re

from PIL import Image

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
MD = os.path.join(PAPER, 'manuscript_R1R2_v1.md')
FIGS = os.path.join(PAPER, 'figures')

WIDTH_MM = 151.0
RESTORE_DPI = 600.0


def main():
    # 1. put the resolution back where it was rendered
    n = 0
    for f in sorted(os.listdir(FIGS)):
        if not f.endswith('.png') or f.startswith('_'):
            continue
        p = os.path.join(FIGS, f)
        im = Image.open(p)
        cur = im.info.get('dpi', (0, 0))[0]
        if abs(cur - RESTORE_DPI) > 1:
            im.save(p, dpi=(RESTORE_DPI, RESTORE_DPI))
            n += 1
    print('restored %d figure(s) to %.0f dpi' % (n, RESTORE_DPI))

    # 2. set every figure's width attribute to one value
    md = io.open(MD, encoding='utf-8').read()
    before = re.findall(r'!\[[^\]]*\]\([^)]*\)\{width=(\d+)mm\}', md)
    md2 = re.sub(r'(!\[[^\]]*\]\([^)]*\))\{width=\d+mm\}', r'\g<1>{width=%.0fmm}' % WIDTH_MM, md)
    after = re.findall(r'!\[[^\]]*\]\([^)]*\)\{width=(\d+)mm\}', md2)
    if len(after) != len(before):
        print('ABORT: found %d widths before and %d after' % (len(before), len(after)))
        return 1
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md2)
    print('figure widths: %s -> %s mm' % (before, after))

    # 3. report the heights this produces, from the pixel data
    print()
    print('=== printed sizes at %d mm wide ===' % WIDTH_MM)
    for m in re.finditer(r'!\[(Figure \d+)[^\]]*\]\(([^)]+)\)\{width=\d+mm\}', md2):
        label = m.group(1)
        name = os.path.basename(m.group(2)).replace('.pdf', '.png')
        p = os.path.join(FIGS, name)
        if os.path.exists(p):
            im = Image.open(p)
            h = WIDTH_MM * im.height / im.width
            print('  %-10s %-28s %6.1f x %6.1f mm' % (label, name, WIDTH_MM, h))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
