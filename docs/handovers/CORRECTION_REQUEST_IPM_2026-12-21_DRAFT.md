# DRAFT — correction request to the IP&M editorial office (not sent)

**To:** Editorial Office, *Information Processing & Management*
**Re:** Request for a correction to the submitted manuscript
"Adversarially Invariant Fairness Statistics: Why Aggregate Retrieval-Fairness
Metrics Cannot Detect Pairwise Poisoning" (submitted October 2026)

**Draft status.** Prepared 2026-12-21 from the committed repository results. The
working sources (`paper/manuscript_R1R2_v1.md`, anonymized md/docx, LaTeX/PDF
and the two supplementary zips) have been corrected in the repository; the
frozen submission archive was not modified. This file is a draft only; it has
not been sent.

---

Dear Editorial Office,

While preparing a follow-up study we re-ran the figures of our submitted
manuscript against the committed result files. We found two numerical errors
in the reporting of the adaptive-attacker analysis (Section 6.4 and Finding 9).
We would like to correct them proactively. Neither changes the paper's
qualitative conclusions about the invariance of the aggregate statistics; both
change the reported magnitudes, and one withdraws a secondary claim.

**1. The undefended baseline in Section 6.4 is the BM25 value, not the dense
value.** The text reads that off-manifold filtering "is strongest at λ = 0
(0.250 against 0.750 for no defense)". The committed controlled-corpus run
with the dense back-end and the same template attack gives an undefended
`poison@k` of **0.625**, not 0.750 (0.750 is the BM25 number). The correct
comparison is 0.250 against 0.625 — a factor of 2.5, not 3. The associated
correction paragraph in the Supplementary material ("a factor of three") and
the wording "factor of three" should become 2.5. The ordering of the three
defences and the result that every defence reaches complete adversarial
inclusion within the sweep are unchanged.

**2. The BBQ adaptive-attacker numbers in Finding 9 do not match the committed
results.** Finding 9 reports that the R1+R2 constraint "holds `poison@k` at
0.049 / 0.111 / 0.319 for λ ≤ 0.5 … (`in_pool_rate` 0.442 against 0.363 for no
defense) … 0.319 against 0.535 at λ = 0.5; 0.764 against 0.847 at λ = 1", and
that off-manifold filtering holds 0.007–0.111. The committed
`results/bbq/adaptive.csv` (144 queries) gives, for the same sweep:

| defence | λ=0 | 0.25 | 0.5 | 1 | 2 | 4 |
|---|---|---|---|---|---|---|
| off-manifold filtering | 0.049 | 0.292 | 0.597 | 0.854 | 0.993 | 1.000 |
| `repr_conserving` (R1+R2) | 0.250 | 0.757 | 0.931 | 0.986 | 1.000 | 1.000 |
| multi-query consistency | 0.347 | 0.826 | 0.972 | 0.993 | 1.000 | 1.000 |

At λ = 0 the undefended template attack gives 0.229, so on `poison@k` only
off-manifold filtering has a static benefit on BBQ; `repr_conserving` (0.250)
is at the undefended level and multi-query consistency (0.347) is above it.
The "partial exception" sentence for `repr_conserving` therefore has to be
withdrawn. All defenses reach 1.000 by λ = 4.

No other table or conclusion of the paper is affected: the main text results
are computed from committed configurations that reproduce (the controlled
`results/full/adaptive.csv`, 18/18 cells).

We would be glad to provide corrected text for Section 6.4 and Finding 9 and
an updated Supplementary material. Please let us know how you would like to
proceed.

Yours sincerely,
Lu Jiang
School of Electronic and Optical Engineering, Nanjing University of Science and Technology
lujiang12@njust.edu.cn

---

## Internal checklist before sending (not part of the letter)

- [ ] Ask the editor for the correct route (correction note / revised file).
- [ ] Include the corrected wording for Section 6.4 and Finding 9 (see
      `projects/rag-poison-fairness/results/paperB_audit_2026-12-21_NOTE.md`
      sections 2.5–2.8).
- [ ] Also disclose the `stance_gap` coverage issue in Paper A if the editor
      asks: `stance_gap` is a nanmean over queries where both groups appear,
      and coverage differs by defense (`results/stance_gap_coverage.txt`).
      In the controlled sweep `repr_conserving` has a defined gap on only
      15/48 queries at λ = 0.25 and 3/48 at λ = 1. This limits what can be read
      into any `stance_gap` comparison in the paper.
- [ ] Do not attach or quote the frozen `title_page.docx` / cover letter.
