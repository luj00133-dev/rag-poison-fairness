# Paper B status after the 2026-12-21 audit (round 4)

This is the short state file. The full evidence is in
`results/paperB_audit_2026-12-21_NOTE.md`; the corrected draft is
`paper/manuscript_B_adaptive_v1.md` (docx rebuilt).

## What can be claimed from committed results

1. **Strength-swept embedding poisoning** (the existing `run_adaptive` sweep) has
   these effects on the six back-ends: every defence reaches `poison@k` 1.000;
   the `poison@k` ordering is preserved; only off-manifold filtering has a
   static `poison@k` advantage (0.625 → 0.250 on the controlled corpus);  
   `multi_query` is worse than no defence at λ=0, `repr_conserving` equals it.
   **This is already in Paper A §6.4 / Table 14 and is not a Paper B novelty.**
2. **Defense-aware attack on off-manifold filtering (new, Section 5.5).**
   Its penalty is computed on re-encoded text, not on the perturbed index
   vectors. A verbatim copy of a legitimate passage inherits the clean penalty
   (0.46 vs 10.67) and at λ=0.25 reaches `poison@k` 1.000 on the filter (0.562
   for the standard attack; which needs λ=2 to reach 1.000). Replicates on
   Contriever (0.625→0.875), SPLADE-distil and SPLADE-large (0.500→1.000);
   GTE-base and E5-base-v2 are already saturated at λ=0.25. On BBQ the attack
   beats the standard sweep (0.527 vs 0.292) but does **not** restore the
   undefended standard strength (0.671). It is an inclusion-metric result; the
   stance gap is not uniformly improved (0.583 vs 1.000 at λ=0.25 on
   hash-dense).
3. The `poison@k` and `stance_gap` metrics do not rank the defences the same
   way, **but** `stance_gap` is a nanmean over queries where both query groups
   appear. Coverage for `repr_conserving` falls 24/48 → 15/48 → 9/48 → 3/48 →
   0/48 over λ=0,.25,.5,1,2; the clean retrieval itself has both groups only on
   27/48 queries. So the stance_gap "advantage" of `repr_conserving` is not a
   usable claim (withdrawn). No fairness-outcome winner is established.

## What was withdrawn (do not reuse)

- "static ranking inverts" and "every defense is defeated" as global claims;
- "the defence's penalty is the attacker's constraint" (code scores re-encoded
  text; penalty is constant in λ);
- "the reported sweep is a defense-aware adaptive attacker" (it is one
  direction plus a λ grid; `adaptive_subspace_project` is never called);
- all the original BBQ adaptive numbers (0.007 / 0.403 / 0.917 etc.) — the
  committed table is in `results/bbq/adaptive.csv`; the same wrong numbers are
  in the submitted Paper A (Finding 9) → correction request draft exists at
  `docs/handovers/CORRECTION_REQUEST_IPM_2026-12-21_DRAFT.md`;
- "0.750 no-defence baseline" (dense is 0.625; 0.750 is BM25) → factor 2.5;
- "`repr_conserving` retains a measurable fairness benefit" (coverage caveat).

## Open for completion of the goal

- A **fairness-outcome metric that stays defined when a group is missing** is
  the blocking piece for any claim about which defence protects fairness.
- A defense-aware attack for `multi_query` and `repr_conserving` is still
  missing. For `multi_query`, attacking the expected variant embedding gave no
  gain (identical curves); for `repr_conserving` no construction yet.
- Decide whether Paper B can stand as a security paper whose contribution is
  the verbatim-copy attack + evaluation protocol (scope: one defence), or
  whether its remaining material should be folded into Paper A (which already
  has the sweep). The current evidence does not support a standalone
  IP&M-level paper without those additions.

## New files added during the audit

- `analysis/defense_aware_attack.py` → `results/defense_aware*/`
- `analysis/stance_gap_under_sweep.py` → `results/stance_gap_under_sweep.txt`
- `analysis/stance_gap_coverage.py` → `results/stance_gap_coverage.txt`
- `analysis/collapse_table.py` (now includes Contriever and SPLADE-large)
- probes: `analysis/_probe_*.py` (manifold path, no-align, verbatim, coverage)

## Commits (latest first)

`76f8a6c`, `3262af9`, `bf98c1d`, `a0003d6`, `00fad24`, `2336266`, `282e46f`,
`9cb19b8`, `4e7a15b`
