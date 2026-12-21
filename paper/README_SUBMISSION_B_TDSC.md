# Paper B — TDSC submission files for author review (2026-12-21)

Not submitted. These are the clean submission-format files derived from the
audited working draft `manuscript_B_adaptive_v1.md`.

## Files

| file | what it is |
|---|---|
| `manuscript_B_TDSC_submission.md` | clean source, no audit/meta language |
| `manuscript_B_TDSC_submission.docx` | Word rendering (plain A4, single column) |
| `manuscript_B_TDSC_submission.pdf` | Word export, 17 pages in this plain layout |
| `manuscript_B_adaptive_v1.md` / `.docx` | corrected working draft (keeps audit-trail wording and appendices) |

Title: **Two Ways Retrieval-Fairness Defenses Fail Under a Defense-Aware Attacker:
Off-Manifold Bypass and Reference Poisoning**

Author: Lu Jiang, Nanjing University of Science and Technology.
Target: IEEE Transactions on Dependable and Secure Computing (primary),
Information Forensics and Security (alternative).

## What the submission claims

1. A defense-aware attack on **off-manifold filtering**: its penalty is computed
   on re-encoded text, not the perturbed index vectors. A verbatim copy of a
   legitimate passage + subspace projection raises `poison@k` on the filter from
   0.562 to 1.000 at λ=0.25 on hash-dense controlled; standard attack needs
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
5. The six-back-end strength sweep is a baseline, not a contribution (companion
   paper [19], under review).

## Verified before generating

- Replaced all `0.750 for no defense` → the dense value **0.625** (0.750 is BM25),
  and factors 3×/6× → **2.5×**.
- BBQ adaptive numbers equal `results/bbq/adaptive.csv` (manifold .049/.292/.597/.854/.993/1;
  repr .250/.757/.931/.986/1/1; multi .347/.826/.972/.993/1/1).
- No `withdraw` / `earlier draft` / `Correction.` / `Working revision` text in the
  submission file; string check passed.
- Numbers for §5.4.2 / §5.5 are in `results/repr_reference_backends_*.txt` and
  `results/defense_aware*/summary.txt`.
- The submission `.docx` is built from the md by `paper/make_docx.render_markdown`;
  PDF by Word COM export (17 pages in the plain single-column layout).

## Author-side items still to fill / check before portal submission

- IEEE portal account, cover letter, author/affiliation metadata; confirm TDSC's
  current anonymity policy (this file is not anonymized; there is an anonymized
  workflow in `analysis/rebuild_anonymized.py` used for Paper A only).
- Funding / acknowledgements / conflict-of-interest statements are not in the
  source (not given by the author).
- Add the journal's required data/code availability statement; the draft cites
  the public repo URL. For double-blind review it must be anonymized.
- Page budget: 17 pages in the plain Word layout; TDSC's template/limits should
  be checked before submission. The detailed baseline subsections (§5.2–§5.4)
  can still be cut if the venue has a strict limit.

## Scientific caveats stated in the paper (do not hide from reviewers)

- Only one defense (off-manifold filtering) has a full defense-aware attack;
  `multi_query` has no attack beyond the strength sweep (expected-variant
  direction gave zero gain), and the representation-conserving selector's
  reference effect is not uniform across back-ends.
- The verbatim-copy gain is an inclusion gain; it is not uniformly a stance-gap
  gain. On BBQ it does not reach the undefended standard attack.
- No missingness-robust fairness metric exists yet; `stance_gap` means over
  defined queries only, and group absence cannot be called defense success.
- `repr_conserving` currently uses the candidate pool's groups as its reference
  (empty `reference` argument); supplying the true two-group reference does not
  repair coverage (12/48 vs 15/48 at λ=.25) but changes the gap (.250 vs .400).

## Provenance

- Audit note: `results/paperB_audit_2026-12-21_NOTE.md`
- Re-framing plan and decisions: `docs/handovers/PAPERB_REFRAME_PLAN_2026-12-21.md`
- Status memo: `docs/handovers/PAPERB_STATUS_2026-12-21.md`
- Latest code commits before this build: see `git log --oneline -10`.
