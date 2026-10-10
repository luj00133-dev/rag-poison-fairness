"""Fix the highlights and convert the cover letter from a new-submission letter to a revision letter.

TWO DEFECTS, AND THE FIRST IS THE SAME ONE ALREADY FIXED ELSEWHERE

The form-cap highlights still describe "a six-point protocol" where the paper gives nine. The
front-matter comment carried the same stale claim and was corrected earlier; the highlights file was
not, because it is a separate artefact and nothing checks across artefacts. That is the third time in
this revision that a correction was applied to one copy of a claim and not its twin.

The second defect is larger. The cover letter is written as a NEW SUBMISSION: it introduces the paper
to the editors and contains no reference to the decision letter, the revision, or the response
document. This submission is a revision with an editor's comments attached, so a letter that reads as a
first submission is the wrong document, however good its contents.

WHAT THE REVISION LETTER SAYS INSTEAD

It states that this is a resubmission, names the ten comments and where the response to each is, gives
the headline figures for what changed, and points at the supplementary package. It keeps the
positioning material from the original, because the editors reading a revision may not have the first
submission in front of them.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
HL = os.path.join(PAPER, 'highlights.txt')
CL = os.path.join(PAPER, 'cover_letter.md')

REVISION_PARA = '''## This is a revision

The manuscript was previously reviewed, and this version responds to ten comments from the editor. The
point-by-point response is in the accompanying **Response to the Editor**, which states for each comment
what was changed, where the change is, and why where a change was not made. The main changes are:

* the manuscript is **37 per cent shorter**, reduced from 27,140 words to 16,999, with no finding removed
  and no result deleted. Six sections moved to supplementary material and two restatement lists were
  consolidated;
* two sections the editor asked for were added: **Section 1.2, Research objectives**, mapping three
  questions onto the results that answer them, and **Section 3, Data**, describing both corpora;
* the discussion was restructured into **theoretical implications, practical implications, and an
  explicit statement of how this work differs from existing research**, which the editor asked for;
* the abstract was cut from 594 to 398 words while gaining the sample sizes, effect sizes and
  significance levels the editor asked for;
* **six articles from this journal and its community** were added and cited where they bear on the
  argument, and the reference list was converted to APA with no truncated author lists;
* every reference DOI was verified against the work it identifies, and the volumes and pages against
  the publishers' records.

The supplementary package contains twenty items: six written sections cited from the main text, and the
per-query result files that regenerate every number in Section 6.

'''


def main():
    # 1. the stale highlight
    h = io.open(HL, encoding='utf-8').read()
    n = h.count('six-point protocol')
    h = h.replace('A six-point protocol makes retrieval robustness claims interpretable',
                  'A nine-point protocol makes retrieval robustness claims interpretable')
    io.open(HL, 'w', encoding='utf-8', newline='\n').write(h)
    print('highlights: stale "six-point" corrected (%d)' % n)

    # the same claim in the sentence version, if present
    hv = os.path.join(PAPER, 'highlights_v2_sentences.txt')
    if os.path.exists(hv):
        s = io.open(hv, encoding='utf-8').read()
        n2 = len(re.findall(r'six-point', s))
        if n2:
            s = re.sub(r'six-point', 'nine-point', s)
            io.open(hv, 'w', encoding='utf-8', newline='\n').write(s)
        print('highlights_v2: stale references corrected (%d)' % n2)

    # 2. the cover letter
    c = io.open(CL, encoding='utf-8').read()
    if 'This is a revision' in c:
        print('cover letter already a revision letter')
    else:
        anchor = '## What the paper establishes'
        if anchor not in c:
            print('ABORT: cover letter anchor not found')
            return 1
        c = c.replace(anchor, REVISION_PARA + anchor, 1)
        c = c.replace('I am submitting the manuscript above for consideration as a research article in '
                      '*Information Processing & Management*.',
                      'I am resubmitting the manuscript above for consideration as a revised research '
                      'article in *Information Processing & Management*.')
        io.open(CL, 'w', encoding='utf-8', newline='\n').write(c)
        print('cover letter converted to a revision letter')

    check = io.open(CL, encoding='utf-8').read()
    print()
    print('cover letter words: %d' % len(check.split()))
    for probe, label in (('This is a revision', 'revision section'),
                         ('resubmitting', 'resubmission stated'),
                         ('16,999', 'current word count'),
                         ('37 per cent', 'reduction stated'),
                         ('Response to the Editor', 'points at the response'),
                         ('twenty items', 'supplementary described')):
        print('  %-26s %s' % (label, 'yes' if probe in check else 'NO'))

    h2 = io.open(HL, encoding='utf-8').read()
    print()
    print('highlights: six-point remaining = %d' % h2.count('six-point'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
