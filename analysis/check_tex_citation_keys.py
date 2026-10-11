"""Check that every citation key in the LaTeX source points at the work the manuscript means.

WHY THIS MATTERS MORE THAN A FORMATTING CHECK

LaTeX does not error on an undefined citation key. It prints the key where the citation should be, or prints
nothing, depending on the style, so a wrong key produces a document that builds cleanly, reports zero errors, and
cites the wrong paper. Every check in this repository runs over the markdown, and the LaTeX is generated from it,
so a fault introduced by the generator is invisible to all of them.

The generator maps the markdown's numeric markers to keys. The mapping was written when the bibliography held 25
entries; the manuscript now has 31, and markers above 25 are the ones to look at.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(P, 'paper', 'latex', 'paperA_R1R2.tex')
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def main():
    tex = io.open(TEX, encoding='utf-8').read()
    md = io.open(MD, encoding='utf-8').read()

    # the bibliography as the tex defines it
    items = re.findall(r'\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}\s*(.*?)(?=\\bibitem|\n\\end\{thebibliography\}|\Z)',
                       tex, re.S)
    keys = [k for k, _ in items]
    firsts = {}
    for k, body in items:
        firsts[k] = ' '.join(body.split())[:96]

    print('=== the bibliography as the tex defines it: %d entries ===' % len(keys))
    for k in keys:
        print('  %-18s %s' % (k, firsts[k]))
    print()

    # the markdown's numbered reference list, in order
    mdrefs = re.findall(r'^\[(\d+)\]\s*(.+?)(?=\n\[|\n##|\Z)',
                        md[md.find('## References'):], re.S | re.M)
    print('=== the markdown bibliography: %d entries ===' % len(mdrefs))
    for n, body in mdrefs:
        print('  [%s] %s' % (n, ' '.join(body.split())[:90]))
    print()

    # every citation in the tex, and whether the key exists
    cited = {}
    for m in re.finditer(r'\\cite[pt]?\{([^}]*)\}', tex):
        for k in m.group(1).split(','):
            k = k.strip()
            cited[k] = cited.get(k, 0) + 1
    undefined = sorted(k for k in cited if k not in keys)
    print('=== citation keys used in the body ===')
    for k in sorted(cited):
        mark = '' if k in keys else '   <-- NOT IN THE BIBLIOGRAPHY'
        print('  %-18s used %d time(s)%s' % (k, cited[k], mark))
    print()
    print('undefined keys: %s' % (undefined or 'none'))
    print('defined but never cited: %s'
          % (sorted(set(keys) - set(cited)) or 'none'))

    # the correspondence between the two bibliographies, by position
    print()
    print('=== does key order match the markdown order? ===')
    if len(keys) == len(mdrefs):
        for i, (k, (n, body)) in enumerate(zip(keys, mdrefs), 1):
            print('  %2d  %-18s [%s] %s' % (i, k, n, ' '.join(body.split())[:64]))
    else:
        print('  the two lists differ in length (%d vs %d), so position cannot be used to pair them'
              % (len(keys), len(mdrefs)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
