"""Make Figure 2's panel captions fit their panels, and check it by looking rather than by formula.

WHAT IS ESTABLISHED

F1's caption, "the injection adds equally to both groups", is one line centred over the plot frame. Its
measured right edge lands exactly on the panel's right edge, 0.332, and the guard accepts that because it only
reports text that EXCEEDS the edge.

Landing exactly on the edge is the problem. A centred single-line string whose measured extent terminates
precisely at a boundary has been cut off there, not drawn to there, and the user reports seeing exactly that on
page 16. The cause is that this style draws panel text with `clip_on` at its default, so the axes crop the text
box, and a cropped box can never exceed the axes that cropped it. The guard therefore cannot see this fault:
the more the text overflows, the more exactly it appears to fit.

The same mechanism made the font search behave inconsistently, with a 1.12 increase refused while 1.06 passed.

WHAT THIS DOES

The two single-line captions that are long relative to their panel are shortened to wording that carries the same
meaning, so they fit with margin instead of relying on a clip. Multi-line body text is left alone: it is laid out
by lines and therefore does not run into the panel edge, and a formula-based estimate flagged it only because a
character-count formula cannot see line breaks.

Then the figure is rendered and the caption band is examined directly, because the guard is not evidence here.
"""
import io
import os
import re
import subprocess
import sys

from PIL import Image

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(P, 'analysis', 'make_fig_failure_modes.py')
PNG = os.path.join(P, 'paper', 'figures', 'fig_failure_modes_py.png')

# shorter wording, same meaning, so the line fits with margin rather than being clipped
REPLACEMENTS = [
    ("'the injection adds equally to both groups'",
     "'the injection adds equally to both'"),
    ("'both groups move by the same amount'",
     "'both groups move equally'"),
    ("'reference the attack cannot move'",
     "'the reference does not move'"),
]


def render():
    r = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    out = r.stdout or ''
    return ('wrote' in out), [l.strip() for l in out.split('\n') if 'OVERLAP' in l or 'OUTSIDE' in l]


def caption_ink():
    """The x extent of ink in the caption band, against the panel borders."""
    a = __import__('numpy').array(Image.open(PNG).convert('L'))
    H, W = a.shape
    # borders: vertical lines present through most of the figure height
    colsum = (a < 100).sum(axis=0)
    borders = [i for i in range(1, W)
               if colsum[i] > H * 0.55 and colsum[i - 1] <= H * 0.55]
    band = a[int(H * 0.09):int(H * 0.17), :]
    cols = (band < 150).sum(axis=0)
    spans = []
    start = None
    for i in range(W):
        if cols[i] > 0 and start is None:
            start = i
        elif cols[i] == 0 and start is not None:
            spans.append((start, i))
            start = None
    if start is not None:
        spans.append((start, W))
    return borders, spans


def main():
    s = io.open(SCRIPT, encoding='utf-8').read()
    n = 0
    for old, new in REPLACEMENTS:
        if old in s:
            s = s.replace(old, new, 1)
            n += 1
        else:
            print('  anchor not found: %s' % old[:50])
    io.open(SCRIPT, 'w', encoding='utf-8', newline='\n').write(s)
    print('%d caption(s) shortened' % n)
    print()

    ok, probs = render()
    print('guard: %s' % ('clean' if ok and not probs else 'problems'))
    for l in probs[:5]:
        print('   %s' % l[:110])

    borders, spans = caption_ink()
    print()
    print('=== the caption band, measured in the render ===')
    print('  panel borders at x: %s' % borders[:8])
    for s0, e0 in spans:
        # which panel does this span fall in
        panel = None
        for k in range(0, len(borders) - 1):
            if borders[k] <= s0 and e0 <= borders[k + 1]:
                panel = (borders[k], borders[k + 1])
                break
        if panel:
            left_margin = (s0 - panel[0])
            right_margin = (panel[1] - e0)
            print('  ink x %4d-%4d  in panel %4d-%4d  margins %d / %d px  %s'
                  % (s0, e0, panel[0], panel[1], left_margin, right_margin,
                     'CLEAR' if min(left_margin, right_margin) > 4 else 'TOUCHES THE EDGE'))
        else:
            print('  ink x %4d-%4d  spans a border (this is the border itself)' % (s0, e0))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
