"""Update the pre-submission report now that the review model is known.

Two lines in it are out of date.

The first is the review model itself, which it lists as unverified. The journal's peer review page states that it
reviews double anonymized, so this is no longer an open question and should not be reported as one: an unverified
item that has in fact been resolved makes the whole list look unreliable.

The second is the figure count, which the anonymized-file check and the length line still describe in terms of
the previous state. The supplementary archive check already accounts for the anonymous archive, so what remains is
to make the report agree with the package that is actually being submitted.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = os.path.join(P, 'analysis', 'presubmission_check.py')


def main():
    s = io.open(CHECK, encoding='utf-8').read()
    n = 0

    # the review model is resolved, not unverified
    old = ("    check('IP&M review model is single or double anonymized', None,\n"
           "          'not stated in the editor letter or the author guide')")
    new = ("    # Resolved: the journal's peer review page states that it reviews double anonymized. The\n"
           "    # submission therefore uses the anonymized manuscript and the anonymized supplementary\n"
           "    # archive, and the author details sit in the title page and the cover letter.\n"
           "    check('prepared for double anonymized review', True,\n"
           "          'journal states double anonymized; anonymized files are the ones to upload')")
    if old in s:
        s = s.replace(old, new, 1)
        n += 1

    # the figure count moved from five to six
    s2 = re.sub(r"the two figures and fifteen tables", "the six figures and fifteen tables", s)
    if s2 != s:
        s = s2
        n += 1

    io.open(CHECK, 'w', encoding='utf-8', newline='\n').write(s)
    print('updated %d item(s)' % n)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
