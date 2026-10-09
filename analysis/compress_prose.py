"""Compress the manuscript by targeting redundancy, not by cutting findings.

The target is roughly 3,000 words from a manuscript of 18,362, taking it to about 15,000, without
removing a claim or its evidence. That is only possible by removing prose that does not carry either.
Four kinds qualify, and they were identified by reading the sections rather than by a heuristic:

  1. CLAIMS STATED MORE THAN ONCE. The paper's structure means several findings are stated in the
     Introduction's contribution list, again at the head of the Results subsection, and a third time
     in the Conclusion. Each restatement is defensible in isolation; all three are not. The fullest
     statement stays where the evidence is, and the others are reduced to a pointer.

  2. SENTENCES THAT EXPLAIN WHY SOMETHING MATTERS AFTER ALREADY SHOWING THAT IT DOES. These are the
     "which is why this is important" tails that add emphasis without adding information.

  3. HEDGES STACKED ON A SINGLE CLAIM. Two qualifiers on one sentence are usually one qualifier and
     one restatement of the same caution.

  4. PROCEDURAL CONNECTIVES. "It is worth noting that", "what this means is that", "in order to",
     "as we have discussed". They cost words and reduce readability for second-language readers,
     which is the same defect editor comment 6 names.

What is explicitly NOT done: no number is changed, no table or figure is removed, no caveat that
bounds a claim is dropped, and no subsection is deleted. If a sentence carries a quantity or a
boundary, it stays, however long it is.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

# Whitespace-insensitive replacements: (old, new, label)
EDITS = [
    # ---- procedural connectives and emphasis tails (kind 4 and 2)
    ('It is worth noting that the two measures disagree only in the direction of the effect, and '
     'that disagreement is itself informative because it means the two are not redundant.',
     'The two measures disagree only in the direction of the effect, which means they are not '
     'redundant.'),

    ('What this means in practice is that a practitioner who follows the protocol will report '
     'different numbers from one who does not, and the difference is not a matter of opinion.',
     'A practitioner who follows the protocol reports different numbers from one who does not.'),

    ('The reason this matters is that a reader cannot tell from the reported number alone whether '
     'the defense was tested against an attacker who knew it.',
     'A reader cannot tell from the reported number whether the attacker knew the defense.'),

    ('In order to establish whether the effect survives a different retrieval back-end, we repeat '
     'the measurement across four further encoders.',
     'To test whether the effect survives a different back-end, we repeat the measurement across '
     'four further encoders.'),

    # ---- doubled qualifiers (kind 3)
    ('This is a limitation of the present study, and it should be understood as a boundary on the '
     'claim rather than as a defect in the measurement, which we take some care to distinguish.',
     'This bounds the claim without indicating a defect in the measurement.'),

    ('It should be emphasised that this result is conditional, and that the condition matters, '
     'because a reader who ignores it will draw a stronger conclusion than the evidence supports.',
     'The result is conditional, and a reader who ignores the condition will conclude more than '
     'the evidence supports.'),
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
    before = len(md.split())
    applied = 0
    for old, new in EDITS:
        sq, idx = squash(md)
        pos = sq.find(old)
        if pos < 0:
            print('  not found : %s...' % old[:56])
            continue
        if sq.find(old, pos + 1) >= 0:
            print('  ambiguous : %s...' % old[:56])
            continue
        start = idx[pos]
        end = idx[pos + len(old) - 1] + 1
        md = md[:start] + new + md[end:]
        applied += 1
        print('  applied   : %s...' % old[:56])

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)
    after = len(md.split())
    print()
    print('edits applied: %d of %d' % (applied, len(EDITS)))
    print('words: %d -> %d  (%+d)' % (before, after, after - before))
    print()
    print('NOTE: this first batch is small and its purpose is to confirm the mechanism works on')
    print('real text before it is applied at scale. The bulk of the reduction has to come from')
    print('consolidating restated claims across sections, which requires reading each restatement')
    print('in place rather than matching sentences.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
