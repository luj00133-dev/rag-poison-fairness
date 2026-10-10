"""Close the remaining punctuation and front-matter items from the polish pass.

FOUR EM DASHES, EACH WITH A DIFFERENT CORRECT REPLACEMENT

  * "the natural choice, and the one used for R1 — **cannot detect an R2 attack**": the dash separates
    the subject from its verb. A pair of commas would make the subject unreadable, so the aside becomes
    parentheses.
  * "from 0.022 to 0.978 — which is independent confirmation": a non-restrictive relative clause takes
    a comma.
  * "the scale check of Supplementary S15 — the encoders GTE-base ...": the dash introduces a list, so
    it becomes a colon.
  * "is **0.0000** — 90% of legitimate passages are retrieved by *no* query": two independent clauses,
    so it becomes a full stop and the second sentence stands on its own.

THE STALE HIGHLIGHT IN THE FRONT MATTER

The front-matter block carries an HTML comment holding the highlights as entered in the submission
system. It is excluded from the Word build, so it is not visible to the editor, but it still describes
the reporting protocol as six points where the paper now gives nine. A comment that contradicts the
manuscript is a trap for the next reader of the source, so it is corrected.

THE PAGE RANGE

One reference gives a page range with a double hyphen, which renders as two hyphens in Word rather
than an en dash. That is a typographic fault rather than a data one, but the range is a citation detail
and should read correctly.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

DASH_EDITS = [
    ('A per-query clean reference, the natural choice, and the one used for R1 \u2014 '
     '**cannot detect an R2 attack**',
     'A per-query clean reference (the natural choice, and the one used for R1) '
     '**cannot detect an R2 attack**'),
    ('changes by 0.007 across a composition swing from 0.022 to 0.978 \u2014 which is independent '
     'confirmation',
     'changes by 0.007 across a composition swing from 0.022 to 0.978, which is independent '
     'confirmation'),
    ('the scale check of Supplementary S15 \u2014 the encoders GTE-base [5]',
     'the scale check of Supplementary S15: the encoders GTE-base [5]'),
    ('is **0.0000** \u2014 90% of legitimate passages are retrieved by *no* query',
     'is **0.0000**. Ninety per cent of legitimate passages are retrieved by *no* query'),
]


def prose_only(md):
    out, in_code = [], False
    for line in md.split('\n'):
        s = line.strip()
        if s.startswith('```'):
            in_code = not in_code
            continue
        if in_code or s.startswith(('|', '!')):
            continue
        out.append(line)
    return '\n'.join(out)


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
    before = prose_only(md).count('\u2014')
    nums_before = sorted(re.findall(r'\b\d+\.\d{2,4}\b', md))
    print('em dashes before: %d' % before)

    applied = 0
    for old, new in DASH_EDITS:
        sq, idx = squash(md)
        o = squash(old)[0]
        pos = sq.find(o)
        if pos < 0:
            print('  NOT FOUND: %s' % o[:64])
            continue
        if sq.find(o, pos + 1) >= 0:
            print('  AMBIGUOUS: %s' % o[:64])
            continue
        md = md[:idx[pos]] + new + md[idx[pos + len(o) - 1] + 1:]
        applied += 1
        print('  fixed: %s' % o[:68])
    print('applied: %d of %d' % (applied, len(DASH_EDITS)))

    # the stale highlight in the front-matter comment
    n = md.count('A six-point protocol makes retrieval robustness claims interpretable')
    md = md.replace('A six-point protocol makes retrieval robustness claims interpretable',
                    'A nine-point protocol makes retrieval robustness claims interpretable')
    print('front-matter highlight corrected: %d' % n)

    # the page range typography
    m = re.search(r'(\d+)--(\d+)', md)
    if m:
        md = md[:m.start()] + '%s\u2013%s' % (m.group(1), m.group(2)) + md[m.end():]
        print('page range %s--%s -> en dash' % (m.group(1), m.group(2)))

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    check = io.open(MD, encoding='utf-8').read()
    nums_after = sorted(re.findall(r'\b\d+\.\d{2,4}\b', check))
    print()
    print('em dashes after : %d' % prose_only(check).count('\u2014'))
    print('decimal figures : %d -> %d' % (len(nums_before), len(nums_after)))
    lost = sorted({x for x in nums_before if nums_before.count(x) > nums_after.count(x)})
    print('figures lost    : %s' % (lost[:10] or 'none'))
    print('six-point gone  : %s' % ('six-point' not in check))
    print('words           : %d' % len(check.split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
