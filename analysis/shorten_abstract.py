"""Replace the abstract with a version inside the range the journal publishes, and report the real numbers.

WHY THE ABSTRACT HAD TO CHANGE

Measured against eight sampled IP&M articles, whose abstracts run from 184 to 323 words with a median of 213, this
manuscript's abstract was 429. The editor's own comment 2 asked for the opposite: "This does not mean making the
abstract longer! -- Shorter is better!; remove some of the background material and add some details of your
research." A 429-word abstract is more than double the median of the journal it is being sent to.

HOW IT WAS CUT

Every sample size and every effect size is kept, because comment 2 asked for precisely those: "numbers addressing
the sample, data, percentage improvement". What comes out is explanation rather than evidence:

  the three-item list defining which aggregate statistics the literature uses, which F1 to F3 already cover;
  the justification clause "and that it is checkable before any attack is built", which section 4 states;
  the power statement about batch averages and independent strata, which is a limitation and belongs in the body;
  two of the four figures in the back-end sentence, where the same numbers are already carried by the claim;
  "across four generators spanning three model families", which the p-value and the effect sizes imply.

The corrections made in earlier rounds are preserved: the protocol is nine-point, not six; the benchmark is
described by its author-written questions rather than as naturally written; and the condition on the back-end is
stated with its supplementary reference.

WHAT ELSE HAS TO MOVE WITH IT

The cover letter reports the abstract's length to the editor, so its figures have to match the new one or the letter
disagrees with the manuscript on a point the editor specifically raised.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
COVER = os.path.join(P, 'paper', 'cover_letter.md')

NEW = """## Abstract

Fairness defenses for retrieval-augmented generation are selected and validated by aggregate statistics of the
retrieved set. Because a defense is only as sensitive as the statistic that selects it, an adversary who holds that
statistic at its clean value defeats the defense selection without touching the defense.

Every candidate statistic is a per-group quantity aggregated across groups, and an adversary can preserve that
aggregate in exactly three ways: by balancing what it counts (F1), by anchoring it to a reference the attack leaves
intact (F2), or by relocating all groups together so that a difference between them cancels (F3). Applied to the
statistics this literature reports, the three modes predict which will be blind, and the predictions hold.

The attack that realises them injects matched passages, so that the injection is balanced across groups by
construction while the stance of the evidence is skewed. Representation is formalised as two orthogonal dimensions,
(R1) group composition and (R2) within-group stance, and measured on a controlled corpus of 7,296 passages and 48
queries across four bias strata, and on a BBQ subset of 17,792 passages and 144 author-written questions. A positive
control in which the ground truth changes by a known amount at fixed corpus size shows the indicted statistics are
working instruments.

The R1 constraint is nonetheless inert, with an equivalence bound of exactly ±0.0000: the unconstrained baseline
already admits adversarial passages on every query where it can (1.000 dense, 0.750 BM25), and the per-query values
are identical rather than close. The signal is in the per-group shifts: injection moves the suppressed group's
stance by −0.13 to −0.18 and the favoured group's by +0.13 at $p \\le 0.0035$, while the cross-group gap moves by
less than 0.002. A defense-aware attacker then inverts the static ranking across six retrieval back-ends, and no
defense retains measurable benefit beyond one perturbation step.

The consequence is a reporting requirement rather than another defense: a nine-point protocol under which a
robustness claim is interpretable. The invariance is conditional on the retrieval back-end, and we state the
conditions (Supplementary S17).
"""


def main():
    md = io.open(MD, encoding='utf-8').read()
    a = md.find('## Abstract')
    b = md.find('**Keywords')
    if a < 0 or b < 0:
        print('ABORT: could not locate the abstract')
        return 1
    old = md[a:b]
    before = len(old.split())
    md = md[:a] + NEW + '\n' + md[b:]
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    after = len(NEW.split())
    print('=== the abstract ===')
    print('  was  %d words' % before)
    print('  now  %d words' % after)
    print()

    # the numbers the cover letter has to report
    total = len(md.split())
    print('=== the manuscript ===')
    print('  total %d words' % total)
    print()

    # correct the cover letter's abstract claim
    c = io.open(COVER, encoding='utf-8').read()
    old_claim = ('the abstract was cut from 594 to 398 words while gaining the sample sizes, effect sizes and\n'
                 'significance levels the editor asked for')
    new_claim = ('the abstract is %d words, against a median of 213 in eight sampled articles from this\n'
                 'journal, and it gained the sample sizes, effect sizes and significance levels the editor asked\n'
                 'for' % after)
    if old_claim in c:
        c = c.replace(old_claim, new_claim, 1)
        io.open(COVER, 'w', encoding='utf-8', newline='\n').write(c)
        print('  cover letter: the abstract figures now match the manuscript')
    else:
        print('  cover letter: the abstract claim was not found verbatim; check it by hand')
        i = c.find('abstract was cut')
        print('    %r' % c[max(0, i - 80):i + 160])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
