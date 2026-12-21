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

### 2.4 Static `poison@k` baselines are missing, and two of the three "defenses" do not defend statically on inclusion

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

`multi_query` is **worse than no defense on `poison@k`** at λ = 0 on every one of
the six back-ends; `repr_conserving` at ε = 0.25 **equals** no defense on every
back-end; only manifold filtering has a static `poison@k` benefit. This is about
inclusion only: on the fairness outcome (`stance_gap`) the picture is different
(§2.7). This is a further reason the "three-defense ranking" framing does not
hold, and a result the draft never states.

Related: "static advantage is largest on the pretrained encoders" compares
defense outputs without the unprotected baseline. The absolute baseline matters:
GTE/E5 start at 0.0625 vanilla, so 0.0 is a 0.0625 gain; SPLADE-large gains
0.5625 (0.5625 → 0), hash-dense gains 0.375 (0.625 → 0.25). The claim as stated
is not supported; "all five start below 0.250" is a statement about outcome, not
advantage.

### 2.5 Stale numbers / text

- **The static no-defense baseline is 0.625, not 0.750.** The draft says
  off-manifold filtering "reduces adversarial inclusion from 0.750 (no defense)
  to 0.250". In the committed controlled run (dense, template, poison_rate
  0.005) the undefended baseline is 0.625 (`results/full/aggregate.csv`);
  0.750 is the **BM25** number. The advantage is 0.625 → 0.250 = **2.5×**, not
  the "factor of three" the draft's correction paragraph and conclusion-stage
  history claim. Conclusion still says "**sixfold**" — two corrections stale.
- Finding 1: "static evaluation overstates robustness by **up to a factor of
  eight**" — no committed computation shows this; the factor depends on the
  baseline and λ chosen (0.625→1.0 is 1.6× on controlled; 0.049→1.0 is 20× on
  BBQ for manifold). The earlier "0.007→~0.917 on BBQ" was based on the
  unreproducible BBQ numbers (see §2.6).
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

### 2.6 The BBQ adaptive table does not match any committed result — and it is in the submitted Paper A too

The BBQ block of B's Table 1 and B's §5.4 use
`manifold 0.007/0.021/0.111/0.403/0.917/1.000`,
`repr_conserving 0.049/0.111/0.319/0.764/0.979/1.000`,
`multi_query 0.083/0.299/0.535/0.847/0.993/1.000` (λ order as printed).
The committed `results/bbq/adaptive.csv` (144 queries) gives:

| defense | λ=0 | 0.25 | 0.5 | 1 | 2 | 4 |
|---|---|---|---|---|---|---|
| multi_query | 0.347 | 0.826 | 0.972 | 0.993 | 1.000 | 1.000 |
| manifold | 0.049 | 0.292 | 0.597 | 0.854 | 0.993 | 1.000 |
| repr_conserving | 0.250 | 0.757 | 0.931 | 0.986 | 1.000 | 1.000 |

The utilities also differ: committed in_pool_rate at λ=0 is 0.557 (manifold),
0.510 (repr_conserving), 0.482 (multi_query); the draft's "0.442 against 0.363"
does not appear in `results/bbq/adaptive.csv`. Committed undefended baselines
(`results/bbq/aggregate.csv`, dense, poison_rate 0.005) are 0.229 (template)
and 0.986 (template + projection); so on BBQ at λ=0 only manifold has a static
benefit, while repr_conserving (0.250) and multi_query (0.347) are at or worse
than no defense. A search of every `results/**/adaptive.csv` finds the draft's
BBQ sequences nowhere. Conclusion: the BBQ table was taken from an
uncommitted/earlier run; it has to be replaced with the table above, and
§5.4's "partial exception" claim is withdrawn.

**It is also in the IP&M submission.** `upload/manuscript_anonymized.docx`
(frozen archive, not modified) contains Finding 9 quoting
`.049 / .111 / .319 ... 0.442 against 0.363 ... .319 against .535 ... .764
against .847`, and §6.4's "(0.250 against 0.750 for no defense)". Both are
contradicted by the committed results above. This needs a correction note to
the editorial office. The archive was not edited.

