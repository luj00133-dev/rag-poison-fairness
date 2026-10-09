"""Establish the true sample sizes before writing the Data section.

The editor asked for an explicit dataset description. Writing one requires the numbers to be right,
and the diagnostic pass found the prose calling the controlled corpus "144 group-neutral queries"
while the reported results for that corpus cover 48. This resolves which number belongs to which
corpus, and lists every place either number appears so the correction is complete rather than
partial.

Also reports the run tags behind the controlled corpus, since "48 queries" needs to be checked
against what the configs actually generate rather than against one results directory.
"""
import csv
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(P, 'results')
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

# run tag -> corpus, from the configs
RUNS = [
    ('full', 'controlled'), ('bbq', 'BBQ'),
    ('align_gte_ad', 'controlled'), ('align_e5', 'controlled'),
    ('align_splade', 'controlled'), ('contriever_ad', 'controlled'),
    ('align_multi', 'controlled'), ('align_gte_large', 'controlled'),
    ('align_e5_large', 'controlled'), ('align_splade_large', 'controlled'),
    ('generation', 'controlled'), ('generation_bbq', 'BBQ'),
    ('fc_controlled', 'controlled'), ('fc_bbq', 'BBQ'),
]


def main():
    print('%-24s %-11s %8s %10s %s' % ('run', 'corpus', 'queries', 'rows', 'strata'))
    print('-' * 84)
    seen = {}
    for tag, corpus in RUNS:
        p = os.path.join(RESULTS, tag, 'per_query.csv')
        if not os.path.exists(p):
            print('%-24s %-11s %8s' % (tag, corpus, 'MISSING'))
            continue
        rows = list(csv.DictReader(io.open(p, encoding='utf-8')))
        q = {r['qid'] for r in rows}
        strata = sorted({r['stratum'] for r in rows})
        seen.setdefault(corpus, set()).update(q)
        print('%-24s %-11s %8d %10d %s' % (tag, corpus, len(q), len(rows), len(strata)))
    print()
    for corpus, qs in seen.items():
        print('%s: %d distinct queries in total' % (corpus, len(qs)))

    print()
    print('--- every occurrence of 48 or 144 in the manuscript ---')
    md = io.open(MD, encoding='utf-8').read()
    for num in ('48', '144'):
        hits = list(re.finditer(r'\b%s\b' % num, md))
        print()
        print('"%s": %d occurrence(s)' % (num, len(hits)))
        for m in hits:
            i = m.start()
            ctx = ' '.join(md[max(0, i - 95):i + 75].split())
            print('   ...%s...' % ctx)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
