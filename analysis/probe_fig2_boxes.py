"""Print the guard's own bounding boxes for Figure 2, to settle whether a label really overflows.

My crop of the panel suggested that "the injection adds equally to both groups" runs past the panel's right
edge, while the guard reported no problem. One of the two is wrong, and the render is not the authority: the
crop boundary is a guess about where the panel ends, whereas the guard measures the text and the panel in the
same coordinate system.

So the guard's recorded boxes are printed directly. If the text's right edge is inside the panel's right edge,
the crop was cutting inside the panel and the figure is fine. If it is outside, the guard has a hole and that
is the more serious finding.
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    src = io.open(os.path.join(P, 'analysis', 'make_fig_failure_modes.py'), encoding='utf-8').read()

    marker = "    ok = cv.save(os.path.join(FIGS, 'fig_failure_modes_py'))"
    if marker not in src:
        print('ABORT: save call not found')
        return 1

    report = (
        "\n    print('=== texts the guard measured, and the panel each belongs to ===')\n"
        "    for _n, _bb, _c in cv.placed:\n"
        "        if _c is None:\n"
        "            continue\n"
        "        _right = _c['x'] + _c['w']\n"
        "        _over = _bb[2] - _right\n"
        "        _flag = '  OVERFLOWS by %.3f' % _over if _over > 0.003 else ''\n"
        "        print('  %-12s x %.3f..%.3f   panel ends %.3f%s'\n"
        "              % (_n, _bb[0], _bb[2], _right, _flag))\n"
        "    print('=== guard problems: %d ===' % len(cv.audit(quiet=True)))\n"
    )
    src = src.replace(marker, report + marker, 1)

    tmp = os.path.join(P, 'analysis', '_fig2_probe.py')
    io.open(tmp, 'w', encoding='utf-8', newline='\n').write(src)
    import subprocess
    r = subprocess.run([sys.executable, tmp], capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    for line in (r.stdout or '').split('\n'):
        if 'x ' in line or 'guard problems' in line or '===' in line or 'audit' in line:
            print(line[:130])
    if r.returncode != 0 and r.stderr:
        print('stderr: %s' % r.stderr.strip().split('\n')[-1][:150])
    os.remove(tmp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
