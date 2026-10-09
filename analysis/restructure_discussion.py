"""Restructure the discussion into the explicit implications section the editor requires.

Editor comment 5: "You must more clearly highlight your research's theoretical and practical
implications; it is unclear how this research differs from existing work. There should be an explicit
section addressing the discussion of results and implications."

Three defects in the current section, and what replaces each:

1. THE TITLE SUBORDINATES THE CONTRIBUTION. "Discussion and Limitations" places implications beside
   caveats, so the reader meets the caveats as an equal heading rather than as a boundary on a stated
   contribution. Becomes "Discussion and Implications", organised by the three things the comment
   asks for.

2. NO EXPLICIT STATEMENT OF HOW THIS DIFFERS FROM EXISTING WORK. The distinction is implied across
   Section 2 but never stated, which is precisely what the comment reports as unclear. Becomes 9.3,
   naming the two nearest works and what each does not ask.

3. SELF-AUDIT INSTEAD OF IMPLICATIONS. Two passages ("An error we made twice", "What the failure is,
   and what it is not") discuss our own process and hedge the claim. The first belongs in the record
   of changes, already Appendix C. The second spends words denying claims the paper does not make.
   Both are replaced by statements of what the results change.

The limitations that remain in the main text are compressed to a short boundary paragraph, with the
full treatment already moved to Supplementary S19. Net effect: the section states implications
instead of qualifications, and shortens by roughly a third.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

NEW = '''## 9. Discussion and Implications

### 9.1 Theoretical implications

**Evaluation validity is a constraint on the admissible form of a statistic, not only on its
accuracy.** Work on construct validity established that an evaluation statistic can fail by
measuring something other than the construct it names. This paper identifies a second failure mode
that operates independently of that one: a statistic can be a faithful measurement of its construct
and still be structurally incapable of registering the threat it is reported against. The aggregate
composition statistics this literature uses are not inaccurate measures of group representation; they
measure representation correctly, and the measured quantity is one an adversary can hold constant.
The implication for theory is that construct validity is necessary but not sufficient when the
evaluation is adversarial, and that the admissibility of a statistic has to be argued against a
threat model rather than against a construct alone.

**The conditions of that failure are derivable, which makes it a design constraint rather than an
empirical hazard.** The three invariance modes of Section 4.4 follow from the algebraic form the
candidate statistics share, so a designer can ask of any proposed metric whether its aggregation is
preservable before constructing an attack. That converts a class of negative results, of the kind
that usually report that a particular defense failed under a particular attack, into a property that
can be designed around. The propositions in Supplementary S20 extend the same reasoning to the
defense rather than the metric, showing that the distribution-level family is exposed because of what
its two dominant mechanisms are, not because of how well they are tuned.

**A negative result about a defense family is more useful when its scope is measured than when it is
asserted.** The invariance holds on one of four retrieval back-ends (Section 6.9, Supplementary
S17), which is a narrower claim than the paper could have made and a more useful one. A reader can
determine whether their own system is in the regime where a null aggregate is uninformative, and the
measurement is what makes that determination possible. The general lesson for how negative findings
are reported is that the conditions under which they hold are part of the finding.

### 9.2 Practical implications

**For the reader choosing a fairness defense.** The statistic a defense optimises is the statistic an
adversary will target, so the operative question is not how much a defense improves an aggregate
under natural skew but whether that aggregate can detect a balanced injection at all. The
three-question test of Section 4.4 answers this in advance of any experiment: whether the injection
balances what the statistic counts, whether the statistic is anchored to something the attack
preserves, and whether it cancels a common-mode movement across groups. A defense whose selection
statistic fails any of the three is not weakly robust; it is unvalidated, because the evaluation
cannot distinguish success from non-detection.

**For the reader reporting a robustness claim.** The protocol of Section 9.4 states what a claim must
contain to be interpretable, and each requirement addresses a way the claim can be true while
misleading. Reporting per-group shifts rather than a cross-group gap prevents an attack that
relocates all groups from reading as no change. Reporting adversarial inclusion as a function of
attacker strength rather than at one operating point prevents a defense evaluated below its failure
threshold from reading as robust, which is what happens to three of the defenses here at a sweep that
stops at the wrong place. Reporting the encoder as a factor prevents a per-checkpoint property from
being read as a general one. Reporting equivalence bounds for null claims distinguishes "no effect
detected" from "no effect", which matters because the R1 constraint's null is a ceiling rather than a
detection failure. Each requirement is cheap; together they change what a result has to contain.

**For the reader evaluating someone else's robustness claim.** The absence of a fairness metric from
a robustness evaluation is not neutral, because the metric that is absent is typically the one the
attack was designed to preserve. A claim that reports utility and attack success but not per-group
outcome movement cannot distinguish a defense that worked from one whose selection statistic was
insensitive to the attack, and the measurement is inexpensive enough that its absence should be read
as a gap.

### 9.3 How this differs from existing work

**From the fairness-targeted attack literature.** Recent work establishes that retrieval-augmented
generation can be attacked through fairness specifically, showing that a backdoor can create a
persistent and covert influence on which groups a system favours [13]. That literature answers
whether such an attack is possible, and its answer is yes. It does not ask whether the statistics
used to select and validate fairness defenses can detect one, which is a different question with a
different consequence: an attack that exists is a threat to be defended against, whereas an attack
that the evaluation cannot see is a defect in the evaluation, and no defense selected by that
evaluation can be trusted regardless of its reported behaviour. This paper addresses the second
question, and the finding is that the answer is derivable from the metric's form rather than
discoverable only by testing each defense in turn.

**From the measurement and construct-validity literature.** The observation that an aggregate can
conceal per-group structure is established, in information access and, independently, in software
testing of retrieval pipelines [18, 25]. That work shows an aggregate may fail to represent its
construct, and the failure it describes is a matter of degree: the aggregate is coarse, and a
finer-grained report would reveal what it hides. The failure identified here is different in kind.
Under a balanced injection the per-query difference is identically zero, so the statistic is not
coarse with respect to the attack; it is invariant to it, and no amount of additional data or
finer resolution along the same axis would register the effect. The distinction matters for what
follows from the finding: a coarseness problem calls for a more detailed measurement of the same
quantity, whereas an invariance problem calls for measuring a different quantity.

**From the adaptive-attack literature.** The methodological point that defenses must be evaluated
against attackers who know them is established in adversarial machine learning [23, 24], and this
paper applies it rather than originates it. What is specific here is that the adaptive evaluation
changes the ranking of defenses rather than their margins: across six back-ends the static advantage
of the strongest defense is largest on the pretrained encoders the compared literature uses, and
none retains measurable benefit beyond a single perturbation step. The defenses are not weaker than
reported; they are ordered differently, which is what makes the static evaluation misleading rather
than merely optimistic.

### 9.4 What this does not claim

The scope of the result is stated with it, and three boundaries are load-bearing. The invariance is
measured on binary group partitions at the retrieval and generation layers across two corpora, and it
holds on one of the four back-ends tested; the conditions are given in Section 6.9 and Supplementary
S17. The controlled corpus instantiates passages from a template inventory, so its 48 queries rest on
16 distinct question texts, which bounds the effective sample size for query-level variation and is
why the per-group diagnostic is reported per stratum rather than per query (Section 3.1). And the
per-group statistic is a batch average rather than a per-query test, so its power depends on the
number of independent strata or audit rounds rather than on the number of queries. The full treatment
of limitations, including those that arise from the apparatus rather than the claim, is in
Supplementary S19.
'''


def main():
    md = io.open(MD, encoding='utf-8').read()
    i = md.find('## 9. Discussion')
    j = md.find('## 10. Conclusion')
    if i < 0 or j < 0:
        print('ANCHOR FAIL: i=%d j=%d' % (i, j))
        return 1
    old_words = len(md[i:j].split())
    md = md[:i] + NEW + '\n' + md[j:]
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    md2 = io.open(MD, encoding='utf-8').read()
    k = md2.find('## 9. Discussion')
    l = md2.find('## 10. Conclusion')
    new_words = len(md2[k:l].split())
    print('section 9: %d -> %d words' % (old_words, new_words))
    print()
    print('--- its subsections ---')
    for m in re.finditer(r'^### 9\.\d.*$', md2[k:l], re.M):
        print('   ' + m.group(0))
    print()
    print('whole manuscript: %d words' % len(md2.split()))
    print('self-audit passages still in section 9: %d'
          % len(re.findall(r'error we made|What the failure is', md2[k:l])))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
