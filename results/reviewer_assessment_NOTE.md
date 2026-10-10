# Reviewer-style assessment of the revised manuscript

Assessed by reading the manuscript; no experiment was rerun and no claim was taken from the response
letter. Every finding below names the line so it can be checked.

## What the paper claims, and whether reading supports it

The claim is that aggregate retrieval-fairness statistics are *invariant* to a balanced injection rather
than merely insensitive to it, and that the invariance is derivable from the algebraic form the
candidate statistics share. Reading, the claim holds up and the evidence is unusually well matched to
it.

Four things are genuinely strong.

**The effect sizes are large and the instrument is controlled.** The per-group stance movement of 0.13
to 0.18 against a cross-group gap movement under 0.002 is a separation no reader has to squint at, and
it is reported at p <= 0.0035 across four generators in three model families.

**The positive control does real work.** Showing that the indicted statistics respond monotonically to a
known change in ground truth is what separates "the metric is blind to this attack" from "the metric is
broken". Most papers making a negative claim skip this, and its absence is the first thing a reviewer
would demand.

**The finding is a ceiling, not a null.** The unconstrained baseline already places adversarial
passages on every query where it can (1.000 dense, 0.750 BM25), so the equivalence bound of exactly
0.0000 excludes any effect rather than an effect above a threshold. That is a stronger and more
interesting statement than the null it could have been reported as.

**The scope is measured, not asserted.** Finding that the invariance holds on one back-end and moves on
the others is a narrower claim than the paper could have made and a more useful one.

## Defects that should be fixed before resubmission

### 1. The back-end count contradicts itself in five places

This is the one a reviewer will notice first, because a measurement paper that cannot state its own
scope is not trusted on anything else.

| Location | What it says |
|---|---|
| Abstract, L51 | "the invariance holds on one of the **four** back-ends tested" |
| §1 Introduction, L77 | "across **six** retrieval back-ends" |
| §1.2 Objective 2, L126 | "Supplementary S17 measures the composition statistic across **four** back-ends" |
| §6.3, L623 | "the attack is evaluated across **nine** back-ends" |
| §6.3, L702 | the adaptive sweep is repeated on "**four** further back-ends" |
| §6.4 Finding 12, L726 | "stable across all **six** back-ends" |
| §9.4, L887 and §10, L935 | "one of the **four** back-ends tested" |

Three numbers are in play and each is correct for a different experiment: four back-ends for the
composition-statistic invariance (S17), nine for the attack evaluation, six for the adaptive attacker.
The defect is that the abstract and conclusion say "the four back-ends tested", which a reader takes as
the paper's total, while the Results report nine. The fix is not to change a number but to make each
claim name its experiment.

### 2. A stale pointer to an appendix that no longer exists

L1106 says the generator outputs were produced "exactly as stated in Supplementary S16 and **Appendix
D.6**". Appendix D was moved to supplementary as S19 during the revision, so the appendices are now A,
B and C only. The pointer leads nowhere. It should read Supplementary S19.

### 3. Supplementary S18 is orphaned

The secondary tables were moved to `supplementary/S18_secondary_tables.md`, and the manuscript now
contains **no reference to Supplementary S18 at all** — the count is zero. Two passages still cite
"Table C1" (L966, L1059), which now lives inside S18 and is unreachable through the text.

A reader cannot find material the manuscript never mentions, and a reviewer who checks the
supplementary will find a file with no entry point. This is the most consequential of the four defects
because it is invisible from the main text alone.

### 4. The same supplementary file named twice in one sentence

L887: "the conditions are given in Supplementary S17 and Supplementary S17". A copy-editing fault, but
it sits in the discussion's scope paragraph where precision matters.

## Readability

Sentence rhythm is good. After the latest pass the mean is 25.3 words and the median 24, with no
sentence above 60 words; the longest remaining are enumerations that would lose their meaning if split.

Two register problems remain, both in the same paragraph of §9.4 (L887), which is the paragraph that
states the paper's scope:

* "**What this does not claim**" as a heading invites a reader to look for overclaiming. The same
  content under "Scope of the result" reads as a boundary the authors set rather than a defence.
* The sentence "The full treatment of limitations, including those that arise from the apparatus rather
  than the claim, is in Supplementary S19" points at limitations twice in one paragraph. Once is enough.

## Assessment

**Originality:** high. The invariance framing is the paper's own, and I found no prior work making the
specific claim that the aggregate statistics used to *select* fairness defenses are structurally blind
to a balanced injection.

**Technical soundness:** sound as far as reading establishes. The positive control, the equivalence
bound and the ceiling argument are the right instruments for the claim, and the scope is bounded
rather than generalised.

**Readability:** good prose, undermined in three places by defects that are mechanical rather than
stylistic.

**Recommendation posture:** the argument and evidence are in good shape. The four defects above are all
fixable in under an hour and none requires new work. Fixing them matters more than their size suggests,
because three of the four are the kind of error that makes a reader wonder what else was not checked —
which is precisely the wrong impression for a paper whose contribution is that other people's
evaluations were not checked carefully enough.
