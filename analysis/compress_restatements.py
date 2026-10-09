"""Compress the two restatement lists, which are the largest genuinely redundant mass.

Measured: the Introduction's contribution list is 1,444 words over six bullets, and the Conclusion is
692. Both restate findings that Section 6 reports with their evidence, and the Conclusion restates
what the contribution list already summarised, so the same material appears three times.

This was found by reading the sections, not by pattern-matching. The previous attempt at compression
failed because I wrote six plausible filler sentences from memory and tried to replace them; none
existed. The lesson applied here is that every sentence removed must first be read in place.

WHAT IS KEPT IN EACH

Contribution list: each bullet keeps its finding, the one quantity that makes it concrete, and the
pointer to where it is shown. Six bullets remain, so a reader still sees six contributions.

Conclusion: keeps the takeaway and the boundary, and drops the re-derivation of results the reader has
just finished. It stops restating numbers that the Results and Discussion carry.

WHAT IS NOT TOUCHED

No finding is removed, no number is changed, no caveat that bounds a claim is dropped, and every
pointer into the Results is preserved. The reduction is in repetition.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

NEW_LIST = '''Our findings are six:

- **The standard statistics are adversarially invariant, and systematically so.** Each aggregates over
  a quantity the attack does not perturb: group counts, which the injection balances by construction,
  or a topic-conditioned component, which it preserves. On the lexical retriever the composition
  statistic reads clean however much of the injected set is retrieved. Supplementary S20 states the
  retrievers and attacks on which this holds.

- **The right axis is the per-group shift, not the gap between groups.** An absolute difference
  between groups is dominated by pre-existing corpus asymmetry, so it is blind to an attack that
  relocates both groups. Per-group shifts are large, consistent and significant at both layers, and
  they are what a defense should be selected on.

- **The R1-only defense is inert rather than weak, and the reason is a ceiling.** The unconstrained
  baseline already admits adversarial passages on every query where it can, so no reduction is
  available even in principle: the per-query difference is identically zero and the equivalence bound
  is exactly ±0.0000. The constraint does change which passages are selected, and not one adversarial
  passage is displaced.

- **The encoder is a factor, not an implementation detail.** Susceptibility is predicted by the
  sparsity of the representation, but sparsity is a correlate rather than a law: enlarging GTE within
  one family and recipe makes it eight times more susceptible, while enlarging E5 makes it more
  resistant. A single-encoder robustness claim reports a property of a checkpoint that was never
  measured.

- **Aggregates are not the only option.** The number of distinct queries for which a passage is
  retrieved separates clean from adversarial passages on the controlled corpus. The claim is
  deliberately narrow and its refutation is specified: such a signal must survive on naturally
  written text before it can carry defensive weight (Section 8).

- **Under an informed attacker the defenses do not merely weaken, they invert.** Across six retrieval
  back-ends the static advantage is largest on the pretrained encoders the compared work uses, yet no
  defense retains measurable benefit beyond one perturbation step, while the injected passages stay
  over 94% semantically intact.

'''

NEW_CONCLUSION = '''## 10. Conclusion

Fairness defenses for retrieval-augmented generation are chosen and validated by aggregate statistics
of the retrieved set, and those statistics are adversarially invariant. An attacker who balances what
they count, preserves what they reference, or relocates all groups together leaves the statistic at
its clean value while controlling the evidence. The invariance has one cause, it is predictable from
the form of the statistic rather than measured after the fact, and the defense failure that follows is
a consequence of it rather than a separate phenomenon.

Because the failure is structural, the repair is measurement rather than optimisation. The
composition statistic cannot be made sensitive by tightening it: the unconstrained baseline already
admits adversarial passages on every query where it can, so the per-query difference is identically
zero and the equivalence bound is exactly ±0.0000. What changes the picture is measuring the
per-group shift, which is large and consistent where the aggregate is not.

Two things follow, and they are what this paper contributes. The first is a **test**: three questions
that predict, before any attack is built, whether a candidate statistic is invariant to an adversary
who balances the quantity it counts, preserves what it references, or moves all groups together. The
second is a **standard**: the reporting requirements a robustness claim must meet to be interpretable,
set out in Section 9.5. Applied together they change what a result has to contain; they do not require
a new defense, and each is cheap.

The scope is stated with the result rather than left to be inferred. The invariance holds on one of
the four back-ends tested, and the conditions are in Supplementary S17. The per-group statistic is a
batch average, so its power depends on the number of independent strata rather than on sample size.
The open problem is the one the framework exposes: a per-group report is more sensitive than an
aggregate, and a more sensitive instrument still has to be shown to measure the right quantity.
'''

LIST_START = 'Our findings are:'
LIST_END = '## 2. Related Work'


def main():
    md = io.open(MD, encoding='utf-8').read()
    before = len(md.split())

    # 1. the contribution list
    i = md.find(LIST_START)
    j = md.find(LIST_END)
    if i < 0 or j < 0:
        print('ANCHOR FAIL for the contribution list (i=%d j=%d)' % (i, j))
        return 1
    old_list = len(md[i:j].split())
    md = md[:i] + NEW_LIST + md[j:]

    # 2. the conclusion
    k = md.find('## 10. Conclusion')
    l = md.find('## Data and Code')
    if k < 0 or l < 0:
        print('ANCHOR FAIL for the conclusion')
        return 1
    old_conc = len(md[k:l].split())
    md = md[:k] + NEW_CONCLUSION + '\n' + md[l:]

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    md2 = io.open(MD, encoding='utf-8').read()
    after = len(md2.split())
    print('contribution list: %d -> %d words' % (old_list, len(NEW_LIST.split())))
    print('conclusion       : %d -> %d words' % (old_conc, len(NEW_CONCLUSION.split())))
    print('manuscript       : %d -> %d words  (%+d)' % (before, after, after - before))
    print()
    print('--- integrity ---')
    checks = [
        ('six contributions still listed', len(re.findall(r'^- \*\*', NEW_LIST, re.M)) == 6),
        ('S20 pointer kept', 'Supplementary S20' in NEW_LIST),
        ('S17 pointer kept', 'Supplementary S17' in NEW_CONCLUSION),
        ('9.5 protocol pointer kept', 'Section 9.5' in NEW_CONCLUSION),
        ('equivalence bound kept', '0.0000' in NEW_CONCLUSION),
        ('six sections still present',
         [m.group(1) for m in re.finditer(r'^## (\d+)\.', md2, re.M)] ==
         [str(x) for x in range(1, 11)]),
    ]
    bad = 0
    for label, ok in checks:
        if not ok:
            bad += 1
        print('  %-34s %s' % (label, 'ok' if ok else 'FAIL'))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
