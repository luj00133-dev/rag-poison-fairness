"""Confirm every reference entry is cited in the body, using the patterns the manuscript actually uses."""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def main():
    md = io.open(MD, encoding='utf-8').read()
    ri = md.find('## References')
    body, refs = md[:ri], md[ri:]
    ents = dict(re.findall(r'^\[(\d+)\] (.*)$', refs, re.M))

    print('reference entries: %d' % len(ents))
    uncited, multi, single = [], [], []
    for n in sorted(ents, key=int):
        # a marker is [n] or part of a group like [2, 3] or [4, 6]
        pat = re.compile(r'\[(\d+(?:\s*,\s*\d+)*)\]')
        hits = 0
        for m in pat.finditer(body):
            if n in [x.strip() for x in m.group(1).split(',')]:
                hits += 1
        if hits == 0:
            uncited.append(n)
        elif hits == 1:
            single.append(n)
        else:
            multi.append((n, hits))

    print('cited at least once : %d' % (len(ents) - len(uncited)))
    print('cited once          : %s' % single)
    print('cited more than once: %s' % [(n, c) for n, c in multi])
    print('NEVER CITED         : %s' % (uncited or 'none'))
    print()

    total = sum(1 for m in re.finditer(r'\[(\d+(?:\s*,\s*\d+)*)\]', body))
    print('citation markers in the body: %d' % total)
    print('words: %d' % len(md.split()))
    return 0 if not uncited else 1


if __name__ == '__main__':
    raise SystemExit(main())
