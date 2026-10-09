"""Compress the abstract further: 594 to ~300 words, keeping every number.

The first pass reached 439, which is short of the roughly 250 the plan named. The comment asked for
shorter than the original and for more specifics, and it is the second requirement that resists
compression: every quantity in the abstract is one a reader needs in order to judge the result. So
this pass cuts connective prose and mechanism, not numbers.

What goes: "We show this is a property of the whole class rather than of any metric", which the
falsifiable-test sentence already demonstrates; the clause explaining why the injection is balanced;
the mechanism of the positive control ("responding monotonically and in the correct direction"),
since the result is that the instruments work; and the sentence justifying the absence of headroom,
which the two inclusion rates state directly.

What stays, unchanged: 7,296 passages and 48 queries over four strata; 17,792 passages and 144
queries; the equivalence bound of exactly 0.0000; 1.000 dense and 0.750 BM25; the per-group shifts of
-0.13 to -0.18 and +0.13; p <= 0.0035; the cross-group gap under 0.002; four of six back-ends at
exactly 0.000; the failure at one perturbation step; and both scope conditions.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

NEW = '''## Abstract

Fairness defenses for retrieval-augmented generation are selected and validated by aggregate
statistics of the retrieved set. Because a defense is only as sensitive as the statistic that selects
it, an adversary who holds that statistic at its clean value defeats the defense *selection* without
touching the defense. Every candidate statistic is a per-group quantity aggregated across groups, and
an adversary can preserve the aggregate in exactly three ways: by balancing what it counts (F1), by
anchoring it to a reference the attack leaves intact (F2), or by relocating all groups together so
that a difference between them cancels (F3). Applied to the published metrics, the three modes predict
which will be blind, and the predictions hold.

We test this with *pairwise poisoning*, which injects matched passages so that the injection is
balanced across groups by construction while the stance of the evidence is skewed. Representation is
formalised as two orthogonal dimensions, (R1) group composition and (R2) within-group stance, and
measured on a controlled corpus of 7,296 passages and 48 queries across four bias strata, and on the
naturally written BBQ benchmark of 17,792 passages and 144 queries. A positive control in which the
ground truth changes by a known amount while corpus size is fixed shows the indicted statistics are
working instruments. Against them, the R1 constraint is inert with an equivalence bound of exactly
±0.0000: the unconstrained baseline already admits adversarial passages on every query where it can
(1.000 dense, 0.750 BM25). The signal is in the per-group shifts, not the gap between groups:
injection moves the suppressed group's stance by −0.13 to −0.18 and the favoured group's by +0.13
across four generators spanning three model families at $p \\le 0.0035$, while the cross-group gap
moves by less than 0.002. A defense-aware attacker then inverts the static ranking across six
retrieval back-ends: four begin at exactly 0.000 adversarial inclusion, the strongest defense's static
advantage is largest precisely on the pretrained encoders the compared literature uses, and no defense
retains measurable benefit beyond one perturbation step.

The consequence is a reporting requirement rather than another defense. We give a nine-point protocol
under which a robustness claim is interpretable, and state the conditions: the invariance holds on one
of the four back-ends tested (Supplementary S17), and the per-group statistic is a batch average whose
power depends on independent strata rather than on sample size.

**Keywords**: retrieval-augmented generation, data poisoning, fairness measurement, within-group
stance, adversarial robustness, evaluation validity

'''


def main():
    md = io.open(MD, encoding='utf-8').read()
    i = md.find('## Abstract')
    j = md.find('## 1. Introduction')
    old_words = len(md[i:j].split())
    md = md[:i] + NEW + md[j:]
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    seg = io.open(MD, encoding='utf-8').read()[i:j]
    print('abstract: %d -> %d words' % (old_words, len(seg.split())))
    print()
    checks = [
        ('controlled corpus 7,296 / 48 queries', '7,296' in seg and '48 queries' in seg),
        ('BBQ 17,792 / 144 queries', '17,792' in seg and '144 queries' in seg),
        ('four strata', 'four bias strata' in seg),
        ('equivalence bound 0.0000', '0.0000' in seg),
        ('inclusion rates 1.000 / 0.750', '1.000' in seg and '0.750' in seg),
        ('per-group shifts -0.13 to -0.18', '−0.13 to −0.18' in seg),
        ('favoured +0.13', '+0.13' in seg),
        ('significance p <= 0.0035', '0.0035' in seg),
        ('cross-group gap under 0.002', 'less than 0.002' in seg),
        ('four of six at exactly 0.000', 'four begin at exactly 0.000' in seg),
        ('one perturbation step', 'one perturbation step' in seg),
        ('scope: one of four back-ends', 'one of the four back-ends' in seg),
        ('scope: batch average', 'batch average' in seg),
        ('nine-point protocol', 'nine-point' in seg),
        ('no stale S20', 'S20' not in seg),
    ]
    bad = 0
    for label, ok in checks:
        if not ok:
            bad += 1
        print('  %-38s %s' % (label, 'ok' if ok else 'MISSING'))
    print()
    print('manuscript: %d words' % len(io.open(MD, encoding='utf-8').read().split()))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
