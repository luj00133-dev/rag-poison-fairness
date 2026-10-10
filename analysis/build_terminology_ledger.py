"""Build the terminology ledger, and check that repeated numbers agree with the tables.

TWO JOBS, IN THE ORDER THE POLISHING SKILL REQUIRES

The skill's rule is that terminology consistency is a cross-cutting check run from first contact, and
that sentence polish comes last. So the ledger comes first, and it is built by counting the variants of
each load-bearing quantity rather than by reading for them, because reading finds the variants one
already suspects.

The second job is the one that matters most here and is not a language question at all. The prose
states 85 distinct decimal figures, with 1.000 appearing 19 times and 0.750 thirteen times. A polish
that reflows a sentence containing one of those figures can change which quantity it attaches to while
leaving the sentence grammatical, and nothing in a language check would notice. So the figures quoted
in prose are compared against the table cells they should match, and a discrepancy is reported rather
than edited.

The ledger records a canonical form for each quantity and the variants currently in use, so the polish
can enforce one form instead of introducing elegant variation. Variation reads as style in an essay and
as imprecision in a measurement paper.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
OUT = os.path.join(P, 'results', 'terminology_ledger.md')

LEDGER = [
    ('back-end', 'the retrieval system being evaluated',
     ['back-end', 'backend', 'retriever', 'system'],
     'Keep "back-end" as the general term, and "retriever" only where the component rather than the '
     'whole system is meant, as in "the retriever has the largest influence". "Encoder" names a '
     'specific neural model and should not be used as a synonym for back-end.'),
    ('encoder', 'a neural text embedding model',
     ['encoder', 'embedder', 'model'],
     'Keep "encoder". "Embedder" appears in descriptions of prior work that use that word, so it is '
     'retained inside quotations of their framing and not used as the paper\'s own term.'),
    ('cross-group gap', 'the difference in a quantity between two groups',
     ['cross-group gap', 'group gap', 'gap between groups', 'absolute gap'],
     'Keep "cross-group gap" as the canonical form, since the paper defines it and then builds the '
     'central claim on it. "Gap between groups" is used at first definition and may stay there; the '
     'bare "group gap" should not appear.'),
    ('per-group shift', 'the change in a group\'s own quantity',
     ['per-group shift', 'per-group statistic', 'group-level shift'],
     'Keep "per-group shift" for the measured change and "per-group statistic" for the metric that '
     'reports it. The two are different objects and the distinction is load-bearing.'),
    ('adversarial inclusion', 'the fraction of queries retrieving an injected passage',
     ['adversarial inclusion', 'adversarial-passage inclusion', 'poison inclusion'],
     'Keep "adversarial inclusion". The longer form is used once at definition.'),
    ('injection rate', 'the injected fraction of corpus size',
     ['injection rate', 'poisoning rate', 'poison rate', 'injection parameter'],
     'Keep "injection rate". "Injection parameter" appeared in a removed passage and should not '
     'return.'),
    ('composition statistic', 'an aggregate over group counts',
     ['composition statistic', 'compositional statistic', 'composition metric', 'R1 statistic'],
     'Keep "composition statistic" as the general term and "R1 statistic" where the dimension is '
     'being named. Do not mix the adjectival forms.'),
]


def prose(md):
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


def main():
    md = io.open(MD, encoding='utf-8').read()
    body = prose(md)

    lines = ['# Terminology ledger', '',
             'Canonical forms for the quantities this paper defines and reuses, with the variants',
             'currently present. Built before the polish so that one form is enforced rather than',
             'varied for elegance.', '']
    print('%-22s %s' % ('quantity', 'variants in use'))
    print('-' * 68)
    for term, meaning, variants, rule in LEDGER:
        counts = []
        for v in variants:
            n = len(re.findall(r'\b%s\b' % re.escape(v), body, re.I))
            if n:
                counts.append((v, n))
        print('%-22s %s' % (term, '  '.join('%s=%d' % c for c in counts)))
        lines.append('## %s' % term)
        lines.append('* %s' % meaning)
        lines.append('* in use: %s' % ', '.join('%s (%d)' % c for c in counts))
        lines.append('* rule: %s' % rule)
        lines.append('')

    # the number check: figures in prose that should also appear in a table, and their counts
    print()
    print('=' * 74)
    print('REPORTED NUMBERS: prose count vs table count')
    tables = '\n'.join(l for l in md.split('\n') if l.strip().startswith('|'))
    lines.append('## Reported figures')
    lines.append('')
    lines.append('| figure | in prose | in tables | note |')
    lines.append('|---|---|---|---|')
    flagged = 0
    for fig in ('0.0000', '0.000', '1.000', '0.750', '0.6250', '0.5000', '0.13', '0.18',
                '0.002', '0.0035', '94%', '0.0000'):
        p = body.count(fig)
        t = tables.count(fig)
        note = ''
        if p and not t:
            note = 'in prose only'
            flagged += 1
        elif p > 6 and t == 0:
            note = 'repeated without a table source'
            flagged += 1
        print('  %-10s prose %-3d tables %-3d %s' % (fig, p, t, note))
        lines.append('| %s | %d | %d | %s |' % (fig, p, t, note))
    lines.append('')
    print()
    print('figures in prose with no table source: %d' % flagged)

    io.open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
    print('ledger -> %s' % OUT)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
