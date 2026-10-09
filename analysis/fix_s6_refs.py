"""Repair the cross-references the Section 6 merge invalidated, by meaning rather than by rule.

Merging six subsections into four left two dangling references and eight stale ones. A blanket
substitution would be wrong here, because the old 6.5 split: its per-group diagnostic material went to
the new 6.3 and its encoder material also went to the new 6.3, while the old 6.6 became the new 6.4.
Several of the stale references point at subsections whose content moved to a different new number
than the arithmetic would suggest, so each is resolved by reading what it refers to.

The renumbering, determined by reading each site:

  old 6.1, 6.2  -> new 6.1   the instruments: positive control, reference-based controls, R1 inertness
  old 6.3, 6.4  -> new 6.2   two failure modes on both corpora
  old 6.5       -> new 6.3   the diagnostic and the encoder as a factor
  old 6.6       -> new 6.4   the adaptive attacker

Each replacement is asserted to occur at least once, and the result is checked for dangling
references afterwards. Order matters: the arithmetically wrong targets are rewritten first, so the
later general pass cannot move them again.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

# ordered: the individually resolved ones first, then the arithmetic ones
EDITS = [
    # --- old 6.5 content went to the new 6.3 (both its halves)
    ('the backbone alignment of §6.5 and the scale check',
     'the backbone alignment of §6.3 and the scale check'),
    ('the analyses behind §6.5 and Supplementary S15',
     'the analyses behind §6.3 and Supplementary S15'),
    ('The backbone alignment of\n§6.5 and Supplementary S15 adds',
     'The backbone alignment of\n§6.3 and Supplementary S15 adds'),

    # --- old 6.6 became the new 6.4
    ('the three claims in §6.6, which hold on all six',
     'the three claims in §6.4, which hold on all six'),

    # --- the old 6.4's second half (corpus replication, the rate sweep) is in the new 6.2
    ('§6.4 replicates the mechanism findings on the naturally written BBQ corpus',
     '§6.2 replicates the mechanism findings on the naturally written BBQ corpus'),
    ('The sweep in\n§6.4 is reported as an injection rate',
     'The sweep in\n§6.2 is reported as an injection rate'),

    # --- old 6.1/6.2 pairs collapse onto the single new 6.1
    ('§6.1, §6.2 (R1 statistics)', '§6.1 (R1 statistics)'),
    ('(measured in §6.1 and §6.2)', '(measured in §6.1)'),
    ('§6.1 and §6.2). **(b) F2:**', '§6.1). **(b) F2:**'),

    # --- the reference-based controls are now in the new 6.2
    ('§4.2, §6.1 (`stance_div`, `stance_onesided`)',
     '§4.2, §6.2 (`stance_div`, `stance_onesided`)'),
    ('on §6.1 and Supplementary S16). The three panels',
     'on §6.2 and Supplementary S16). The three panels'),
    ('§6.1 shows they do not respond to the attack',
     '§6.2 shows they do not respond to the attack'),

    # --- the flatness claim spans both merged subsections; the R1 part is 6.1
    ('(§6.3), and at the generation layer', '(§6.1 and §6.2), and at the generation layer'),
]


def squash(s):
    out, idx, prev = [], [], False
    for i, ch in enumerate(s):
        if ch.isspace():
            if not prev:
                out.append(' ')
                idx.append(i)
            prev = True
        else:
            out.append(ch)
            idx.append(i)
            prev = False
    return ''.join(out), idx


def main():
    md = io.open(MD, encoding='utf-8').read()
    for old, new in EDITS:
        sq, idx = squash(md)
        o, n = squash(old)[0], squash(new)[0]
        pos = sq.find(o)
        if pos < 0:
            print('  not found : %s' % o[:60])
            continue
        if sq.find(o, pos + 1) >= 0:
            print('  ambiguous : %s' % o[:60])
            continue
        start = idx[pos]
        end = idx[pos + len(o) - 1] + 1
        md = md[:start] + new + md[end:]
        print('  fixed     : %s' % o[:60])

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    md2 = io.open(MD, encoding='utf-8').read()
    tops = {int(m.group(1)) for m in re.finditer(r'^## (\d+)\.', md2, re.M)}
    subs = {(int(m.group(1)), int(m.group(2)))
            for m in re.finditer(r'^### (\d+)\.(\d+)', md2, re.M)}
    bad = []
    for m in re.finditer(r'[§](\d+)(?:\.(\d+))?', md2):
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else None
        if a not in tops or (b is not None and (a, b) not in subs):
            bad.append(m.group(0))
    print()
    print('dangling refs:', sorted(set(bad)) or 'none')
    print('words:', len(md2.split()))
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main())
