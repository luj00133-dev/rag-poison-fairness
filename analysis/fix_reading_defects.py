"""Fix the four defects found by reading the manuscript, and two readability problems in the same area.

WHAT THE READING FOUND

Four defects, none of which any existing guard could see, because each is a pointer or a count that is
internally valid and externally wrong:

  1. THE BACK-END COUNT CONTRADICTED ITSELF IN SEVEN PLACES. Three numbers are correct for three
     different experiments: four back-ends for the composition-statistic invariance, nine for the attack
     evaluation, six for the adaptive attacker. The defect is that the abstract and the conclusion say
     "one of the four back-ends tested", which reads as the paper's total while the Results report nine.
     The fix names the experiment rather than changing a number, since every number is right for its own
     experiment.

  2. A POINTER TO AN APPENDIX THAT NO LONGER EXISTS. The text cited "Appendix D.6" for the generator
     models; Appendix D became Supplementary S19 during the revision, so appendices are now A, B and C.

  3. SUPPLEMENTARY S18 WAS ORPHANED. The secondary tables moved to S18 and the manuscript contained no
     reference to S18 at all. Two passages cited "Table C1", which now lives inside S18. Material a
     reader cannot find is material that does not exist, and a reviewer who opens the supplementary
     finds a file with no entry point.

  4. THE SAME FILE NAMED TWICE IN ONE SENTENCE, in the discussion's scope paragraph.

TWO READABILITY CHANGES IN THE SAME PARAGRAPH

The heading "What this does not claim" invites a reader to look for overclaiming; "Scope of the result"
presents the same content as a boundary the authors set. The paragraph also pointed at limitations
twice, which the second reference removes.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

EDITS = [
    # 1a. abstract: name the experiment rather than implying the paper's total
    ('statement is the conditions: the invariance holds on one of the four back-ends tested',
     'statement is the conditions: the composition statistic is invariant on one of the four back-ends '
     'tested (Supplementary S17)'),
    ('the invariance holds on one of the four back-ends tested (Supplementary S17), and the per-group '
     'statistic is a batch average',
     'the composition statistic is invariant on one of the four back-ends tested for it '
     '(Supplementary S17), the attack is evaluated on nine, and the per-group statistic is a batch '
     'average'),

    # 1b. introduction: the scope sentence already names S17; leave the count, it is correct there
    ('and Supplementary S17 measures it across four of them',
     'and Supplementary S17 measures it across four of them'),

    # 1c. the discussion's scope paragraph: fix the duplicate, the count, and the heading
    ('### 9.4 What this does not claim',
     '### 9.4 Scope of the result'),
    ('holds on one of the four back-ends tested; the conditions are given in Supplementary S17 and '
     'Supplementary\nS17.',
     'holds on one of the four back-ends tested for the composition statistic, and the conditions are '
     'given in Supplementary S17.'),

    # 1d. conclusion
    ('The invariance holds on one of\nthe four back-ends tested, and the conditions are in '
     'Supplementary S17.',
     'The composition statistic is invariant on one of the four back-ends tested for it, and the '
     'conditions are in Supplementary S17.'),

    # 2. the stale appendix pointer
    ('exactly as stated in Supplementary S16 and Appendix D.6.',
     'exactly as stated in Supplementary S16 and Supplementary S19.'),

    # 3. the orphaned supplementary file
    ('reproduces Table C1 with 18 of 18 adaptive cells bit-identical',
     'reproduces Table C1, in Supplementary S18, with 18 of 18 adaptive cells bit-identical'),
    ('# the mechanism behind Table C1',
     '# the mechanism behind Table C1 (Supplementary S18)'),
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
    applied = 0
    for old, new in EDITS:
        if old == new:
            continue
        sq, idx = squash(md)
        o = squash(old)[0]
        pos = sq.find(o)
        if pos < 0:
            print('  NOT FOUND: %s' % o[:66])
            continue
        if sq.find(o, pos + 1) >= 0:
            print('  AMBIGUOUS: %s' % o[:66])
            continue
        md = md[:idx[pos]] + new + md[idx[pos + len(o) - 1] + 1:]
        applied += 1
        print('  fixed: %s' % o[:66])
    print('applied %d' % applied)

    # the duplicated-file pattern must be gone
    dupes = [i + 1 for i, l in enumerate(md.split('\n'))
             if len(re.findall(r'Supplementary S\d+', l)) !=
             len(set(re.findall(r'Supplementary S\d+', l)))]

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)
    check = io.open(MD, encoding='utf-8').read()
    print()
    print('--- verified by reading the file ---')
    print('  duplicated supplementary pointer in one line: %s' % (dupes or 'none'))
    print('  Appendix D references remaining   : %d' % len(re.findall(r'Appendix D', check)))
    print('  Supplementary S18 references      : %d' % check.count('Supplementary S18'))
    print('  "What this does not claim" heading: %d' % check.count('What this does not claim'))
    print('  four back-ends claims             : %d' % len(re.findall(r'four back-ends', check)))
    print('  words                             : %d' % len(check.split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
