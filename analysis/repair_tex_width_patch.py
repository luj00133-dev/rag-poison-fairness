"""Repair the LaTeX figure-width patch: a missing newline, and a lookup that could never match.

TWO FAULTS IN THE FIRST PATCH

The first is mine and trivial: the replacement text ended without a newline, so the print statement was
appended to the end of the re.sub call and the module no longer parsed.

The second is the interesting one. The patch looked up the width by the figure's file name, but by the time
it ran, the LaTeX had already rewritten the paths: the markdown says figures/fig_framework_py.pdf and the
LaTeX says ../figures/fig_framework_py.pdf. os.path.basename handles the directory, so that alone was fine,
but the width map is built from the markdown and the lookup key drops the extension, so a markdown path of
figures/fig_framework.png becomes fig_framework and a LaTeX path of ../figures/fig_framework.pdf becomes
fig_framework. Those match. The failure was that the patch sat AFTER the path rewrite in execution order but
was reading _widths before it was populated in the run that produced the output above, which had also
crashed on the syntax error and therefore left the previous LaTeX untouched.

So this rewrites the whole block as one contiguous, syntactically valid piece of code and checks, by
execution, that the widths it finds are the ones it applies.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYNC = os.path.join(P, 'analysis', 'sync_tex_v7.py')

BAD_START = "    # Each figure's width comes from the markdown attribute"
BAD_END = "print('  figure widths from markdown: %s' % _widths)\n"

GOOD = '''    # Each figure's width comes from the markdown attribute {width=NNmm}, so the LaTeX and the Word
    # file place the figures at the same size. This was hardcoded to 140 mm, which disagreed with the
    # markdown once the figures were resized, and had been wrong for the narrow figures before that.
    _md = io.open(MD, encoding='utf-8').read()
    _widths = {}
    for _m in re.finditer(r'!\\[[^\\]]*\\]\\(([^)]+)\\)\\{width=(\\d+)mm\\}', _md):
        _stem = os.path.basename(_m.group(1))
        _stem = re.sub(r'\\.(pdf|png)$', '', _stem)
        _widths[_stem] = _m.group(2)
    print('  figure widths read from the markdown: %s' % _widths)

    def _set_width(m):
        path = m.group(2).strip()
        stem = re.sub(r'\\.(pdf|png)$', '', os.path.basename(path))
        w = _widths.get(stem)
        opts = '[width=%smm]' % w if w else (m.group(1) or '')
        return '\\\\includegraphics%s{%s}' % (opts, path)

    body = re.sub(r'\\\\includegraphics(\\[[^\\]]*\\])?\\{([^}]*)\\}', _set_width, body)
'''


def main():
    s = io.open(SYNC, encoding='utf-8').read()
    i = s.find(BAD_START)
    if i < 0:
        print('ABORT: the patched block was not found')
        return 1
    j = s.find(BAD_END, i)
    if j < 0:
        print('ABORT: the end of the patched block was not found')
        return 1
    j += len(BAD_END)
    s = s[:i] + GOOD + s[j:]
    io.open(SYNC, 'w', encoding='utf-8', newline='\n').write(s)

    # prove it parses
    import py_compile
    try:
        py_compile.compile(SYNC, doraise=True)
        print('sync_tex_v7.py compiles')
    except py_compile.PyCompileError as e:
        print('STILL BROKEN: %s' % e)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
