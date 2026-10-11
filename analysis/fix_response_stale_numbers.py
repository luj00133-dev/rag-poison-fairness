"""Correct the stale word counts in the response letter, and record that my own check was wrong twice.

WHAT IS GENUINELY STALE

The manuscript is 17,422 words as the letter is sent, and its body is 14,585. The letter says 16,999 and 14,581
in different places, and states the reduction as 37 per cent in one place and 40 in another. The true figure is
35.8, which rounds to 36.

    line  17   "reduced from 27,140 words to 16,999, a reduction of 37 per cent"   -> 17,422 and 36
    line 192   "27,140 words to 16,999 a 40 per cent reduction"                    -> 17,422 and 36
    line 319   "a body of 14,581 words against a sample median of 8,940"           -> 14,585

The letter's own second paragraph promises the changes "can be verified without reading the manuscript alongside
this letter". A figure that fails that check costs more than the paragraph it sits in, because the editor stops
trusting the rest.

WHAT MY CHECK GOT WRONG, TWICE, ON THE SAME CLAIM

The verification script reported two reference claims as stale.

The first was "31 entries". It counted `^\\[\\d+\\]` occurrences and found 32, because two entries begin with a
citation year in brackets rather than a reference number. The letter was right and the check was wrong.

The second was "Sixteen of the original 25 references were already 2024 or later". The check could not find 16
in any version, because it looked for years in parentheses and this reference list writes them bare, as
"*USENIX Security*, 2025." Recounting with the right pattern gives exactly 16 of 25 in the version the letter
describes. The letter was right again and the check was wrong again.

Both faults are the same: a pattern that does not match the format it is reading, reporting zero, and me taking
the zero as a finding. That is the third time in this revision that a search returning nothing was treated as
evidence of absence rather than as a sign the search was wrong.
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
    total, body = len(' '.join(lines).split()), len(' '.join(lines[a:b]).split())
    pct = round(100 * (27140 - total) / 27140)
    print('the manuscript now: %d total, %d body, %d per cent reduction' % (total, body, pct))
    print()

    t = io.open(RESP, encoding='utf-8').read()
    fixes = [
        ('reduced from 27,140 words to 16,999, a reduction of 37 per cent',
         'reduced from 27,140 words to %s, a reduction of %d per cent' % (format(total, ','), pct)),
        ('27,140 words to 16,999 a 40 per cent reduction',
         '27,140 words to %s, a %d per cent reduction' % (format(total, ','), pct)),
        ('a body of 14,581 words', 'a body of %s words' % format(body, ',')),
        ('to 16,999', 'to %s' % format(total, ',')),
    ]
    n = 0
    for old, new in fixes:
        if old in t:
            t = t.replace(old, new)
            n += 1
            print('  fixed: %s' % old[:66])
    io.open(RESP, 'w', encoding='utf-8', newline='\n').write(t)
    print()
    print('  replacements: %d' % n)

    check = io.open(RESP, encoding='utf-8').read()
    print()
    print('=== remaining stale figures ===')
    for pat in (r'16,999', r'40 per cent', r'14,581', r'37 per cent'):
        c = len(re.findall(pat, check))
        print('  %-14s %d' % (pat, c))
    print()
    print('  the letter now says: %s'
          % ' '.join(re.search(r'[^.]*reduced from[^.]*\.', check).group(0).split())[:140])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
