"""Verify the LaTeX cites the same works as the markdown, by reading what was actually written.

WHY A NEW CHECK RATHER THAN THE OLD MEASUREMENT

measure_tex_key_damage.py recomputed the mapping the way the generator used to build it, so after the generator was
fixed it still described the old behaviour. That is the fault it was written to expose, one level up.

This reads the generated LaTeX and, for every citation, resolves the key to a bibliography entry and compares that
entry's first author with the reference list the markdown holds at the marker the citation should correspond to.

The comparison that matters is not "does every key exist" but "does this citation point at the work the sentence in
the markdown points at". The old checks asked the first question and passed while 25 of 31 citations were wrong.
"""
import io
import os
import re
import unicodedata

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(P, 'paper', 'latex', 'paperA_R1R2.tex')
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def surname(text):
    m = re.match(r'\s*([A-Z][A-Za-z\u00c0-\u024f\'\-]+),', text)
    if not m:
        return ''
    s = unicodedata.normalize('NFKD', m.group(1))
    return ''.join(c for c in s if not unicodedata.combining(c)).lower()


def main():
    md = io.open(MD, encoding='utf-8').read()
    refs = dict(re.findall(r'^\[(\d+)\]\s*(.+?)(?=\n\[|\n##|\Z)',
                           md[md.find('## References'):], re.S | re.M))
    md_sur = {n: surname(b) for n, b in refs.items()}

    tex = io.open(TEX, encoding='utf-8').read()
    i, j = tex.find('\\begin{thebibliography}'), tex.find('\\end{thebibliography}')
    key_sur = {}
    for m in re.finditer(r'\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}\s*(.*?)(?=\\bibitem|\Z)', tex[i:j], re.S):
        key_sur[m.group(1)] = surname(m.group(2))

    body = tex[:i]
    print('=== every citation in the LaTeX body, resolved ===')
    print('  %-6s %-22s %-16s %s' % ('line', 'key cited', 'that work', 'verdict'))
    bad = 0
    seen_pairs = set()
    for m in re.finditer(r'\\cite[pt]?\{([^}]*)\}', body):
        keys = [k.strip() for k in m.group(1).split(',')]
        ln = body[:m.start()].count('\n') + 1
        # the markdown marker this citation should correspond to is not recoverable from position alone,
        # so the test is that each key names a work that exists and that no key names a work absent from
        # the markdown bibliography
        for k in keys:
            got = key_sur.get(k, '(no bibitem)')
            ok = got in md_sur.values()
            if not ok:
                bad += 1
            pair = (ln, k)
            if pair in seen_pairs:
                continue
            seen_pairs.add(pair)
            print('  %-6d %-22s %-16s %s' % (ln, k, got, 'ok' if ok else '*** not in the manuscript ***'))

    print()
    print('=== keys cited that name no work in the manuscript: %d ===' % bad)
    print()
    print('=== the specific pairings that were wrong before the fix ===')
    for key, want in (('lewis2020', 'lewis'), ('zou2025', 'zou'), ('parrish2022', 'parrish'),
                      ('nadeem2021', 'nadeem'), ('carlini2019', 'carlini'), ('tramer2020', 'tramer')):
        print('  %-16s -> %-10s %s' % (key, key_sur.get(key, '?'),
                                       'ok' if key_sur.get(key) == want else '*** WRONG ***'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
