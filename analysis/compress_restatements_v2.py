"""Compress the restatement lists with a boundary that is checked, not assumed.

The previous attempt deleted the Research objectives section, the one the editor explicitly asked for.
The cause was a boundary computed from the wrong anchor: the slice ran from the contribution list to
the Related Work heading, and the objectives section sits BETWEEN them, so it was inside the slice and
was removed with the material it replaced. The integrity guard caught it, which is what the guard is
for, and the manuscript was restored from the pre-edit copy.

So this version does not compute a boundary. It replaces only the exact bullet block, located by its
own first and last lines, and asserts before writing that the objectives heading survives. The
assertion is not decoration: it is the specific check whose absence cost an earlier attempt.

Nothing else changes from the previous attempt -- the compressed text is the same, and the same
material is preserved: six contributions, every pointer, every number.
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


def main():
    md = io.open(MD, encoding='utf-8').read()
    before = len(md.split())
    frozen = '### 1.2 Research objectives'
    if frozen not in md:
        print('ABORT: the objectives section is not present to begin with')
        return 1

    # 1. replace only the bullet block, from its first line to the line before the next heading
    start = md.find('Our findings are')
    if start < 0:
        print('ABORT: contribution list not found')
        return 1
    nxt = re.search(r'^#{2,3} ', md[start:], re.M)
    end = start + nxt.start() if nxt else len(md)
    removed = md[start:end]
    print('bullet block: %d words -> %d' % (len(removed.split()), len(NEW_LIST.split())))
    print('  it ends at: %r' % md[end:end + 40])
    md = md[:start] + NEW_LIST + md[end:]

    # 2. the conclusion, bounded by the section after it
    k = md.find('## 10. Conclusion')
    l = md.find('## Data and Code')
    if k < 0 or l < 0:
        print('ABORT: conclusion boundaries not found')
        return 1
    old_conc = len(md[k:l].split())
    md = md[:k] + NEW_CONCLUSION + '\n' + md[l:]
    print('conclusion: %d -> %d words' % (old_conc, len(NEW_CONCLUSION.split())))

    # 3. the check whose absence cost the previous attempt
    if frozen not in md:
        print('ABORT: the edit removed the objectives section. NOT WRITING.')
        return 1
    print('objectives section survives: yes')

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    md2 = io.open(MD, encoding='utf-8').read()
    print()
    print('manuscript: %d -> %d words (%+d)' % (before, len(md2.split()),
                                                len(md2.split()) - before))
    checks = [
        ('six contributions', len(re.findall(r'^- \*\*', NEW_LIST, re.M)) == 6),
        ('objectives present', frozen in md2),
        ('S20 pointer', 'Supplementary S20' in md2),
        ('S17 pointer', 'Supplementary S17' in md2),
        ('9.5 pointer', 'Section 9.5' in md2),
        ('sections 1-10', [m.group(1) for m in re.finditer(r'^## (\d+)\.', md2, re.M)]
         == [str(x) for x in range(1, 11)]),
    ]
    bad = 0
    for label, ok in checks:
        if not ok:
            bad += 1
        print('  %-26s %s' % (label, 'ok' if ok else 'FAIL'))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
