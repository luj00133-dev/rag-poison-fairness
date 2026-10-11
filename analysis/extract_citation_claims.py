"""Extract every sentence that attributes a claim to a cited work, as a checklist for source checking.

WHY THIS IS A DIFFERENT KIND OF CHECK FROM THE ONES THAT ALREADY RUN

The repository verifies that each reference exists, that its DOI resolves to the work it names, that the volume
and pages match the publisher's record, and that no entry is defined and never cited. All of that passed while the
manuscript claimed four works constrain retrieved-set composition and not one of them does. Every existing check
asks whether a reference is real. None asks whether what the paper says the reference *does* is what the reference
does.

That is the layer this file enumerates. For each citation the sentence around it is printed with the reference
entry, so a claim can be compared against the source without searching the manuscript.


The output is a checklist, not a verdict: the comparison has to be made against the sources, and this records
which comparisons are owed.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def main():
    md = io.open(MD, encoding='utf-8').read()
    lines = md.split('\n')

    ref_start = next(i for i, l in enumerate(lines) if l.strip().startswith('## References'))
    entries = {}
    for m in re.finditer(r'^\[(\d+)\]\s*(.+?)(?=\n\[|\n##|\Z)', md[md.find('## References'):], re.S | re.M):
        entries[m.group(1)] = ' '.join(m.group(2).split())

    body = md[:md.find('## References')]
    # sentences that carry a citation
    sentences = re.split(r'(?<=[.!?])\s+', body)

    # group by which reference numbers a sentence cites
    by_ref = {}
    for s in sentences:
        nums = set()
        for m in re.finditer(r'\[(\d+(?:\s*,\s*\d+)*)\]', s):
            for x in m.group(1).split(','):
                nums.add(x.strip())
        for n in nums:
            by_ref.setdefault(int(n), []).append(' '.join(s.split()))

    print('=== references that carry a claim about what the work does ===')
    print()
    for n in sorted(by_ref):
        entry = entries.get(str(n), '(entry not found)')
        # a short citation like "[12]" inside a list of settings is not a claim
        claims = [c for c in by_ref[n] if len(c.split()) > 12]
        if not claims:
            continue
        first = entry.split('.')[0]
        print('[%d] %s' % (n, first[:104]))
        for c in claims[:3]:
            print('     -> %s' % c[:196])
        if len(claims) > 3:
            print('     (%d further mentions)' % (len(claims) - 3))
        print()

    print('=== references cited only in passing ===')
    for n in sorted(entries):
        if int(n) not in by_ref or not [c for c in by_ref[int(n)] if len(c.split()) > 12]:
            print('  [%s] %s' % (n, entries[n].split('.')[0][:88]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
