"""Run every verification script in the repository and report the ones that fail.

WHY THIS EXISTS RATHER THAN RUNNING THEM BY HAND

Checks accumulate over a revision and the list is easy to get wrong from memory: the last several rounds each
found a defect in work that had already passed the checks I happened to remember. Running all of them, and
reporting which fail rather than which I expected to be interesting, is the only way to know the state.

Each script is run in a subprocess with a timeout. A script that crashes counts as a failure, because a check
that cannot run is not a check that passed.
"""
import os
import re
import subprocess
import sys

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANALYSIS = os.path.join(P, 'analysis')

# scripts that read the artefacts and report on them, rather than generating content
CHECKS = [
    'presubmission_check.py',
    'audit_against_editor_letter.py',
    'check_content_integrity.py',
    'check_response_references.py',
    'list_table_captions.py',
    'measure_figure_type_size.py',
    'audit_figure_clipping.py',
    'audit_our_tables.py',
    'measure_sections.py',
    'verify_table_borders.py',
    'diagnose_heading_spacing.py',
    'check_paragraph_shape.py',
    'verify_all_figures.py',
    'check_reviewer_visible_files.py',
]

# wording that indicates a problem in a script's own output
# Match verdicts, not vocabulary. An earlier pattern included the bare words "clear", "mixes" and
# "ragged", which appear in the normal output of the table audit and in table headers, so four of six
# reported problems were false. A checker that cries wolf gets ignored.
BAD = re.compile(
    r'^(?:FAIL|MISSING|ORPHAN|OUTSIDE CARD|OVERLAP|TOUCHES A BORDER|ABORT|Traceback|'
    r'OVER by|ragged tables remaining: [1-9]|\s*- table \d+ (?:has ragged|column))'
    r'|RESULT: CHECK REQUIRED'
    r'|problems: [1-9]'
    r'|fail, \d+ fail'
    r'|check\(s\) missing',
    re.I | re.M)


def main():
    print('=== running every check in analysis/ that reports on the artefacts ===')
    print()
    failed, passed, skipped = [], [], []
    for name in CHECKS:
        p = os.path.join(ANALYSIS, name)
        if not os.path.exists(p):
            skipped.append(name)
            print('  %-34s absent' % name)
            continue
        try:
            r = subprocess.run([sys.executable, p], capture_output=True, text=True,
                               encoding='utf-8', errors='replace', timeout=900, cwd=P)
        except subprocess.TimeoutExpired:
            failed.append((name, 'timed out'))
            print('  %-34s TIMED OUT' % name)
            continue
        out = (r.stdout or '') + (r.stderr or '')
        hits = [l.strip() for l in out.split('\n') if BAD.search(l)]
        # a non-zero exit is a failure even if nothing matched the wording
        bad = r.returncode != 0 or hits
        if bad:
            failed.append((name, hits[:3] or ['exit %d' % r.returncode]))
            print('  %-34s PROBLEM (exit %d)' % (name, r.returncode))
            for h in hits[:4]:
                print('        %s' % h[:104])
        else:
            passed.append(name)
            print('  %-34s ok' % name)

    print()
    print('=== summary: %d ok, %d with problems, %d absent ==='
          % (len(passed), len(failed), len(skipped)))
    for name, why in failed:
        print('  %-34s %s' % (name, why[:80]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
