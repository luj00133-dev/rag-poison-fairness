"""Correct the response letter's claim about how much survived, which the renumbering made false.

The sentence is wrapped across two lines in the source, so a literal match failed:

    Every measurement, table, finding and pointer survived; Tables 2 to 8 and Findings 1
    to 13 are all intact.

The manuscript now has fifteen tables and nine findings, with contiguous numbering, so the claim is
rewritten to say what is true. This is a correction of a factual statement about the work rather than a
wording preference: an editor who reads "Findings 1 to 13" and counts nine has found a discrepancy.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESP = os.path.join(P, 'paper', 'Response_to_the_Editor.md')


def main():
    resp = io.open(RESP, encoding='utf-8').read()

    pat = re.compile(r'Every\s+measurement,\s+table,\s+finding\s+and\s+pointer\s+survived;\s*'
                     r'Tables\s+2\s+to\s+8\s+and\s+Findings\s+1\s*\n?\s*to\s+13\s+are\s+all\s+intact\.',
                     re.S)
    m = pat.search(resp)
    if not m:
        print('claim not found; the letter may already be correct')
        mm = re.search(r'[^.]*Tables?\s+\d+\s+to\s+\d+[^.]*\.', resp, re.S)
        print('nearest: %s' % (' '.join(mm.group(0).split()) if mm else 'none'))
        return 1

    new = ('Every measurement, table, finding and pointer survived: all fifteen tables and all nine '
           'findings are intact, with contiguous numbering.')
    resp = resp[:m.start()] + new + resp[m.end():]
    io.open(RESP, 'w', encoding='utf-8', newline='\n').write(resp)

    print('was: %s' % ' '.join(m.group(0).split()))
    print('now: %s' % new)
    print()

    # verify no other stale range claims remain
    check = io.open(RESP, encoding='utf-8').read()
    print('=== remaining numeric range claims about tables and findings ===')
    found = False
    for mm in re.finditer(r'[^.]*\b(?:Tables?|Findings?)\s+\d+\s*(?:to|through|and)\s*\d+[^.]*\.',
                          check, re.S):
        print('  %s' % ' '.join(mm.group(0).split())[:130])
        found = True
    if not found:
        print('  none')
    print()
    print('words: %d' % len(check.split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
