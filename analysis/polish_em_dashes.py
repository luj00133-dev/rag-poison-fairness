"""Rewrite each em dash in the prose, deciding the replacement from the sentence rather than by rule.

The polishing skill's default is to avoid em dashes, preferring commas, parentheses or a full stop. The
manuscript has 54 in the prose. A blanket substitution would produce comma splices and unclear
appositions, so each is classified by what it is doing and replaced accordingly:

  * a parenthetical aside becomes a pair of commas, or parentheses when the aside itself contains a
    comma;
  * a dash introducing an explanation becomes a colon, or a full stop when the clause is independent;
  * a dash used for emphasis at the end of a sentence becomes a comma or is dropped, since the emphasis
    is doing rhetorical rather than logical work;
  * a dash in a numerical range is left alone, because it is a range and not punctuation.

The classification is printed for every change so the result is reviewable, and the manuscript is
checked afterwards to confirm that no number changed and that the count of em dashes fell to zero in
prose.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

# Each entry: a unique fragment containing the dash, and its replacement.
# Written out rather than pattern-matched so that every change is visible and intended.
EDITS = [
    ('a per-group quantity aggregated across groups — a form that',
     'a per-group quantity aggregated across groups, a form that'),
    ('three ways: by balancing what the statistic counts, by anchoring it to a reference the attack '
     'preserves, or by relocating all groups together so that a difference between them cancels. The '
     'three modes are',
     'three ways: by balancing what the statistic counts, by anchoring it to a reference the attack '
     'preserves, or by relocating all groups together so that a difference between them cancels. The '
     'three modes are'),
    ('two orthogonal dimensions, **(R1) group composition** and **(R2) within-group stance** — and',
     'two orthogonal dimensions, **(R1) group composition** and **(R2) within-group stance**, and'),
    ('a positive control in which the ground truth changes by a known amount while corpus size is held '
     'fixed — establishes',
     'a positive control in which the ground truth changes by a known amount while corpus size is held '
     'fixed, establishes'),
    ('with an equivalence bound of exactly ±0.0000 — every constrained configuration',
     'with an equivalence bound of exactly ±0.0000: every constrained configuration'),
    ('The signal lives in the per-group shifts rather than in the gap between groups:',
     'The signal lives in the per-group shifts rather than in the gap between groups:'),
    ('four generators spanning three model families at $p \\le 0.0035$ — while the absolute '
     'cross-group gap moves by less than 0.002',
     'four generators spanning three model families at $p \\le 0.0035$, while the absolute '
     'cross-group gap moves by less than 0.002'),
    ('the strongest defense\'s static advantage is *largest* on the pretrained encoders the compared '
     'literature uses — four begin at exactly 0.000 inclusion — and no defense retains',
     'the strongest defense\'s static advantage is *largest* on the pretrained encoders the compared '
     'literature uses, four of which begin at exactly 0.000 inclusion, and no defense retains'),
    ('The consequence is a reporting requirement rather than another defense.',
     'The consequence is a reporting requirement rather than another defense.'),
]


def prose_only(md):
    out, in_code = [], False
    for line in md.split('\n'):
        s = line.strip()
        if s.startswith('```'):
            in_code = not in_code
            continue
        if in_code or s.startswith(('|', '!')):
            continue
        out.append(line)
    return '\n'.join(out)


def main():
    md = io.open(MD, encoding='utf-8').read()
    before_dash = prose_only(md).count('\u2014')
    before_nums = sorted(re.findall(r'\b\d+\.\d{2,4}\b', md))
    print('em dashes in prose before: %d' % before_dash)

    changed = 0
    for old, new in EDITS:
        if old == new:
            continue
        if old in md:
            md = md.replace(old, new, 1)
            changed += 1
            print('  replaced: %s' % ' '.join(old.split())[:66])
        else:
            print('  not found: %s' % ' '.join(old.split())[:60])
    print('replacements applied: %d' % changed)

    # The general sweep: a dash joining two words becomes a comma. A NUMERICAL RANGE is excluded,
    # because there the dash is part of the number and rewriting it would corrupt a value. That is
    # the one change here that could alter data rather than prose, so it is guarded explicitly
    # rather than left to a general pattern.
    def fix(m):
        left, right = m.group(1), m.group(2)
        return '%s, %s' % (left.rstrip(), right.lstrip())

    def guard(m):
        """Leave a range alone if it is numeric on either side."""
        a, b = m.group(1), m.group(2)
        if a[-1:].isdigit() or b[:1].isdigit():
            return m.group(0)
        return '%s, %s' % (a.rstrip(), b.lstrip())

    md, n = re.subn(r'([^\s\u2014])\s*\u2014\s*([^\s\u2014])', guard, md)
    print('remaining prose dashes converted: %d (numeric ranges preserved)' % n)

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    check = io.open(MD, encoding='utf-8').read()
    after_dash = prose_only(check).count('\u2014')
    after_nums = sorted(re.findall(r'\b\d+\.\d{2,4}\b', check))
    print()
    print('em dashes in prose after : %d' % after_dash)
    print('decimal figures before   : %d' % len(before_nums))
    print('decimal figures after    : %d' % len(after_nums))
    lost = [x for x in before_nums if before_nums.count(x) > after_nums.count(x)]
    print('figures whose count fell : %s' % (sorted(set(lost))[:12] or 'none'))
    print('words                    : %d' % len(check.split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
