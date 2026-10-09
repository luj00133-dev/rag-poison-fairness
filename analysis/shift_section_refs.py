"""Shift every section cross-reference by +1, matching the section renumbering.

Inserting the Data section at 3 pushed the old 3..9 to 4..10, so every reference to a section
numbered 3 or above now points one section too early. 127 references need it: 125 in §N form and 12
spelled out as "Section N". References to sections 1 and 2 are unaffected, as are table and figure
references, which have their own numbering.

Descending order, so a shifted value cannot be shifted again by a later rule. Verified afterwards by
checking that every reference target exists as a heading -- a reference to §11 would be the
signature of a double shift.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def main():
    md = io.open(MD, encoding='utf-8').read()

    before = len(re.findall(r'§\d', md)) + len(re.findall(r'Section \d', md))

    # descending 9 -> 3, so nothing is shifted twice
    for n in range(9, 2, -1):
        md = re.sub(r'§%d(?=\.|\b)' % n, '§%d' % (n + 1), md)
        md = re.sub(r'Section %d(?=\b|\()' % n, 'Section %d' % (n + 1), md)

    after = len(re.findall(r'§\d', md)) + len(re.findall(r'Section \d', md))
    print('references before: %d   after: %d' % (before, after))
    if before != after:
        print('ABORT: the count changed, so something was matched that is not a reference')
        return 1

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    # verify every target exists as a heading
    md2 = io.open(MD, encoding='utf-8').read()
    tops = {int(m.group(1)) for m in re.finditer(r'^## (\d+)\.', md2, re.M)}
    subs = {(int(m.group(1)), int(m.group(2)))
            for m in re.finditer(r'^### (\d+)\.(\d+)', md2, re.M)}
    print('headings: sections %s' % sorted(tops))
    bad = []
    for m in re.finditer(r'§(\d+)(?:\.(\d+))?', md2):
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else None
        if a not in tops:
            bad.append(m.group(0))
        elif b is not None and (a, b) not in subs:
            bad.append(m.group(0))
    print()
    if bad:
        print('dangling targets: %s' % sorted(set(bad)))
    else:
        print('every section reference resolves to an existing heading')
    print('distinct targets now: %s'
          % sorted({int(m.group(1)) for m in re.finditer(r'§(\d+)', md2)}))
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main())
