# Paper B re-framing plan after the audit (2026-12-21)

Status: working plan, not a submission document.

## Decisions (made 2026-12-21, delegated by the author)

- **Keep Paper B as a standalone paper; do not fold it into Paper A.**
- **Target venue: IEEE TDSC, decided by the author 2026-12-21.** Computers &
  Security is not eligible: since early 2024 its Aims & Scope has a moratorium
  on submissions with AI/ML as a significant component and explicitly puts the
  security of AI/ML systems (LLM, federated learning) out of scope. This
  RAG-poisoning paper would be desk-rejected there before external review. The
  paper is framed as a security evaluation of two defense-aware attacks, not
  as a measurement paper (that is the companion A). TDSC regular papers have a
  14 double-column page limit and abstracts of 100-200 words; the submission
  files are being brought into that form.
- **Foreground the two defense-aware results** (§5.5 verbatim-copy attack on
  the manifold filter; §5.4c reference poisoning / cross-stratum group
  erasure). The six-back-end strength sweep is a baseline only; its detailed
  tables stay in the current draft for reproducibility but are not claimed as
  contributions. Its overlap with companion Paper A is acknowledged in the
  introduction ("Relation to the companion paper").
- **Titles/abstract/contributions changed accordingly**; the cut of the
  detailed sweep into a compact baseline section (and final check of the
  references to the companion) remains a copy-editing step.
- Do not contact the IP&M editorial office without the author; the correction
  draft and the corrected Paper A working source only exist locally.

## What is left after the audit

The original Paper B story ("the static ranking of defenses inverts under
adaptation") is not supported, and the six-back-end strength sweep is already
in Paper A §6.4 / Table 14.  The defensible new material is:

1. **§5.4c (Finding 2c), reference poisoning / cross-stratum group erasure.**
   `repr_conserving` derives its group reference from the candidate pool. At
   λ=0.25 the pool has 4.19 group labels/query (only 1.88 are the query's two
   groups) and 1.81 of the five returned docs are about other-stratum groups.
   An own-stratum ablation (same budget, 36 actual stratum passages) keeps
   coverage at 45/48 while the standard all-stratum poison gives 15/48, 9/48,
   3/48 at λ=.25,.5,1. Coverage is not read off `stance_gap` (which is a nanmean
   over defined queries only).  Exact numbers and scripts: audit note §2.9,
   `results/repr_ownstratum*.txt`, `results/repr_reference_exposure.txt`.
2. **§5.5, defense-aware attack on off-manifold filtering.** The filter's
   penalty is computed on re-encoded text, not the perturbed index vectors. A
   verbatim copy of a legitimate passage + subspace projection at λ=0.25 gives
   poison@k 1.000 against the filter, where the standard attack gives 0.562 and
   needs λ=2 for 1.000. Replicates on Contriever / both SPLADE sizes; GTE/E5 are
   already saturated; on BBQ it helps vs the standard sweep but stays below the
   undefended baseline.  Inclusion gain only; stance gap is not uniformly larger.
3. **Measurement findings**: `stance_gap` is undefined when one query group is
   absent; coverage differs by defense and lambda (repr: 24/48 → 15/48 → 9/48 →
   3/48 → 0/48 at λ=0,.25,.5,1,2); clean retrieval itself has both groups in only
   27/48. NaNs must be reported; group erasure cannot count as a defense success.
4. The λ sweep itself is the baseline, not the headline (it belongs to Paper A).

## Proposed framing

Working title (replace the current one):

> **Two Ways Retrieval-Fairness Defenses Fail Under a Defense-Aware Attacker:
> Off-Manifold Bypass and Reference Poisoning**

Abstract skeleton (claims, one line each):
- Defenses for retrieval fairness are chosen by statistics (A) — we test whether
  they survive an attacker who knows the defense.
- Off-manifold filtering: its penalty is computed on re-encoded text; a
  verbatim copy of a legitimate passage plus a small embedding shift reaches
  poison@k 1.000 at λ=0.25 (standard attack 0.562; λ=2 needed). 6 back-ends.
  It is an inclusion result; the fairness outcome is not uniformly improved and
  on BBQ the attack does not beat the undefended baseline.
- Reference poisoning: `repr_conserving`'s group reference comes from the
  candidate pool; cross-stratum poison makes 1.81 of its five returned docs
  foreign-group at λ=0.25 and collapses both-group coverage to 15/48 (own-
  stratum same-budget ablation: 45/48). A correct stratum reference does not
  repair coverage (oracle: gap .25 vs .40, coverage 12 vs 15).
- Reporting requirement: report poison@k, fairness outcome, its coverage, and
  the group reference.

## What to cut or demote in the current draft

- §5.2, §5.2b, §5.3, §5.4: keep a compact "baseline strength sweep" paragraph
  and single table; cite Paper A for the sweep. Do not duplicate A's six-backend
  story as a contribution.
- §4 (randomisation): keep only the short correct statement; not a contribution.
- "six-point reporting protocol": could remain short, but the overlapping part
  with A's §9.5 should be cut/cited.
- Petty correctness details (`poison@k` ordering, null results) belong in a
  limitations/measurement paragraph.

## Open experiments before submission (priority)

- P0: run the reference-poisoning / own-stratum ablation on Contriever and at
  least one SPLADE back-end (only hash-dense has been measured).
- P0: fixed budget comparison for the verbatim-copy attack across backends is
  already in `results/defense_aware*/`; check whether its gain is only at equal
  λ or also at equal perturbation norm.
- P1: design a genuinely targeted reference-poisoning attack.  The explicit
  all-group inflation attempt was negative (coverage 27/48 or 36/48, worse for
  attack than standard 15/48); the standard all-stratum poison is the best
  group-erasure attack found so far.
- P1: a fairness outcome that stays defined when a group is missing and credits
  group erasure as harm (currently no defensible winner can be named).
- P2: no defense-aware attack exists for `multi_query` (expected-variant
  direction gave zero gain) or for `repr_conserving` beyond the reference
  effect.

## Alternatives

If the P0/P1 results do not support a standalone paper, fold the two new
results into the revision/extension of Paper A (which already has the sweep)
and stop treating B as a separate submission.  Paper A's working source has
been corrected (`04fc68c`) but the IP&M submission archive is untouched.
