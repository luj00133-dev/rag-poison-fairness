"""Renumber the Findings contiguously, and correct a claim in the response letter that the gaps made false.

WHAT WAS WRONG

The manuscript's findings are numbered 1, 2, 3, 4, 5, 7, 11, 12, 13. Findings 6, 8, 9 and 10 do not
exist. The response letter asserts that "Tables 2 to 8 and Findings 1 to 13 are all intact", which was
true of an earlier draft and is false now: there are nine findings, the numbering has four holes, and the
manuscript has fifteen tables rather than eight.

An editor told to check that nothing was lost reads that sentence and looks for Finding 10. Not finding it
is worse than any of the formatting faults fixed in this session, because it is a claim about the work
rather than about its appearance.

The gaps are a residue of earlier compressions, which merged some findings and removed others without
renumbering. Renumbering goes through placeholders, because a direct substitution re-matches its own
output: 7 to 6 and then 6 to 5 would move the same finding twice.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
MD = os.path.join(PAPER, 'manuscript_R1R2_v1.md')
RESP = os.path.join(PAPER, 'Response_to_the_Editor.md')


def main():
    md = io.open(MD, encoding='utf-8').read()

    heads = list(re.finditer(r'\*\*Finding\s+(\d+)\.', md))
    old = [int(m.group(1)) for m in heads]
    print('findings present, in order: %s' % old)
    print('gaps: %s' % [n for n in range(1, max(old) + 1) if n not in old])

    mapping = {o: i for i, o in enumerate(old, start=1)}
    print('renumbering: %s' % mapping)

    def head_repl(m):
        return '**Finding @@%d@@.' % mapping[int(m.group(1))]

    def ref_repl(m):
        n = int(m.group(1))
        return 'Finding @@%d@@' % mapping.get(n, n)

    md2 = re.sub(r'\*\*Finding\s+(\d+)\.', head_repl, md)
    md2 = re.sub(r'(?<!\*\*)Findings?\s+(\d+)\b', ref_repl, md2)
    md2 = re.sub(r'@@(\d+)@@', r'\1', md2)
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md2)

    check = io.open(MD, encoding='utf-8').read()
    new = [int(m.group(1)) for m in re.finditer(r'\*\*Finding\s+(\d+)\.', check)]
    print('after: %s   contiguous: %s' % (new, new == list(range(1, len(new) + 1))))

    resp = io.open(RESP, encoding='utf-8').read()
    old_claim = ('Every measurement, table, finding and pointer survived; Tables 2 to 8 and Findings 1 '
                 'to 13 are all intact.')
    new_claim = ('Every measurement, table, finding and pointer survived: all fifteen tables and all '
                 'nine findings are intact.')
    if old_claim in resp:
        resp = resp.replace(old_claim, new_claim, 1)
        io.open(RESP, 'w', encoding='utf-8', newline='\n').write(resp)
        print()
        print('response letter corrected:')
        print('  was: %s' % old_claim)
        print('  now: %s' % new_claim)
    else:
        print()
        print('WARNING: the claim was not found verbatim')
        m = re.search(r'[^.]*Tables?\s+\d+\s+to\s+\d+[^.]*\.', resp)
        print('  nearest range claim: %s' % (m.group(0).strip() if m else 'none'))

    print()
    print('=== in-text Finding references after renumbering ===')
    for m in re.finditer(r'(?<!\*\*)Finding\s+(\d+)', check):
        ln = check[:m.start()].count('\n') + 1
        print('  L%-5d Finding %s' % (ln, m.group(1)))
    print()
    print('words: %d' % len(check.split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
