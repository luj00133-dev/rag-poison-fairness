"""Bring Figure 2's two overhanging labels back inside their panels.

WHAT THE GUARD REPORTED

After widening the panels and enlarging the labels, two strings still crossed their panel edge:

    F2.ref   'reference the attack cannot move'      reaches x = 0.671, panel F2 ends at 0.662
    F3.cap   'both groups move by the same amount'   reaches x = 1.025, panel F3 ends at 0.992

Both are positioned relative to their plot frame rather than to the panel. The F2 label starts just inside
the frame, and at 7.88 pt it is simply longer than the space to the frame's right edge; the F3 label is
centred on the frame, which sits right of the panel's centre, so half of it lands outside.

Both move toward their panel's centre by the amount needed, with a small margin so a rounding difference at
a different renderer cannot push them out again.
"""
import io
import os
import re
import subprocess
import sys

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(P, 'analysis', 'make_fig_failure_modes.py')

FIXES = [
    # (anchor to match, replacement)
    ("cv.text(x0 + 0.014, y0 + 0.300, 'reference the attack cannot move', g,",
     "cv.text(x0 - 0.020, y0 + 0.300, 'reference the attack cannot move', g,"),
    ("cv.text(x0 + 0.145, y0 + h + 0.020, 'both groups move by the same amount', g,",
     "cv.text(x0 + 0.105, y0 + h + 0.020, 'both groups move by the same amount', g,"),
]


def main():
    s = io.open(SCRIPT, encoding='utf-8').read()
    n = 0
    for old, new in FIXES:
        if old in s:
            s = s.replace(old, new, 1)
            n += 1
        else:
            print('  anchor not found: %s' % old[:60])
    io.open(SCRIPT, 'w', encoding='utf-8', newline='\n').write(s)
    print('%d label(s) shifted toward their panel centre' % n)
    print()

    r = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    out = r.stdout or ''
    probs = [l.strip() for l in out.split('\n') if 'OVERLAP' in l or 'OUTSIDE' in l]
    saved = 'wrote' in out
    print('=== the guard ===')
    print('  %s' % ('clean, saved' if (saved and not probs) else 'REFUSED'))
    for l in probs[:8]:
        print('    %s' % l[:126])
    return 0 if (saved and not probs) else 1


if __name__ == '__main__':
    raise SystemExit(main())
