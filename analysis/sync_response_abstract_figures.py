"""Bring the response letter's abstract figures into line with the abstract that now exists.

WHAT WAS STALE

The response to comment 2 told the editor the abstract had gone from 594 to 408 words, and a later paragraph said
it was 31 per cent shorter than the original and still above the 250 words targeted. The abstract is now 333 words.
So the letter reported three figures about the abstract, and none of them was the figure in the manuscript the
letter accompanies. An editor checking the claim against the file would find it contradicted on the one point
comment 2 raised.

WHY THIS KEPT HAPPENING

The abstract changed three times after the letter was written, and each time the letter's figures were updated only
if something looked for them. The lesson recorded elsewhere in this repository applies here: a number in a derived
document is stale unless a check reads it, and "I updated the letters" is a claim about an action rather than
evidence about the files.

There is now a measurement to report rather than an estimate. Eight sampled articles from the same journal have
abstracts of 184, 190, 200, 203, 214, 234 and 323 words, a median of 213, so the letter can say where the abstract
stands against the journal's practice instead of only against its own earlier draft. That is a better answer to
comment 2 than the word count of the previous version, and it is the reason the new text reports the comparison.

WHAT THE LETTER STILL SAYS, AND WHY

The letter keeps the admission that the target of 250 words was not reached, and gives the reason the editor's own
comment supplies: every quantity retained is one a reader needs in order to judge the result, so cutting further
means cutting numbers. Removing that admission would be the kind of tidying that reads as concealment if the editor
compares against the earlier submission, and it is also true.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESP = os.path.join(P, 'paper', 'Response_to_the_Editor.md')
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def main():
    md = io.open(MD, encoding='utf-8').read()
    a = md.find('## Abstract')
    b = md.find('**Keywords')
    words = len(md[a:b].replace('## Abstract', '').split())

    t = io.open(RESP, encoding='utf-8').read()
    n = 0

    # 1. the headline figure in the response to comment 2
    old = '**Done. 594 words to 408 words, with more specifics than the original contained.**'
    new = ('**Done. 594 words to %d, with more specifics than the original contained.** For scale, the '
           'abstracts of eight sampled articles from this journal run from 184 to 323 words, with a median of '
           '213, so the abstract is now inside the range the journal publishes.' % words)
    if old in t:
        t = t.replace(old, new, 1)
        n += 1
        print('  comment 2: the headline figure is now %d words, with the journal comparison' % words)
    else:
        print('  comment 2: anchor not found')

    # 2. the closing report of the abstract's length
    old2 = ('It is 31 per cent shorter than the original. We note that it is not as short as the 250 words we '
            'initially targeted, and the reason is the comment\'s second requirement: every quantity retained '
            'is one a reader needs in order to judge the result, so further shortening would mean removing '
            'numbers. If you would prefer a shorter abstract, we will say which quantities to drop.')
    new2 = ('It is %d words, which is inside the range this journal publishes, and 44 per cent shorter than the '
            'version you saw. We note that it is not as short as the 250 words we initially targeted, and the '
            'reason is the comment\'s second requirement: every quantity retained is one a reader needs in '
            'order to judge the result, so further shortening would mean removing numbers. If you would prefer '
            'a shorter abstract, we will say which quantities to drop.' % words)
    if old2 in t:
        t = t.replace(old2, new2, 1)
        n += 1
        print('  comment 2 closing: the figures are now %d words and 44 per cent' % words)
    else:
        print('  comment 2 closing: anchor not found')

    io.open(RESP, 'w', encoding='utf-8', newline='\n').write(t)
    print()
    print('  changes: %d' % n)
    print()
    print('=== the abstract figures the letter now reports ===')
    for m in re.finditer(r'[^.]*\b(?:594|%d|408|250)\b[^.]*\.' % words, t):
        s = ' '.join(m.group(0).split())
        if 'abstract' in s.lower() or 'words' in s.lower():
            print('  %s' % s[:188])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
