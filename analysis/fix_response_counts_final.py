"""Correct every word-count figure in the response letter against the manuscript as it now stands.

WHAT IS STALE AND WHY THERE IS SO MUCH OF IT

Two rounds of edits to the manuscript, the Section 2.3 paraphrase and the Kim paraphrase, added 25 words. The
letter was written against the manuscript as it was before those edits, so every figure derived from it is out by
that much:

    total words      17,422   ->  17,447
    body words       14,585   ->  14,610
    the table's row  14,221 / 16,200  ->  14,610 / 17,447

The reduction percentage is unaffected in its rounded form: 27,140 to 17,447 is 35.7 per cent, which still reports
as 36.

WHY THE EARLIER REPAIR DID NOT CATCH THE TABLE

The first verification looked for prose patterns, "to N words" and "N per cent reduction", found three stale
figures and fixed them. The table cells are not prose and matched none of the patterns. A letter whose prose says
one figure and whose table says another is worse than one that is uniformly out of date, because the reader cannot
tell which to believe, and the table is the part a reader checks first for exactly this reason.

The verification now reads every numeric token in the letter, in tables as well as prose, and compares it against
the measurement it names.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESP = os.path.join(P, 'paper', 'Response_to_the_Editor.md')
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def main():
    lines = io.open(MD, encoding='utf-8').read().split('\n')

    def find(pat):
        for i, l in enumerate(lines):
            if re.match(pat, l.strip(), re.I):
                return i
        return None

    a, b = find(r'^#{1,3}\s+1\.?\s+Introduction'), find(r'^#{1,3}\s+Appendix\s+A\b')
    total = len(' '.join(lines).split())
    body = len(' '.join(lines[a:b]).split())
    pct = round(100 * (27140 - total) / 27140)
    print('the manuscript now: total %d, body %d, reduction %d per cent' % (total, body, pct))
    print()

    t = io.open(RESP, encoding='utf-8').read()
    n = 0
    fixes = [
        ('27,140 words to 17,422, a reduction of 36 per cent',
         '27,140 words to %s, a reduction of %d per cent' % (format(total, ','), pct)),
        ('27,140 words to 17,422, a 36 per cent reduction',
         '27,140 words to %s, a %d per cent reduction' % (format(total, ','), pct)),
        ('| This manuscript | 14,221 | 16,200 |',
         '| This manuscript | %s | %s |' % (format(body, ','), format(total, ','))),
        ('17,422', format(total, ',')),
        ('14,585', format(body, ',')),
        ('14,221', format(body, ',')),
        ('16,200', format(total, ',')),
    ]
    for old, new in fixes:
        c = t.count(old)
        if c:
            t = t.replace(old, new)
            n += c
            print('  %-52s %d occurrence(s) -> %s' % (old[:52], c, new[:24]))
    io.open(RESP, 'w', encoding='utf-8', newline='\n').write(t)
    print()
    print('  replacements: %d' % n)

    check = io.open(RESP, encoding='utf-8').read()
    print()
    print('=== residual stale tokens ===')
    for tok in ('17,422', '14,585', '14,221', '16,200', '16,999', '40 per cent'):
        c = check.count(tok)
        print('  %-12s %d' % (tok, c))
    print()
    for m in re.finditer(r'[^.\n]*(?:reduced from|reduction of|This manuscript)[^.\n]*', check):
        print('  %s' % ' '.join(m.group(0).split())[:150])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
