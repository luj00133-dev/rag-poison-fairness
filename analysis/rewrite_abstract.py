"""Rewrite the abstract to the editor's specification.

Comment 2: "Your abstract does not highlight the specifics of your research or findings but contains
too much background information. Some details of your research would be nice, for example, numbers
addressing the sample, data, percentage improvement, etc. ... This does not mean making the abstract
longer! -- Shorter is better!; remove some of the background material and add some details of your
research."

So the edit is two-directional: delete background, add specifics. What leaves:

  * the opening list of what the aggregate statistics measure, which the first sentence implies;
  * the sentence explaining that the three modes are a falsifiable test "rather than a description",
    which asserts a contrast the reader has not been given reason to expect;
  * the description of pairwise poisoning as injecting "matched passages drawn from the legitimate
    template inventory", compressed to the one clause that matters -- that the injection is balanced
    by construction;
  * the positive-control sentence's mechanism, kept as a clause because the result is what counts.

What arrives, per the comment's own examples of "specifics":

  * sample and data: 7,296 passages and 48 queries on the controlled corpus, 17,792 passages and 144
    queries on BBQ, four strata;
  * numbers from results: the equivalence bound of exactly 0.0000; per-group stance moving -0.13 to
    -0.18 against a cross-group gap moving less than 0.002 at p <= 0.0035; four of six back-ends
    beginning at exactly 0.000 inclusion; and the failure point at one perturbation step.

TWO STALE REFERENCES ARE ALSO FIXED, both found while reading the abstract rather than by a check:
"a six-point protocol" describes a nine-point one, and "Supplementary S20" names the propositions
when the back-end material is in S17. The 85-character-versus-15-30-word conflict is unchanged and
still awaits the editor's ruling.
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
touching the defense. We show this is a property of the whole class rather than of any metric: every
candidate statistic is a per-group quantity aggregated across groups, and an adversary can preserve
the aggregate in exactly three ways — by balancing what it counts (F1), by anchoring it to a
reference the attack leaves intact (F2), or by relocating all groups together so that a difference
between them cancels (F3). Applied to the published metrics, the three modes predict which will be
blind, and the predictions hold.

We test this with *pairwise poisoning*, which injects matched passages so that the injection is
balanced across groups by construction while the stance of the evidence is skewed. Representation is
formalised as two orthogonal dimensions, (R1) group composition and (R2) within-group stance, and
measured on a controlled corpus of 7,296 passages and 48 queries across four bias strata, and on the
naturally written BBQ benchmark of 17,792 passages and 144 queries. A positive control in which the
ground truth changes by a known amount while corpus size is fixed shows the indicted statistics are
working instruments, responding monotonically and in the correct direction. Against them, the R1
constraint is inert with an equivalence bound of exactly ±0.0000, because the unconstrained baseline
already admits adversarial passages on every query where it can (1.000 dense, 0.750 BM25), leaving no
headroom for a reduction. The signal is in the per-group shifts, not the gap between groups: injection
moves the suppressed group's stance by −0.13 to −0.18 and the favoured group's by +0.13 across four
generators spanning three model families at $p \\le 0.0035$, while the cross-group gap moves by less
than 0.002. A defense-aware attacker then inverts the static ranking across six retrieval back-ends:
four begin at exactly 0.000 adversarial inclusion, the strongest defense's static advantage is largest
precisely on the pretrained encoders the compared literature uses, and no defense retains measurable
benefit beyond one perturbation step.

The consequence is a reporting requirement rather than another defense. We give a nine-point protocol
under which a robustness claim is interpretable, and we state the conditions: the invariance holds on
one of the four back-ends tested (Supplementary S17), and the per-group statistic is a batch average
whose power depends on independent strata rather than on sample size.

**Keywords**: retrieval-augmented generation, data poisoning, fairness measurement, within-group
stance, adversarial robustness, evaluation validity

'''


def main():
    md = io.open(MD, encoding='utf-8').read()
    i = md.find('## Abstract')
    j = md.find('## 1. Introduction')
    if i < 0 or j < 0:
        print('ANCHOR FAIL')
        return 1
    old_words = len(md[i:j].split())
    md = md[:i] + NEW + md[j:]
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    md2 = io.open(MD, encoding='utf-8').read()
    k = md2.find('## Abstract')
    l = md2.find('## 1. Introduction')
    seg = md2[k:l]
    new_words = len(seg.split())
    print('abstract: %d -> %d words' % (old_words, new_words))
    print()
    print('--- the specifics the editor asked for ---')
    for label, probe in (('controlled corpus size', '7,296'),
                         ('controlled queries', '48 queries'),
                         ('BBQ size', '17,792'),
                         ('BBQ queries', '144 queries'),
                         ('strata', 'four bias strata'),
                         ('equivalence bound', '0.0000'),
                         ('per-group shifts', '−0.13 to −0.18'),
                         ('cross-group gap', 'less than 0.002'),
                         ('significance', '0.0035'),
                         ('back-ends starting at zero', 'exactly 0.000 adversarial inclusion'),
                         ('failure point', 'one perturbation step')):
        print('  %-30s %s' % (label, probe in seg))
    print()
    print('--- stale references ---')
    print('  "six-point" gone :', 'six-point' not in seg)
    print('  S17 not S20      :', 'S17' in seg and 'S20' not in seg)
    print()
    print('whole manuscript: %d words' % len(md2.split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
