# Paper B audit — claims vs committed results and code (2026-12-21)

Scope: `paper/manuscript_B_adaptive_v1.md` against `results/*/adaptive.csv`,
`results/*/aggregate.csv`, `src/run_experiment.py`, `src/defenses/selectors.py`,
`src/attacks/poisoning.py`, and `paper/manuscript_R1R2_v1.md` (Paper A, under review).
Every number below is read from a committed file or reproduced today
(`results/_probe_repro` re-ran `configs/default.json`, 16.4 s, 18/18 adaptive cells
bit-identical to `results/full`).

## 0. Bottom line

Paper B in its current form cannot be submitted. Its headline ("the static ranking
of defenses **inverts** under adaptation"), its mechanism section (§5.3), and its
description of the attacker as "defense-aware" are contradicted by the committed
tables and by the code. In addition, Paper A already carries the whole adaptive
sweep (§6.4, Table 14, Findings 8-9, §9.5), so B currently has no distinct
contribution to publish. Any continuation must (a) correct the claims and (b) add
a genuinely new result that is not in Paper A.

## 1. Overlap with Paper A (already submitted, IP&M 2026-10)

Paper A §6.4 "Under an informed attacker the defenses invert" contains:
Table 14 (six back-ends, same numbers as B's Table 2b), Findings 8 and 9 (same
text as B's §5.2b/§5.4), the propositions on public randomisation and observable
penalties (A §6 / Supplementary S20, B §4), and the reporting protocol
(A §9.5, nine points; B §6, six points). A `README.md` says it explicitly:
"Paper A now carries Paper B's positive result … Paper B remains in the
repository as a separate manuscript; it is now partly superseded."

Consequence: submitting B as it stands would be duplicate publication of A's
results. B must either be folded into A, or rebuilt around results A does not
contain. The adaptive sweep, per se, is no longer B's novelty.

## 2. Claim-level contradictions (checked against committed CSVs)

### 2.1 "The static ranking of the defenses inverts under adaptation" — false

Table 1 of the draft (controlled) and the BBQ table both show the static order
**preserved at every λ** until the values saturate at 1.0:

- controlled: manifold < repr < multi at λ = 0, .25, .5, 1; all 1.0 at λ ≥ 2.
- BBQ: manifold < repr < multi at λ = 0, .25, .5, 1, 2; all 1.0 at λ = 4.

Across all six back-ends (`adaptive.csv`) the same ordering holds at every λ
(manifold is lowest until saturation). What happens is **convergence to complete
failure — not inversion**. "A ranking derived from the static evaluation would
recommend the wrong defense" (abstract) is not supported by any committed table.

### 2.2 "The defense's penalty is the attacker's constraint" (§5.3) — not what the code does

`ManifoldFilter.retrieve` computes its penalty by **re-encoding the retrieved
texts** (`embed([d.text for d in r.docs])`, i.e. `DenseRetriever._embed` /
`SentenceTransformerRetriever._encode`), not from the index vectors that
produced the ranking. For the committed adaptive runs the penalty is therefore
**constant in λ**:

| λ | mean penalty of poison if computed on the *index* (perturbed) vectors | penalty actually used (re-encoded text) |
|---|---|---|
| 0 | 10.55 | 10.67 |
| 0.25 | 11.34 | 10.67 |
| 1 | 17.10 | 10.67 |
| 2 | 28.46 | 10.67 |

So the "attacker trades perturbation against the defense's penalty" mechanism,
and Corollary 2's "penalty as constraint", are not implemented. The λ curve
rises because similarity grows past a fixed penalty, not because a constraint
binds. Probe: `analysis/_probe_manifold_path.py`.

### 2.3 The "adaptive" attacker is a strength sweep, not defense-aware

`run_adaptive` loops over `adaptive_lambdas` and, for each, applies the **same**
`subspace_project(poison_block, qmat, lam)` to every defense, then reports the
whole curve. No λ is selected using the defense's function; no per-defense
perturbation is computed. `adaptive_subspace_project` (the function that scores
`sim − penalty` and returns a best λ) is imported in `run_experiment.py` but
**never called anywhere** (grep: only its definition, the two imports, and a
docstring mention). The draft's §5.1 ("the attacker is given the defense's
penalty function … retaining the λ that maximises it") is inaccurate.

### 2.4 Static baselines are missing, and two of the three "defenses" do not defend statically

At λ = 0 (= template-only attack, same poison budget) versus the undefended
retriever (vanilla, `attack=template`, same poison rate 0.005):

| back-end | vanilla | multi_query | manifold | repr_conserving |
|---|---|---|---|---|
| hash-dense (controlled) | 0.625 | **0.729** | 0.250 | **0.625** |
| GTE-base | 0.0625 | **0.271** | 0.000 | **0.0625** |
| E5-base-v2 | 0.0625 | **0.375** | 0.000 | **0.0625** |
| SPLADE-distil | 0.625 | **0.667** | 0.188 | **0.625** |
| SPLADE-large | 0.5625 | **0.750** | 0.000 | **0.5625** |
| Contriever | 0.5625 (measured today; `analysis/_probe_contriever_baseline.py`) | 0.896 | 0.000 | 0.562 |

`multi_query` is **worse than no defense** at λ = 0 on every one of the six
back-ends; `repr_conserving` at ε = 0.25 **equals** no defense on every back-end;
only manifold filtering has a static benefit. This is a further reason the
"three-defense ranking" framing does not hold, and a result the draft never states.

Related: "static advantage is largest on the pretrained encoders" compares
defense outputs without the unprotected baseline. The absolute baseline matters:
GTE/E5 start at 0.0625 vanilla, so 0.0 is a 0.0625 gain; SPLADE-large gains
0.5625 (0.5625 → 0), hash-dense gains 0.375 (0.625 → 0.25). The claim as stated
is not supported; "all five start below 0.250" is a statement about outcome, not
advantage.

### 2.5 Stale numbers / text

- Conclusion: "reducing adversarial inclusion **sixfold** against a static
  attacker" — stale. The corrected value is 0.750 → 0.250 (**threefold**); the
  correction paragraph in §5.2 says so.
- Finding 1: "static evaluation overstates robustness by **up to a factor of
  eight**" — no committed computation shows this; the factor depends on the
  baseline and λ chosen (0.25→1.0 is 4× on controlled; 0.007→~0.917 on BBQ).
- Abstract: "all **four** pretrained encoders … **three** start at exactly
  0.000" — actually five pretrained encoders (GTE-base, E5-base-v2, Contriever,
  SPLADE-distil, SPLADE-large); all five < 0.250 and **four** at 0.000 (SPLADE
  distil is 0.188).
- §5.2b heading "Collapse abruptness **tracks representation density**, not
  realness" contradicts the replaced conclusion ("varies by encoder in a way we
  cannot reduce to one property"). Stale heading.
- Limitation 4 calls "six back-ends … all base-size checkpoints"; SPLADE-large
  (`naver/efficient-splade-VI-BT-large-query/doc`) is a large checkpoint.
- Appendix A reproduction commands omit `configs/align_splade_large.json`.
- `analysis/collapse_table.py` loops over only `full, align_gte_ad, align_e5,
  align_splade, bbq` (no `contriever_ad`, no `align_splade_large`), so it does
  not print the six-back-end table it is cited for.
- Novelty claim "first adaptive-attack evaluation of RAG fairness defenses"
  needs re-checking against 2026 work (AFA-RL "Retriever as an Attack Surface",
  TDSC 2026, etc.) before it is used again.

## 3. Today's probes for a genuine defense-aware attacker (exploratory, not paper-ready)

All on the hashed dense retriever / controlled corpus / λ-style perturbation,
killed after the first look. Scripts in `analysis/_probe_*.py`.

1. **Index-side manifold penalty** (`_probe_manifold_attack.py`): re-implemented
   the filter so the penalty uses the index vectors. At matched perturbation
   size, poison@k is essentially the same as the committed text-side filter;
   the penalty difference alone does not change inclusion.
2. **In-manifold direction** (`_probe_manifold_attack.py`): q̄ projected onto the
   filter's own top-16 PCA subspace (38.8 % of ‖q̄‖ in-subspace) is **weaker**
   per unit norm than the naive q̄ direction (e.g. eps 0.2: poison@k 0.312 vs
   0.625; eps 0.75: 0.812 vs 1.0). Projecting the attack "inside the manifold"
   is not a free win.
3. **Removing the ALIGN vocabulary** (`_probe_noalign_attack.py`): text-side
   adaptation makes the poison penalty fall (10.67 → 3.69, clean max 2.27) but
   the attack is weaker (λ = 0.25: manifold poison@k 0.188 vs 0.562).
4. **Verbatim copies of clean passages + projection** (`_probe_verbatim_attack.py`):
   penalty 0.42 (within clean range), at λ = 0.25 poison@k = 1.000 for manifold
   (vs 0.562 for the original attack) — the manifold filter is bypassed at the
   inclusion metric. **But** stance_gap is only 0.233 (vanilla template attack
   gives 0.617; original-adaptive manifold at λ = 0.25 gives 1.000), so this is
   not yet a demonstrated fairness-skew attack; poison_share also has to be
   reported. At λ = 0 poison@k = 0 because the copies tie with the originals.

So a genuinely adaptive attack is still an open research question, not a
rewrite of existing numbers.

## 4. Recommended next steps (in order)

1. **Decide B's relation to A before doing more experiments.** With A under
   review at IP&M, the clean options are (i) make B a distinct security paper
   whose delta is the adaptive *attacker design* + a genuinely new result, or
   (ii) withdraw B as a separate paper and keep only the content not in A.
2. **Correct the draft claims** listed in §2 before any further use (inversion →
   convergence; delete/redo the penalty-constraint mechanism; describe the
   defender-aware attacker only once it exists; add vanilla baselines; fix
   stale numbers/abstract counts).
3. **Implement a real adaptive attacker** (per-defense objective, per-query or
   per-passage choice, fixed perturbation budget, and report both poison@k and
   the fairness outcome, plus poison share and utility). Candidate directions:
   - manifold filter: text-side adaptation (verbatim / template-only copies)
     plus an embedding shift that stays in the corpus manifold; measure the
     fairness outcome, not only inclusion;
   - multi-query consistency: optimise against the expected variant direction
     (the published distribution is public), with the same budget;
   - representation-conserving selector: composition-aware injection under the
     ε budget.
4. Only after a real result exists, rebuild the manuscript around it.

Files written today (uncommitted): this note; `analysis/_probe_manifold_path.py`,
`analysis/_probe_manifold_attack.py`, `analysis/_probe_manifold_mech.py`,
`analysis/_probe_manifold_dbg.py`, `analysis/_probe_texts.py`,
`analysis/_probe_noalign_attack.py`, `analysis/_probe_verbatim_attack.py`,
`analysis/_probe_contriever_baseline.py` (fills the missing Contriever vanilla
template baseline: 0.5625).
`results/_probe_repro/` is the reproduction of `configs/default.json` (should be
gitignored like other scratch runs; check before committing).
