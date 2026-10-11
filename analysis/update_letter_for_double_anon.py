"""Replace the review-model question with a statement, now that the journal states the model.

WHAT CHANGED

The cover letter asked the editorial office which review model the journal uses, because neither the decision
letter nor the author guide said. The journal's peer review page does say: "This journal follows a double
anonymized review process."

So the question is answered and the submission changes. The anonymized manuscript is the one to submit, not the
named one, and the supplementary archive goes with it in its withheld form. The letter said the named version had
been submitted and asked which to use; that is now wrong in its first clause as well as unnecessary in its
second.

WHAT THE LETTER SAYS INSTEAD

That the submission is prepared for double anonymized review: the manuscript carries no author details, the
repository location is withheld from the manuscript and the supplementary archive, and the named versions are in
the title page and this letter, which reviewers do not receive. It also offers the repository privately if the
editor prefers the reviewers to have it during review, since the code the results rest on is otherwise reachable
only after acceptance.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(P, 'paper', 'cover_letter.md')
RENDER = os.path.join(P, 'analysis', 'render_cover_letter.py')

OLD_HEAD = '## One question about the review model'
NEW_SECTION = """## Preparation for double anonymized review

The submission is prepared for the double anonymized review this journal uses. The manuscript carries no author
names, affiliations or repository location, the supplementary archive is provided in a form that withholds the
repository, and the code is otherwise described in the manuscript so that the results can be read without it. The
named title page and this letter carry the author details and are not sent to reviewers.

If the editor would prefer the reviewers to have the repository during review, I will provide the location
directly and can make a read-only copy available; the results rest on that code, and I would rather the reviewers
could reach it than not.

"""


def main():
    s = io.open(SRC, encoding='utf-8').read()
    i = s.find(OLD_HEAD)
    if i < 0:
        print('the old question section was not found; it may already be replaced')
    else:
        # the section runs to the next heading
        j = s.find('\n## ', i + 1)
        j = j if j > 0 else len(s)
        s = s[:i] + NEW_SECTION + s[j:]
        io.open(SRC, 'w', encoding='utf-8', newline='\n').write(s)
        print('the question is replaced by a statement of how the submission is prepared')

    # the claim list must track the new section, or the three forms can drift
    r = io.open(RENDER, encoding='utf-8').read()
    if 'double anonymized' not in r:
        r = r.replace("'Response to the Editor',", "'Response to the Editor', 'double anonymized',", 1)
        io.open(RENDER, 'w', encoding='utf-8', newline='\n').write(r)
        print('claim list now checks for the anonymisation statement')

    check = io.open(SRC, encoding='utf-8').read()
    print()
    print('  words: %d' % len(check.split()))
    for m in re.finditer(r'^## .*$', check, re.M):
        print('  %s' % m.group(0))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