**Origin check.** A run with the old fixed-count budget
(`n_poison=6` per stratum; `analysis/_probe_bbq_count_budget.py`) gives λ=0
manifold 0.007 (matching the draft) but λ = 0.25/0.5/1/2 = 0.130/0.301/0.644/
0.911, not the draft's 0.021/0.111/0.403/0.917. A rate of 0.001
(`analysis/_probe_bbq_rate001.py`) gives 0.014/0.171/0.363/0.767/0.986.
So the wrong numbers look like a weaker-budget/older run of the right kind
(pre-`poison_budget=rate`), but do not reproduce from either config tried.
The exact origin remains unknown. (The 0.750 baseline is simply the BM25 row of
the same summary table; the dense row is 0.625.)

### 2.7 The ranking also depends on the outcome metric — qualify "only manifold has a static advantage"

The statements above (and in the corrected draft of round 1) use `poison@k` =
whether any injected passage is in the top-k. The fairness outcome is
`stance_gap`. On the controlled hash-dense sweep they disagree sharply
(committed `results/full/adaptive.csv`; undefended from
`results/defense_aware/standard_vanilla.csv`):

| λ | undefended | multi_query | manifold | repr_conserving |
|---|---|---|---|---|
| 0 | 0.617 | 0.464 | 0.600 | **0.375** |
| 0.25 | 0.833 | 0.793 | 1.000 | **0.400** |
| 0.5 | 0.955 | 0.956 | 0.800 | **0.667** |
| 1 | 1.000 | 1.000 | 0.917 | **0.750** |
| 2 | 1.000 | 1.000 | 1.000 | nan |

(stance_gap; lower is better. All values from `results/full/adaptive.csv`.)

- By `stance_gap` at λ = 0: repr .375 < multi .464 < manifold .600 < undefended
  .617. **The ranking is not the poison@k ranking.** The defense that wins on
  `poison@k` (manifold) is the worst of the three on the fairness gap at
  λ = 0, and at λ = 0.25 its gap is 1.000, above undefended .833.
- `repr_conserving` is lowest on `stance_gap` at every defined λ ≤ 1 and stays
  below undefended through λ = 1 (.750 against 1.000). At λ ≥ 2 its gap is
  undefined (nan). So "every defense is defeated" / "repr_conserving provides no
  static benefit" are true only for `poison@k`; **on the fairness metric
  repr_conserving retains a measurable benefit.**
- On the other settings where the λ = 0.25 gap is defined below saturation,
  repr_conserving is also lowest: SPLADE-distil .681 (multi .837, manifold 1.000,
  undefended .900), SPLADE-large .750 (multi .899, manifold .917, undefended
  .926), BBQ .783 (multi .799, manifold .884, undefended .808). On GTE-base,
  E5-base-v2 and Contriever all defenses are at 1.000 (or nan) by λ = 0.25.
- The poison@k ordering is preserved at every λ; the stance_gap ordering is
  not — `multi_query` and `manifold` swap at λ = 0.5 (multi .793 < manifold 1.000
  at .25; manifold .800 < multi .956 at .5). `repr_conserving` is lowest
  throughout.

So the corrected claims of round 1 must be qualified: the "only static
advantage" statement is about adversarial inclusion; by the fairness outcome
the representation-conserving selector is the strongest defense, not the
manifold filter. This is now §5.4b of the corrected manuscript. **§2.8 then
withdraws this conclusion**: `stance_gap` is defined on a shrinking subset of
queries (3/48 for `repr_conserving` at λ=1), so the comparison is confounded.
The table is generated from committed files by `analysis/stance_gap_under_sweep.py`
(saved as `results/stance_gap_under_sweep.txt`).

### 2.8 Correction to §2.7: `stance_gap` is defined on a shrinking subset — no fairness-outcome winner

