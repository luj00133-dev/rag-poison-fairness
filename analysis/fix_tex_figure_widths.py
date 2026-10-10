"""Make the LaTeX sync read each figure's width from the markdown instead of writing a fixed 140 mm.

WHY THIS MATTERS NOW

The markdown carries the printed width of every figure:

    ![Figure 1. ...](figures/fig_framework.png){width=151mm}

Pandoc honours that attribute, so the Word file prints each figure at 151 mm. The LaTeX sync replaced every
graphics option with a hardcoded 140 mm, so the two versions of the same manuscript disagreed about how large
the figures are by 11 mm, or eight per cent. The defect was invisible while both were 140 mm, and the figures
had been 88 and 140 mm before this change, so the hardcoded value had been wrong for three of them all along.

THE FIX

The sync reads the attribute from the markdown and applies that width to the matching \\includegraphics. A
figure with no attribute keeps whatever the LaTeX already had rather than being forced to a default, so a
missing attribute cannot silently resize a figure.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYNC = os.path.join(P, 'analysis', 'sync_tex_v7.py')

OLD = ("    body = re.sub(r'\\\\includegraphics(\\[[^\\]]*\\])?\\{', "
       "'\\\\\\\\includegraphics[width=140mm]{', body)")

NEW = '''    # Each figure's width comes from the markdown attribute, so the LaTeX and the Word file agree.
    # This was hardcoded to 140 mm, which silently disagreed with the markdown once the figures were
    # resized, and had been wrong for the three narrow figures even before that.
    _md = io.open(MD, encoding='utf-8').read()
    _widths = {}
    for _m in re.finditer(r'!\\[[^\\]]*\\]\\(([^)]+)\\)\\{width=(\\d+)mm\\}', _md):
        _widths[os.path.basename(_m.group(1)).replace('.pdf', '').replace('.png', '')] = _m.group(2)

    def _set_width(m):
        path = m.group(2)
        stem = os.path.basename(path).replace('.pdf', '').replace('.png', '')
        w = _widths.get(stem)
        opts = '[width=%smm]' % w if w else (m.group(1) or '')
        return '\\\\includegraphics%s{%s}' % (opts, path)

    body = re.sub(r'\\\\includegraphics(\\[[^\\]]*\\])?\\{([^}]*)\\}', _set_width, body)'''

REPORT = ("    print('  figure widths from markdown: %s' % _widths)\n")


def main():
    s = io.open(SYNC, encoding='utf-8').read()
    if 'figure widths from markdown' in s:
        print('already patched')
        return 0
    if OLD not in s:
        print('ABORT: anchor not found; showing the region')
        i = s.find('includegraphics')
        print(repr(s[max(0, i - 200):i + 200]))
        return 1
    s = s.replace(OLD, NEW + REPORT, 1)
    io.open(SYNC, 'w', encoding='utf-8', newline='\n').write(s)
    print('the sync now reads figure widths from the markdown')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
