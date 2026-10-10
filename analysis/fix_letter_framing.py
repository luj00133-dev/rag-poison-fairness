"""Correct the response letter's framing, now that the decision letter is available.

WHAT THE LETTER ACTUALLY IS

It is not a revise-and-resubmit following refereeing. The editor writes that he "had the opportunity to
review your manuscript" himself and that the changes must be addressed "before the manuscript can be
sent for formal review". So this is a pre-review editorial decision: no referees have seen the paper
and no reports exist. It is signed by the Editor-in-Chief.

Two consequences for the response letter, and the current draft gets both slightly wrong:

  * it opens "the invitation to revise and resubmit", which is the language of a post-review decision.
    The accurate description is that the editor asked for changes before the manuscript can go to
    formal review;
  * it refers to "the reviewers" in one place, when in this round there are none. The comments are the
    editor's.

WHAT THE LETTER ASKS FOR THAT THE DRAFT ALREADY SATISFIES

The response must be "detailed (and titled as) Response to the Editor", detailed to the point where the
editor "should not have to look at your manuscript". The draft is titled exactly that and runs to about
3,500 words with a location and a number for every change, which is the standard the letter sets.

The letter also asks, for each submission, that the author accept at least two review invitations. That
is an undertaking rather than a document, and it belongs in the letter so the editor sees it
acknowledged.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LET = os.path.join(P, 'paper', 'Response_to_the_Editor.md')

OLD_OPEN = ('We thank the Editor for a detailed assessment and for the invitation to revise and '
            'resubmit. The comments identified real weaknesses, including three we had not seen, and '
            'they have changed the manuscript substantially rather than cosmetically.')

NEW_OPEN = ('We thank the Editor-in-Chief for a detailed assessment and for the opportunity to revise '
            'the manuscript before it goes to formal review. The comments identified real weaknesses, '
            'including three we had not seen, and they have changed the manuscript substantially '
            'rather than cosmetically. We also note the request that authors accept at least two '
            'review invitations for the journal, and we will do so.')


def main():
    s = io.open(LET, encoding='utf-8').read()
    n = s.count(OLD_OPEN)
    print('opening anchor found: %d' % n)
    if n == 1:
        s = s.replace(OLD_OPEN, NEW_OPEN, 1)

    # the one place that refers to reviewers, in a round where the comments are the editor's
    fixes = [
        ('and we would welcome specific passages from the reviewers if any remain difficult to read',
         'and we would welcome specific passages from the editor or referees if any remain difficult '
         'to read'),
        ('We would welcome specific passages from the reviewers if any remain difficult to read',
         'We would welcome specific passages from the editor or referees if any remain difficult to '
         'read'),
    ]
    for old, new in fixes:
        if old in s:
            s = s.replace(old, new, 1)
            print('fixed reviewer reference: %s' % old[:56])

    io.open(LET, 'w', encoding='utf-8', newline='\n').write(s)

    check = io.open(LET, encoding='utf-8').read()
    print()
    print('--- verified ---')
    print('  says Editor-in-Chief       : %s' % ('Editor-in-Chief' in check))
    print('  says before formal review  : %s' % ('before it goes to formal review' in check))
    print('  acknowledges review duty   : %s' % ('at least two review invitations' in check))
    print('  "revise and resubmit" gone : %s' % ('invitation to revise and resubmit' not in check))
    print('  still titled correctly     : %s'
          % check.lstrip().startswith('# Response to the Editor'))
    print('  words                      : %d' % len(check.split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
