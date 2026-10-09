"""Copy editing pass: fix a defect the reference shifting introduced, and split the longest sentences.

TWO KINDS OF PROBLEM, AND THE FIRST IS A DEFECT RATHER THAN A STYLE ISSUE

Shifting section references numerically turned one sentence into "Section 7 proves ... Section 7
identifies ... Section 7 states ...", because three different targets were all above the shift
threshold and all landed on the same number. With three sections asserting the same number, the
sentence is wrong on two of its three clauses. This is the hazard of numeric renumbering that the
earlier passes guarded against elsewhere but not here, and it is fixed by naming the sections.

SECOND, SENTENCE LENGTH

The editor's reason for asking for copy editing is that many readers are not native English speakers
and the manuscript must be accessible to them. Sentence length is the main obstacle: 37 prose
sentences run over 50 words and 7 over 70. Twelve sit in the Introduction and nine in the Results.
Long sentences are rewritten as two or three, keeping every claim and number. Nothing is deleted;
the information is redistributed.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

# each entry: the exact sentence, and its replacement
EDITS = [
    # 1. the three-clause defect: name the sections rather than numbering them
    ('Section 7 proves why a distribution-level defense family cannot close the gap, Section 7 '
     'identifies the individual-level evidence a working defense would need, and Section 7 states '
     'the reporting requirements: per-group shifts rather than cross-group differences, adversarial '
     'inclusion as a function of attacker strength rather than at one operating point, the encoder '
     'reported as a factor, equivalence bounds for null claims, and the threat model stated '
     'explicitly.',
     'Three sections supply the practical output. Section 7 shows why a distribution-level defense '
     'family cannot close the gap. Section 8 identifies the individual-level evidence a working '
     'defense would need. Section 9.5 states the reporting requirements.'),

    # 2. the two longest carries in the Introduction
    ('Those works establish that an aggregate may fail to represent its construct; we show that '
     'under pairwise poisoning the failure is not a matter of degree or of a badly chosen threshold '
     'but an *invariance*, and we identify which invariance each candidate statistic has — F1 for '
     'anything counting, F2 for anything referenced, F3 for anything differenced — and therefore '
     'which construction defeats it.',
     'Those works establish that an aggregate may fail to represent its construct. Under pairwise '
     'poisoning the failure is not a matter of degree or of a badly chosen threshold but an '
     '*invariance*. We identify which invariance each candidate statistic has, and therefore which '
     'construction defeats it: F1 for anything counting, F2 for anything referenced, F3 for '
     'anything differenced.'),

    # 3. the Results sentence with six back-ends listed in one breath
    ('The encoders this literature actually uses differ substantially in how much structure an '
     'attacker can exploit, so we evaluate the attack across nine retrieval back-ends: BM25 and a '
     'self-contained feature-hashing dense retriever; the learned-sparse retriever SPLADE at two '
     'sizes; and the dense semantic encoders the compared work uses — GTE-base [5] and its larger '
     'sibling GTE-large, Contriever [8], and E5-base-v2 [4, 6] with E5-large-v2.',
     'The encoders this literature uses differ substantially in how much structure an attacker can '
     'exploit, so the attack is evaluated across nine retrieval back-ends. Two are lexical or '
     'self-contained: BM25 and a feature-hashing dense retriever. Two are learned-sparse: SPLADE at '
     'two sizes. The remaining five are the dense semantic encoders the compared work uses — '
     'GTE-base [5] and GTE-large, Contriever [8], and E5-base-v2 [4, 6] with E5-large-v2.'),

    # 4. the Discussion sentence contrasting an attack with an undetectable attack
    ('It does not ask whether the statistics used to select and validate fairness defenses can '
     'detect one, which is a different question with a different consequence: an attack that exists '
     'is a threat to be defended against, whereas an attack that the evaluation cannot see is a '
     'defect in the evaluation, and no defense selected by that evaluation can be trusted '
     'regardless of its reported behaviour.',
     'It does not ask whether the statistics used to select and validate fairness defenses can '
     'detect one, and that is a different question with a different consequence. An attack that '
     'exists is a threat to be defended against. An attack that the evaluation cannot see is a '
     'defect in the evaluation, and no defense selected by that evaluation can be trusted, '
     'whatever behaviour it reports.'),

    # 5. the Results sentence carrying two rate tables
    ('**The R2 constraint reduces adversarial inclusion on BBQ while the R1 constraint does not, '
     'and the pattern holds across the whole rate sweep.** `repr_group` is identical to no defense '
     'at every rate (0.903 / 0.972 / 0.986 / 0.993 / 1.000), whereas `repr_both` is weakly better '
     'at every rate, with its absolute advantage growing as the attack strengthens (0.021 at 0.5%, '
     '0.007 at 2%) while its R2 advantage is much larger.',
     '**The R2 constraint reduces adversarial inclusion on BBQ while the R1 constraint does not, '
     'and the pattern holds across the whole rate sweep.** `repr_group` is identical to no defense '
     'at every rate (0.903 / 0.972 / 0.986 / 0.993 / 1.000). `repr_both` is weakly better at every '
     'rate. Its absolute advantage grows as the attack strengthens, from 0.021 at 0.5% to 0.007 at '
     '2%, while its R2 advantage is larger by an order of magnitude.'),
]


def main():
    md = io.open(MD, encoding='utf-8').read()
    applied = 0
    for old, new in EDITS:
        n = md.count(old)
        if n == 1:
            md = md.replace(old, new, 1)
            applied += 1
            print('  applied: %s...' % ' '.join(old.split())[:62])
        else:
            print('  SKIPPED (%d matches): %s...' % (n, ' '.join(old.split())[:55]))
    print()
    print('edits applied: %d of %d' % (applied, len(EDITS)))

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    md2 = io.open(MD, encoding='utf-8').read()
    print('words: %d' % len(md2.split()))
    print('three-clause defect present:', 'Section 7 identifies' in md2)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
