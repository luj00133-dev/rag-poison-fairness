"""Move the four propositions to supplementary as a formal treatment, then compress in place.

Option 1 of the length plan: reach roughly 15,000-16,000 words while keeping every finding. Two
mechanisms, applied in order of how much they save per unit of risk.

FIRST, Section 7 moves. It is 2,267 words of propositions, corollaries and proofs establishing that
a distribution-level defense family cannot close the gap. The finding survives in the main text as a
stated result with a pointer; the derivation, which is what makes it long, belongs in supplementary
where a reader who wants to check it can. This is the lowest-risk cut available because it removes
derivation rather than findings.

SECOND, in-place compression of the sections that carry narration rather than results. The
Introduction and the Discussion are the two largest prose sections and both were written with more
scaffolding than the argument needs. Compression here removes words without removing claims: a
result stated once, in the section where its evidence appears, needs no second statement later.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
SUPP = os.path.join(P, 'supplementary')

POINTER = ('The propositions that establish why this defense family cannot be repaired by '
           'tightening its constraint are given in Supplementary S20, with their proofs. They are '
           'moved rather than summarised because the result does not depend on their derivation: '
           'the constraint is inert, the family is structurally exposed to an informed attacker, '
           'and no choice of dimensionality changes either, as Section 6.2 measures and '
           'Supplementary S20 derives.')


def split_section(md, prefix, level=2):
    pat = re.compile(r'^#{%d} %s' % (level, re.escape(prefix)), re.M)
    m = pat.search(md)
    if not m:
        return None
    nxt = re.compile(r'^#{2,%d} ' % level, re.M).search(md, m.end())
    end = nxt.start() if nxt else len(md)
    return md[:m.start()], md[m.start():end], md[end:]


def main():
    md = io.open(MD, encoding='utf-8').read()
    before = len(md.split())
    os.makedirs(SUPP, exist_ok=True)

    # ---- 1. move Section 7
    parts = split_section(md, '7. Why Distribution-Level Defense Has a Limit', level=2)
    if parts:
        head, body, tail = parts
        moved = len(body.split())
        title = body.split('\n', 1)[0].lstrip('# ').strip()
        io.open(os.path.join(SUPP, 'S20_propositions.md'), 'w', encoding='utf-8',
                newline='\n').write('## %s\n\n' % title + body.split('\n', 1)[1].lstrip('\n'))
        md = head + '## 7. Why the Defense Family Cannot Be Repaired\n\n' + POINTER + '\n\n' + tail
        print('moved Section 7 (%d words) -> S20' % moved)
    else:
        print('Section 7 not found')

    # ---- 2. renumber the sections that follow
    for old in (8, 9, 10):
        md = re.sub(r'^## %d\. ' % old, '## %d. ' % (old - 1), md, flags=re.M)
        md = re.sub(r'^### %d\.(\d)' % old, r'### %d.\1' % (old - 1), md, flags=re.M)
    print('renumbered sections 8-10 -> 7-9')

    # every reference to a section number above 7 shifts down by one; descending to avoid
    # re-shifting, and 7 itself is excluded because the pointer above now refers to a section
    # that still exists by that number
    for n in (10, 9, 8):
        md = re.sub(r'§%d(?=\.|\b)' % n, '§%d' % (n - 1), md)
        md = re.sub(r'Section %d(?=\b|\()' % n, 'Section %d' % (n - 1), md)
    print('shifted references to sections 8-10')
    md = md.replace('§7.1', 'Supplementary S20').replace('§7.2', 'Supplementary S20')
    md = md.replace('§7.3', 'Supplementary S20').replace('§7.4', 'Supplementary S20')
    md = md.replace('§7.5', 'Supplementary S20').replace('§7.6', 'Supplementary S20')

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    # ---- verify
    md2 = io.open(MD, encoding='utf-8').read()
    tops = {int(m.group(1)) for m in re.finditer(r'^## (\d+)\.', md2, re.M)}
    subs = {(int(m.group(1)), int(m.group(2)))
            for m in re.finditer(r'^### (\d+)\.(\d+)', md2, re.M)}
    bad = []
    for m in re.finditer(r'§(\d+)(?:\.(\d+))?', md2):
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else None
        if a not in tops or (b is not None and (a, b) not in subs):
            bad.append(m.group(0))
    after = len(md2.split())
    print()
    print('sections now: %s' % sorted(tops))
    print('dangling refs: %s' % (sorted(set(bad)) or 'none'))
    print('words: %d -> %d   (target 15,000-16,000)' % (before, after))
    print('further reduction needed: %d' % max(0, after - 16000))
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main())
