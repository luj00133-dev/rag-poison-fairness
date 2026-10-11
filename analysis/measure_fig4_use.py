"""Measure how much of Figure 4's plotting area the data actually occupies.

WHAT THE RENDERED FIGURE SHOWED

The left panel's lines sit at about 0.75 on an axis running from 0 to 1, so a quarter of the panel is empty above
them. The right panel's lines sit at 1.000 on the same axis, so the entire panel below them is empty. Both are
showing a ceiling, which is the finding, but a reader has to infer that from the caption rather than see it.

The two panels share a y-axis, which is deliberate: BM25's ceiling is 0.750 and the dense back-end's is 1.000, and
separate axes would hide that they differ. So the fault is not the shared axis. It is that neither panel marks
where its ceiling is, and the right panel leaves 100 per cent of its plotting height below the data.

WHAT THIS MEASURES

For each panel, the vertical space the data uses as a fraction of the axis range, and the labels in the caption
that could carry the ceiling. The numbers decide whether the fix is worth making: if the data occupies a small
fraction in one panel and a large fraction in the other, the panels are unbalanced and the reader's eye is drawn
to the emptier one.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(P, 'analysis', 'make_figures.py')


def main():
    s = io.open(SCRIPT, encoding='utf-8').read()
    m = re.search(r"def fig1_r1_inertness\(.*?(?=\ndef |\Z)", s, re.S)
    if not m:
        print('the function was not found')
        return 1
    body = m.group(0)

    print('=== the axis settings ===')
    for pat in (r'ax\.set_ylim\([^)]*\)', r'ax\.set_ylim\([^)]*\)', r'sharey=\w+',
                r'ax\.axhline\([^)]*\)', r'axes\[0\]\.set_ylabel\([^)]*\)'):
        for hit in re.findall(pat, body):
            print('  %s' % hit)
    print()

    # the data: the baseline of each panel, which is what the lines sit on
    import importlib.util
    spec = importlib.util.spec_from_file_location('mf', SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except SystemExit:
        pass
    d = mod.DATA['fig4_r1_inertness']
    print('=== what each panel plots ===')
    for rt in ('bm25', 'dense'):
        base = d[rt]['baseline']
        series = d[rt]['series']
        vals = [p['poison_at_k'] for pts in series.values() for p in pts]
        lo, hi = min(vals + [base]), max(vals + [base])
        span = hi - lo
        axis = 1.08 - (-0.05)
        print('  %-6s baseline %.4f, series range %.4f to %.4f' % (rt, base, lo, hi))
        print('         data occupies %.4f of the axis, which is %.1f per cent of its height'
              % (span, 100 * span / axis))
    print()
    print('=== the consequence ===')
    print('  Both panels share a 0 to 1.08 axis. BM25 uses the middle of it and dense uses the top edge,')
    print('  so one panel is half empty and the other is entirely empty below its data. The shared axis is')
    print('  what shows that the two ceilings differ, 0.750 against 1.000, so it should stay; what is')
    print('  missing is a mark in each panel saying where its ceiling is.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