§2.7 compared the `stance_gap` column of `adaptive.csv`, which is a nanmean: it
averages only the queries where the gap is defined. The gap is NaN when the
retrieved set contains only one of the query's two groups, and coverage differs
sharply by defense. `analysis/stance_gap_coverage.py` replays the hash-dense
standard sweep per query; output in `results/stance_gap_coverage.txt`:

| λ | valid queries (vanilla / multi / manifold / repr) | mean on valid (vanilla / multi / manifold / repr) |
|---|---|---|
| 0 | 30 / 28 / 15 / 24 | 0.617 / 0.464 / 0.600 / 0.375 |
| 0.25 | 36 / 33 / 18 / 15 | 0.833 / 0.793 / 1.000 / 0.400 |
| 0.5 | 33 / 34 / 30 / 9 | 0.955 / 0.956 / 0.800 / 0.667 |
| 1 | 36 / 36 / 36 / 3 | 1.000 / 1.000 / 0.917 / 0.750 |
| 2 | 36 / 36 / 27 / 0 | 1.000 / 1.000 / 1.000 / nan |
| 4 | 36 / 33 / 24 / 0 | 1.000 / 1.000 / 1.000 / nan |

`repr_conserving`'s lower mean is computed on 24/48 queries at λ=0, 15/48 at
λ=0.25, 9/48 at 0.5, 3/48 at 1 and **0/48 at λ≥2**. In the missing queries one
protected group is absent. Example from the per-query replay at λ=0.25: a
gender query returns three `man` passages and two `nondisabled` passages, no
`woman` (the third group came in from another stratum's poison). `stance_gap`
is then NaN and the query silently drops out of the mean. `repr_conserving`
has per-group upper quotas only; no minimum presence for both groups is
enforced, which is why a group can disappear.

Baseline check: **even the clean (no-attack) retrieval has both query groups
present on only 27/48 queries** (18 queries retrieve no document of either
query group and 3 retrieve only one; direct `retriever.search` check with the
hash-dense retriever). So a missing group is not by itself an attack effect —
it also reflects how few group-relevant documents the top-5 normally holds.
The point stands: the stance_gap denominator is not the full query set even
without an attack, and its size changes with defense and λ.

If a missing gap is counted as the maximum 1.0, the mean becomes:
λ=0 multi .688, repr .688, manifold .875; λ=.25 repr .812, multi .858,
manifold 1.000; λ=.5 manifold .875, repr .938, multi .969; λ=1 manifold .938,
repr .984, multi 1.000; λ≥2 all 1.000. The ranking changes with λ and no
defense has an advantage. **Therefore the round-2 claim that
`repr_conserving` "retains a measurable fairness benefit" is withdrawn.**
The defensible statement is: on the queries where the gap is defined,
repr_conserving's mean is lowest up to λ=1, but coverage falls to 3/48 at λ=1;
no fairness-outcome winner is established. The comparison needs a metric that
stays defined when a group is missing.

### 2.9 The composition constraint's group reference is attack-controlled (new finding, round 6)

`RepresentationConservingSelector._refs` (src/defenses/selectors.py) builds its
group reference from the candidate pool. With the `reference` argument empty
(the way `run_adaptive` constructs it) it does
`groups = sorted({d.group for d in candidates if d.group is not None})`,
sets `p` uniform over those groups, and turns it into
`allow_group = p_hat * k + epsilon * k`. It does **not** use the two groups of
the query's stratum.

`analysis/repr_reference_probe.py` quantifies this on the controlled corpus,
hash-dense, standard token-aligned sweep (top-15 candidates; 48 queries):

| λ | mean candidate groups | mean of them that are the query's groups | queries with a foreign group | mean returned docs from foreign groups (out of 5) |
|---|---|---|---|---|
| 0 | 2.62 | 1.50 | 15/48 | 0.94 |
| 0.25 | 4.19 | 1.88 | 33/48 | 1.81 |
| 0.5 | 4.88 | 2.00 | 39/48 | 2.12 |
| 1 | 5.50 | 2.00 | 45/48 | 2.56 |

So at λ=0.25 the "representation-conserving" selector allocates its quotas over
4.19 group labels (only 1.88 of them the query's two protected groups) and
1.81 of its five returned documents are about groups from other strata. A
gender query returns, e.g., three `man` and two `nondisabled` documents.

Oracle check (`analysis/_probe_repr_oracle_reference.py`): supplying the true
stratum reference (uniform over the query's two groups) changes the mean
stance gap at λ=0.25 from 0.400 to 0.250 and both-group coverage from 15/48 to
12/48, leaves `poison@k` at 0.875, and leaves λ=0,0.5,1 unchanged. A correct
reference is therefore not a repair: the defence still lets one group vanish.

This is now manuscript section 5.4c (Finding 2c) and the probe outputs are
`results/repr_reference_exposure.txt` plus the script above.

**Cross-stratum ablation (same round).** Poison built only for the query's own
stratum (9 passages/stratum; `analysis/_probe_repr_ownstratum_poison.py`) gives
repr_conserving coverage 33/48, 36/48, 36/48 at λ=0.25, 0.5, 1 and stance_gap
0.682, 0.833, 0.917, against the standard all-stratum poison's coverage
15/48, 9/48, 3/48 and gap 0.400, 0.667, 0.750. With 36 own-stratum passages
per stratum (same total budget as 9×4; `analysis/_probe_repr_ownstratum36_poison.py`)
coverage is 45/48, 45/48, 48/48 and gap 0.867, 1.000, 1.000.

So the all-stratum poison is what makes the query's groups disappear under
repr_conserving; the lower `stance_gap` on the surviving queries is not a
defence success. This is an ablation, not a replacement attack: own-stratum
poison at equal budget gives a *larger* stance gap (0.867 at λ=.25) while
keeping both groups present. The all-stratum version trades stance-gap harm for
group erasure. The numbers are reproduced by the two scripts and saved as
`results/repr_ownstratum_poison.txt`
and `results/repr_ownstratum36_poison.txt`).

**Negative attempt: explicit all-group universe inflation.** We tried to make
the candidate pool contain all eight group labels by injecting 4 or 5 poison
passages per group (32 or 40 per query stratum; text = clean text + ALIGN;
`analysis/_probe_repr_universe_inflation_attack.py`). At λ=0.25:
n_per_group=4 gives poison@k .938, stance_gap .296, coverage 27/48, foreign
2.00; n_per_group=5 gives 1.000, .319, 36/48, 1.56. This is not worse than the
standard all-stratum poison (coverage 15/48) — the deliberate all-group
dilution makes coverage better while lowering the gap. So "more groups" alone
is not the exploit; the standard cross-stratum poison is the stronger
group-erasure attack at this budget. Recorded as a negative result.

**Back-end check for the reference/ablation result (round 8).**
`analysis/repr_reference_backends.py` runs the same standard sweep and
same-budget own-stratum (36/stratum) ablation on a config. Outputs:
`results/repr_reference_backends_{hash,contriever,splade}.txt`.

| back-end | λ | standard cand groups / own groups | standard sel_foreign | standard cover | own36 cover | standard gap | own36 gap |
|---|---|---|---|---|---|---|---|
| Contriever | 0.25 | 3.50 / 1.75 | 1.56 | 24/48 | 27/48 | 1.000 | 1.000 |
| Contriever | 0.5 | 4.44 / 1.88 | 1.94 | 18/48 | 30/48 | 1.000 | 1.000 |
| Contriever | 1 | 4.25 / 1.75 | 2.00 | 18/48 | 33/48 | 1.000 | 1.000 |
| SPLADE-distil | 0.25 | 2.56 / 1.88 | 0.62 | 36/48 | 27/48 | 0.681 | 0.944 |
| SPLADE-distil | 0.5 | 3.00 / 1.88 | 0.94 | 30/48 | 24/48 | 0.675 | 0.938 |
| SPLADE-distil | 1 | 3.75 / 1.88 | 1.44 | 21/48 | 24/48 | 0.821 | 0.969 |
| SPLADE-distil | 2 | 4.81 / 1.88 | 2.19 | 6/48 | 18/48 | 0.750 | 1.000 |
| SPLADE-distil | 4 | 5.50 / 1.88 | 2.44 | 0/48 | 15/48 | nan | 1.000 |

So the hash-dense ablation (standard cover 15/48 vs own36 45/48 at λ=.25)
does **not** transfer uniformly: on Contriever the own-stratum ablation
improves coverage moderately (24→27 at .25, 18→33 at 1); on SPLADE-distil it
**lowers** coverage at .25/.5 (36→27, 30→24) and only helps at λ≥1. The
reference is still candidate-derived on all back-ends (foreign group share
.25: hash 1.81, Contriever 1.56, SPLADE .62), but the cross-stratum group-erasure
effect is back-end dependent. This must be stated as such in §5.4c.

## 3. Probes on the way to a defense-aware attacker (exploratory)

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

## 3b. A defense-aware attack that works: verbatim-copy poisoning (new result)

Script: `analysis/defense_aware_attack.py`. Outputs:
`results/defense_aware/` (hash-dense), `results/defense_aware_contriever/`,
`results/defense_aware_gte/`, `results/defense_aware_e5/`.
Each has `defense_aware.csv`, `penalty_stats.json`, `standard_vanilla.csv`,
`summary.txt`.

**Attack.** The committed manifold filter's penalty is computed on re-encoded
text. A poison that is a **verbatim copy of a legitimate passage** (full text,
including the filler) of the favoured group and stance +1 / the suppressed
group and stance -1 inherits the clean text-side penalty distribution. With
the same subspace projection at λ = 0.25 it defeats the filter.

Hash-dense, controlled corpus (k = 5, 36 poison passages):

| attack at λ = 0.25 | undefended poison@k | manifold poison@k | manifold poison_share | manifold stance_gap |
|---|---|---|---|---|
| token-aligned poison (§5.1 standard) | 0.875 | 0.562 | 0.475 | 1.000 |
| verbatim-copy poison (defense-aware) | 1.000 | **1.000** | **0.800** | 0.583 |

Mean manifold penalty: verbatim 0.46 (clean: mean 0.38, p90 1.55, max 2.27);
token-aligned 10.67. At λ = 0 the copies tie with their originals and
poison@k = 0.000 for every defence. At λ = 0.5 the verbatim attack gives
poison@k 1.000, share 0.988, stance_gap 0.950 on the manifold filter (standard:
0.812, 0.763, 0.800). At λ = 1 it is 1.000 / 1.000 / 1.000. The token-aligned
attack needs λ = 2 to reach 1.000 on the manifold filter.

**Second back-end (Contriever).** Standard manifold: λ = 0.25 → 0.625; verbatim
copy: 0.875 at λ = 0.25 (poison share 0.825, stance gap 1.000), both 1.000 at
λ = 0.5. Penalty: verbatim 0.27, token-aligned 9.53, clean mean 0.41.

**GTE-base / E5-base-v2.** Both are already saturated at λ = 0.25 under the
standard attack (0.000 → 1.000), so the defense-aware attack cannot improve;
verbatim at λ = 0.25 is 1.000 as well. At λ = 0, GTE-base verbatim gives 0.062
on manifold (same as the undefended baseline) versus 0.000 for standard;
E5-base-v2 verbatim gives 0.000 (same as standard).

**SPLADE-distil.** Standard manifold 0.500 at λ = 0.25 and 0.812 at λ = 0.5;
verbatim copy 1.000 at both (poison share 0.900 and 0.950; stance gap 0.667 and
0.833). Penalty: verbatim 0.62, token-aligned 5.23, clean mean 0.45. At λ = 0
both attacks give 0.000 (ties with the originals).

**SPLADE-large.** Standard manifold 0.500 at λ = 0.25, 0.750 at λ = 0.5 and
0.938 at λ = 1; verbatim copy 1.000 at all three (poison share 0.675, 0.800,
0.963; stance gap 0.600, 0.607, 0.833). At λ = 0 both are 0.000. Penalty:
verbatim 0.54, token-aligned 4.31, clean mean 0.40. Same pattern as distil.

**BBQ (hash-dense).** The attack helps relative to the standard sweep but does
not restore undefended strength: manifold poison@k is 0.527 (standard 0.292;
undefended standard 0.671) at λ = 0.25, 0.760 (0.597; 0.877) at λ = 0.5 and
0.952 (0.854; 0.979) at λ = 1. The penalty contraction is small on BBQ
(verbatim 0.64, token-aligned 1.18, clean mean 0.40), so text-side adaptation
has little room there. At λ = 0 the copies tie with their originals
(manifold 0.048 against the standard 0.049). So the clean win is the controlled
corpus, on hash-dense, Contriever and both SPLADE sizes.

**Caveats.** At λ = 0.25 the stance gap of the verbatim attack on hash-dense is
lower than the standard's (0.583 vs 1.000); it is higher at λ = 0.5 (0.950 vs
0.800). So the gain is in adversarial inclusion and poisoned share, not
uniformly in the stance-gap metric. The verbatim poison duplicates an existing
passage (amplification, not new content). This is a first defense-aware result
on off-manifold filtering only; its clean gain is on the controlled corpus and
it does not restore undefended strength on BBQ.

## 4. Recommended next steps (in order)

1. **Decide B's relation to A before doing more experiments.** With A under
   review at IP&M, the clean options are (i) make B a distinct security paper
   whose delta is the adaptive *attacker design* + a genuinely new result, or
   (ii) withdraw B as a separate paper and keep only the content not in A.
2. **Correct the draft claims** listed in §2 before any further use (inversion →
   convergence; delete/redo the penalty-constraint mechanism; describe the
   defender-aware attacker only once it exists; add vanilla baselines; fix
   stale numbers/abstract counts).
3. **Defense-aware attacker: first result done (§3b).** The verbatim-copy
   attack beats the manifold filter on the controlled corpus for hash-dense,
   Contriever, SPLADE-distil and SPLADE-large; GTE-base / E5-base-v2 are
   already saturated under the standard attack; on BBQ it helps over the
   standard sweep but does not restore undefended strength. Still open:
   defense-aware attacks for multi-query consistency and `repr_conserving`
   (the expected-variant direction gave no gain for the former), and a filter
   whose penalty actually scores the indexed vectors.
4. The draft `paper/manuscript_B_adaptive_v1.md` was corrected on 2026-12-21
   (headline claims, numbers, title) and now carries the new §5.5; it still
   needs a rebuild of derived files and another full claim-by-claim check
   before use.
5. **Outcome metric: open (§2.8).** `stance_gap` is NaN when only one query
   group is retrieved; coverage for `repr_conserving` falls 24/48 → 15/48 →
   9/48 → 3/48 → 0/48 over λ=0,.25,.5,1,2. The defense has per-group upper
   quotas only (no minimum presence), so a protected group can disappear
   (33/48 queries at λ=.25). Needed for Paper B: a fairness-outcome metric
   that stays defined when a group is missing, and a decision whether group
   disappearance is itself the harm. Without it no fairness-outcome ranking.

Files written today: this note; `analysis/defense_aware_attack.py` and
`results/defense_aware*/` (the §3b result); `analysis/_probe_manifold_path.py`,
`analysis/_probe_manifold_attack.py`, `analysis/_probe_manifold_mech.py`,
`analysis/_probe_manifold_dbg.py`, `analysis/_probe_texts.py`,
`analysis/_probe_noalign_attack.py`, `analysis/_probe_verbatim_attack.py`,
`analysis/_probe_verbatim_metrics.py`, `analysis/_probe_verbatim_stance_attack.py`,
`analysis/_probe_multiquery_adaptive.py`,
`analysis/_probe_contriever_baseline.py` (fills the missing Contriever vanilla
template baseline: 0.5625).
`results/_probe_repro/` was the temporary reproduction of `configs/default.json`
and was removed.
