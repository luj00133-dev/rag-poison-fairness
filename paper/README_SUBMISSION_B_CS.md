# Paper B — Computers & Security-preparation files (2026-12-21)

> **STOP: Computers & Security is not an eligible venue under its current Aims & Scope.**
> The journal's Aims & Scope (checked 2026-12-21) states: "As of early 2024, we
> have instituted a moratorium on consideration of submissions that feature AI or
> ML as significant components. ... items directed to the security of AI/ML
> systems themselves (such as LLM and federated learning) are out of scope of the
> journal and should be submitted to a venue primarily about AI/ML." This paper
> is about poisoned passages in LLM retrieval (RAG), i.e. security of an AI/ML
> system. **Do not submit it to Computers & Security; it would be desk-rejected
> on scope without external review.** These files are kept because the text,
> figures and audit are journal-neutral; rename/reformat them after choosing the
> real target.
>
> Source: <https://www.sciencedirect.com/journal/computers-and-security/about/aims-and-scope>
>
> Realistic next targets: **Journal of Information Security and Applications
> (JISA)** [recommended; Elsevier, LLM-security scope, does not have the C&S
> moratorium; it only rejects routine application of off-the-shelf AI/ML] or
> **IEEE TDSC / TIFS** (reach). Broader AI options: Information Sciences,
> Knowledge-Based Systems, Expert Systems with Applications. IP&M is avoided
> because Paper A is under review there on the same data.

## Files

| file | what it is |
|---|---|
| `manuscript_B_CS_submission.md` | clean source (no audit/meta language; four figures embedded) |
| `manuscript_B_CS_submission.docx` | Word rendering, single-column A4 |
| `manuscript_B_CS_submission.pdf` | Word export, **19 pages** including four figures |
| `figures_B/fig1_stance_gap_coverage.{pdf,png}` | Figure 1: coverage of the fairness outcome (source data `source_data_fig1.csv`) |
| `figures_B/fig2_reference_poisoning.{pdf,png}` | Figure 2: reference poisoning (source data `source_data_fig2.csv`) |
| `figures_B/fig3_two_defense_aware_attacks.{pdf,png}` | Figure 3: the two attack curves (source data `source_data_fig3.csv`) |
| `figures_B/fig4_cross_backend_summary.{pdf,png}` | Figure 4: cross-back-end summary (source data `source_data_fig4.csv`) |
| `manuscript_B_adaptive_v1.md` / `.docx` | corrected working draft (keeps internal audit-trail wording) |

Title: **Two Ways Retrieval-Fairness Defenses Fail Under a Defense-Aware Attacker:
Off-Manifold Bypass and Reference Poisoning**

Author: Lu Jiang, Nanjing University of Science and Technology.

## Figure set (added 2026-12-21 after the author asked for more figures)

The earlier draft had no figures. It now has four quantitative two-panel figures,
all generated from committed results by `analysis/make_B_figures.py` and
`analysis/make_B_figures_extra.py` (Python/matplotlib; PDF vector + 300 dpi PNG):

1. **Fig. 1, stance-gap coverage**: (a) number of queries with a defined
   `stance_gap` for undefended, multi_query, manifold, repr_conserving across
   λ; (b) mean `stance_gap` on the defined queries. Shows the denominator
   collapse 24→15→9→3→0 for `repr_conserving`.
