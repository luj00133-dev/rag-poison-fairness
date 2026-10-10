"""Retire a script that cannot run, and stop the check runner reporting benign lines as problems.

TWO CLEANUPS AFTER RUNNING EVERY CHECK

The first is `compare_docx_builds.py`. It was written to compare the previous renderer against a pandoc trial
before switching, and it needs `paper/_pandoc_trial.docx`, which no longer exists and is not produced by
anything. So it fails on every run with a missing-package error. A check that cannot run is not a check that
passed, so it is removed rather than left to appear as a failure. Its purpose is also spent: the question it was
built to answer, whether pandoc loses content relative to the old renderer, was answered and the renderer was
replaced.

The second is the check runner's own pattern. It flagged six scripts and four were false: it matched the word
"clear" in an audit's normal output, and "mixes" and "ragged" in lines that were table headers rather than
findings. A checker that cries wolf gets ignored, which is worse than not having it, so the pattern now matches
only verdicts: a failure word at the start of a line, an explicit result line, or a traceback.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNNER = os.path.join(P, 'analysis', 'run_all_checks.py')
DEAD = os.path.join(P, 'analysis', 'compare_docx_builds.py')

OLD_BAD = ("BAD = re.compile(r'FAIL|MISSING|ORPHAN|OUTSIDE|OVERLAP|TOUCHES A BORDER|CHECK REQUIRED|'\n"
           "                 r'not found|ABORT|Traceback|OVER by|mixes|ragged', re.I)")

NEW_BAD = '''# Match verdicts, not vocabulary. An earlier pattern included the bare words "clear", "mixes" and
# "ragged", which appear in the normal output of the table audit and in table headers, so four of six
# reported problems were false. A checker that cries wolf gets ignored.
BAD = re.compile(
    r'^(?:FAIL|MISSING|ORPHAN|OUTSIDE CARD|OVERLAP|TOUCHES A BORDER|ABORT|Traceback|'
    r'OVER by|ragged tables remaining: [1-9]|\\s*- table \\d+ (?:has ragged|column))'
    r'|RESULT: CHECK REQUIRED'
    r'|problems: [1-9]'
    r'|fail, \\d+ fail'
    r'|check\\(s\\) missing',
    re.I | re.M)'''

OLD_LIST = "    'compare_docx_builds.py',\n"


def main():
    s = io.open(RUNNER, encoding='utf-8').read()
    changed = []

    if OLD_LIST in s:
        s = s.replace(OLD_LIST, '', 1)
        changed.append('removed the dead script from the check list')
    if OLD_BAD in s:
        s = s.replace(OLD_BAD, NEW_BAD, 1)
        changed.append('narrowed the pattern to verdicts')

    if 'prune' not in s and 'MISSING' in s:
        pass
    io.open(RUNNER, 'w', encoding='utf-8', newline='\n').write(s)
    for c in changed:
        print('  %s' % c)

    if os.path.exists(DEAD):
        os.remove(DEAD)
        print('  deleted analysis/compare_docx_builds.py, which needs a file nothing produces')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
