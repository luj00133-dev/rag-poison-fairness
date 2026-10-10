"""Add the one question the editor has to answer, and say which version is being submitted.

WHY THE LETTER HAS TO ASK

This decision is a pre-review desk decision: the editor's letter says the manuscript was stopped "before the
manuscript can be sent for formal review", so referees have not seen it and there is no earlier report to
follow. That makes the review model a live question for this submission rather than something inherited from
a previous round.

It matters because it decides which file is submitted and whether the code can be reached. The journal's
author guide does not state the model, and neither does the editor's letter. The two versions differ in one
respect that a reviewer would notice: the anonymized one withdraws the repository URL and says so. If the
journal reviews anonymously, submitting the named version discloses the author; if it does not, submitting
the anonymized version withholds the code from reviewers who are entitled to it.

So the letter names the version being submitted, states the reason, and asks. Asking costs one sentence;
guessing wrong costs either a disclosure the author did not intend or reviewers unable to check the results.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(P, 'paper', 'cover_letter.md')

ANCHOR = "## Declarations\n"

QUESTION = """## One question about the review model

I have submitted the **named** version of the manuscript, with the author's name, affiliation and the code
repository URL present, on the assumption that the journal reviews single anonymized. The author guide does
not state which model is used and the decision letter does not mention it, so I would be grateful if the
editorial office could confirm. An anonymized version was prepared as well, in which the repository URL is
withdrawn and the statement says the repository will be named in the final version; if the journal reviews
double anonymized, please use that file instead and I will supply the repository privately for the reviewers.
The code is otherwise unreachable during review, which is the reason for asking rather than choosing silently.

"""


def main():
    s = io.open(SRC, encoding='utf-8').read()
    if 'One question about the review model' in s:
        print('the question is already in the letter')
        return 0
    if ANCHOR not in s:
        print('ABORT: the Declarations heading was not found')
        return 1
    s = s.replace(ANCHOR, QUESTION + ANCHOR, 1)
    io.open(SRC, 'w', encoding='utf-8', newline='\n').write(s)
    print('added the review-model question (%d words now)' % len(s.split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