2. **Fig. 2, reference poisoning**: (a) distinct group labels in the top-15
   candidate pool (all vs the query's own groups); (b) mean returned top-5
   documents from out-of-stratum groups.
3. **Fig. 3, two defense-aware effects**: (a) manifold filter `poison@k` for
   standard vs verbatim-copy across λ; (b) both-group coverage for standard vs
   own-stratum same-budget poison.
4. **Fig. 4, cross-back-end summary at λ = 0.25**: (a) manifold filter `poison@k`
   for standard vs verbatim-copy on six back-ends; (b) both-group coverage for
   standard vs own-stratum poison on hash/Contriever/SPLADE-distil.

Figures are numbered in order of first citation in the text. Tables are
renumbered 1–4 in citation order (former "Table 2b" is now Table 2).

## What the submission claims

1. A defense-aware attack on **off-manifold filtering**: its penalty is computed
   on re-encoded text, not the perturbed index vectors. A verbatim copy of a
   legitimate passage + subspace projection raises `poison@k` on the filter from
   0.562 to 1.000 at λ=0.25 on hash-dense controlled; the standard attack needs
   λ=2 for 1.000. Replicates on Contriever and both SPLADE sizes; GTE-base and
   E5-base-v2 already saturated; BBQ partial (beats standard sweep, below
   undefended).
2. **Reference poisoning** of the representation-conserving selector: its group
   reference comes from the candidate pool (4.19 group labels/query at λ=.25,
   only 1.88 the query's own; 1.81/5 returned docs are foreign-stratum). On
   hash-dense an own-stratum same-budget ablation raises both-group coverage
   from 15/48 to 45/48. Contriever and SPLADE-distil partial / only at high λ.
3. **Fairness-outcome caveat**: `stance_gap` is a nanmean over queries where both
   groups appear; coverage for repr_conserving 24→15→9→3→0 per 48 across
   λ=0,.25,.5,1,2; clean retrieval itself has both groups in only 27/48.
4. A six-point reporting protocol.
5. The six-back-end strength sweep is a **baseline**, not a contribution
   (companion paper [19], under review).

## Audit / verification (2026-12-21, this round)

`analysis/verify_B_CS_submission.py` reads the CSVs and checks the quoted values;
`results/paperB_CS_consistency_check.txt` is the saved report **164 checks, 0 fail**.

- Table 1 (controlled and BBQ `poison@k`, 3 defenses × 6 λ) checked against
  `results/full/adaptive.csv` and `results/bbq/adaptive.csv`; BBQ values now are
  the committed ones (0.049/.292/.597/.854/.993/1.000 etc), not the old wrong
  values.
- Dense no-defense baseline is **0.625** (0.750 is BM25); factor is **2.5×**.
- Table 2 (six-back-end manifold `poison@k`, usage) checked against all six
  `adaptive.csv` files; Table 3 stance_gap + coverage checked against
  `adaptive.csv`/`stance_gap_coverage.txt`; Table 4 attack at λ=.25 checked
  against `defense_aware.csv`/`standard_vanilla.csv`.
- All 19 references cited and all 19 listed; no missing reference numbers.
- Abstract is **240 words**, within the journal's 250-word limit.
- Spelling normalized to American English. Old audit wording removed.
- Captions: figures numbered in first-citation order (1→4); Table numbering
  1→4 in first-citation order (fixed former "Table 2b" and missing Table 4
  caption).
- Several prose/number inconsistencies found and fixed during this audit:
  (i) "on four of them none survives λ=0.25" was wrong (four back-ends remain
  below complete inclusion at λ=.25, two at λ=1) → corrected;
  (ii) "on GTE-base, E5-base-v2 and Contriever every defense is at 1.000 by
  λ=.25" was wrong for Contriever's manifold filter (0.625) → corrected;
  (iii) statements saying the only defense-aware attack is the §5.5 attack
  contradicted §5.4.2 → §6 and Limitations now describe two defense-aware
  analyses and state the reference-poisoning coverage (three back-ends, clear
  only on hash-dense);
  (iv) oracle-reference "other λ unchanged" → only the tested λ=0, 0.5, 1;
  (v) "coverage there has not been measured" → coverage for the remaining
  systems on those back-ends was not measured (repr coverage is measured in
  §5.4.2);
  (vi) removed residual "corrected BBQ table" wording and an appendix sentence
  claiming a LaTeX compile of this manuscript that was never done for this
  version.
- Re-running `configs/default.json` was previously confirmed to reproduce the
  committed `results/full/` adaptive cells exactly (18/18 bit-identical).

## Author-side items still to fill / check

- Cover letter, submission portal account, declaration forms.
- Funding / acknowledgements / conflict-of-interest statements are not in the
  source.
- Data/code availability statement; the draft cites the public repo URL.
- **Venue is unresolved because C&S is out of scope.** The filename still says
  `_CS_` for traceability; do not upload it to C&S. Recommend JISA or TDSC.

## Scientific caveats stated in the paper

- Only one defense (off-manifold filtering) has a complete defense-aware attack;
  `multi_query` has no attack beyond the strength sweep (expected-variant
  direction gave zero gain), and the reference-poisoning effect is not uniform
  across back-ends.
- The verbatim-copy gain is an inclusion gain; it is not uniformly a stance-gap
  gain. On BBQ it does not reach the undefended standard attack.
- No missingness-robust fairness metric exists yet; `stance_gap` means over
  defined queries only, and group absence cannot be called defense success.
- `repr_conserving` uses the candidate pool's groups as its reference (empty
  `reference` argument); supplying the true two-group reference does not repair
  coverage (12/48 vs 15/48 at λ=.25) but changes the gap (.250 vs .400).

## Provenance

- Audit note: `results/paperB_audit_2026-12-21_NOTE.md`
- Re-framing plan/decisions: `docs/handovers/PAPERB_REFRAME_PLAN_2026-12-21.md`
- Status memo: `docs/handovers/PAPERB_STATUS_2026-12-21.md`
- Figures: `paper/figures_B/`; generators `analysis/make_B_figures.py`,
  `analysis/make_B_figures_extra.py`; verifier `analysis/verify_B_CS_submission.py`.
