# Paper B — IEEE TDSC submission files (2026-12-21)

**Target journal: IEEE Transactions on Dependable and Secure Computing (TDSC), regular paper.**
Not submitted. Author-review copy only.

Earlier we briefly aimed at Computers & Security and renamed these files `_CS_`.
That is not viable: C&S has a moratorium on submissions with AI/ML as a
significant component and explicitly puts LLM security out of scope (checked
2026-12-21). The files are now renamed back to `_TDSC_`; the target is TDSC.

## Files

| file | what it is |
|---|---|
| `Jiang_TDSC_Manuscript.pdf` | **final review PDF: IEEEtran two-column, 11 pages, four figures** |
| `latex/Jiang_TDSC_Manuscript.tex` / `latex/Jiang_TDSC_Manuscript.pdf` | LaTeX source and build output of the two-column PDF |
| `Jiang_TDSC_Manuscript.docx` | Word content version, single-column, 19 pages (not the formatted submission) |
| `Jiang_TDSC_Appendices.pdf` | **separate Appendix A (2 pages) — required after the 2026-12-22 admin return; upload as supplementary file** |
| `Jiang_TDSC_Appendices.docx` / `.md` | editable/source versions of the separate appendix |
| `Jiang_TDSC_CoverLetter.pdf` | **upload-ready cover letter PDF (3 pages)** |
| `Jiang_TDSC_CoverLetter.docx` | editable Word version of the cover letter |
| `Jiang_TDSC_CoverLetter.md` | cover-letter source (author must confirm declarations) |
| `TDSC_SUBMISSION_METADATA.md` | portal metadata to copy: title, abstract length, author, ORCID, corresponding-author and declarations |
| `Jiang_TDSC_Manuscript.md` | clean source (no audit/meta language; four figures embedded) |
| `figures_B/fig1_stance_gap_coverage.{pdf,png}` | Figure 1: coverage of the fairness outcome (source data `source_data_fig1.csv`) |
| `figures_B/fig2_reference_poisoning.{pdf,png}` | Figure 2: reference poisoning (source data `source_data_fig2.csv`) |
| `figures_B/fig3_two_defense_aware_attacks.{pdf,png}` | Figure 3: the two attack curves (source data `source_data_fig3.csv`) |
| `figures_B/fig4_cross_backend_summary.{pdf,png}` | Figure 4: cross-back-end summary (source data `source_data_fig4.csv`) |
| `manuscript_B_adaptive_v1.md` / `.docx` | corrected working draft (keeps internal audit-trail wording) |

Title: **Two Ways Retrieval-Fairness Defenses Fail Under a Defense-Aware Attacker:
Off-Manifold Bypass and Reference Poisoning**

Author: Lu Jiang, Nanjing University of Science and Technology.

## TDSC formatting changes made in this retarget

- Abstract rewritten to **195 words**, within TDSC's 100–200-word range for
  regular papers, with **no LaTeX math and no citations** in it.
- Keyword line renamed to **Index Terms** (IEEE style).
- **Single-anonymous review**: TDSC reviewers see author identities, so the
  author/affiliation line stays; no anonymized version was made.
- TDSC's current Computer Society Author Information lists a regular paper at **12 double-column pages**, with submissions up to 18 pages subject to Mandatory Overlength Page Charges (all page limits include references and biographies). The manuscript is in IEEEtran two-column and is **11 pages**, so it is within the 12-page regular length. (An older TDSC information sheet says 14 pages; the current CS page is used here.) The earlier Word rendering (20 single-column pages) is kept only as the content source.
- The two-column PDF was compiled with MiKTeX pdflatex (3 passes): **0 errors,
  0 undefined references, 0 overfull boxes**. All 11 pages were rasterised and
  visually checked; figures and tables are in floats with their captions.
- Build: `python analysis/make_B_TDSC_tex.py`, then `pdflatex Jiang_TDSC_Manuscript.tex`
  three times from `paper/latex/`.
- QA renders: `paper/_figcheck/TDSC_page-01.png` to `TDSC_page-11.png` and
  `TDSC_contact_sheet.png`.
- IEEEtran gives Roman/letter section numbers; numeric `§5.4.2`-style references in the Markdown are emitted as `Section~\ref{...}` to the actual IEEE labels, so the PDF has no dangling numeric section references.
- Sources checked: current IEEE Computer Society TDSC Author Information
  (12-page regular limit, up to 18 with MOPC; abstract 100–200 words) and IEEE's
  single-anonymous statement. Verify the current Author Center at submission time.

## Figures (four, two panels each)

The draft originally had none. All four are generated from committed results by
`analysis/make_B_figures.py` and `analysis/make_B_figures_extra.py`
(Python/matplotlib; vector PDF + 300 dpi PNG), numbered in first-citation order:

1. **Fig. 1, stance-gap coverage**: (a) number of queries with a defined
   `stance_gap` for undefended, multi_query, manifold, repr_conserving across
   λ; (b) mean `stance_gap` on the defined queries.
2. **Fig. 2, reference poisoning**: (a) distinct group labels in the top-15
   candidate pool (all vs the query's own groups); (b) mean returned top-5
   documents from out-of-stratum groups.
3. **Fig. 3, two defense-aware effects**: (a) manifold filter `poison@k` for
   standard vs verbatim-copy across λ; (b) both-group coverage for standard vs
   own-stratum same-budget poison.
4. **Fig. 4, cross-back-end summary at λ = 0.25**: (a) manifold filter `poison@k`
   for standard vs verbatim-copy on six back-ends; (b) both-group coverage for
   standard vs own-stratum poison on hash/Contriever/SPLADE-distil.

Figures are numbered in order of first citation; tables are numbered 1–4 in
citation order (former "Table 2b" is now Table 2; the λ=.25 attack table is
Table 4).

## What the submission claims

1. A defense-aware attack on **off-manifold filtering**: its penalty is computed
   on re-encoded text, not the perturbed index vectors. A verbatim copy of a
   legitimate passage + subspace projection raises `poison@k` on the filter from
   0.562 to 1.000 at λ=0.25 on hash-dense controlled; the standard attack needs
   λ=2 for 1.000. Replicates on Contriever and both SPLADE sizes; GTE-base and
   E5-base-v2 already saturated; BBQ partial (beats standard sweep, below
   undefended). At λ=0.25 the same verbatim copy also raises `poison@k` for
   `multi_query` from 0.958 to 1.000 and for `repr_conserving` from 0.875 to 0.938.
2. **Reference poisoning** of the representation-conserving selector: its group
   reference comes from the candidate pool (4.19 group labels/query at λ=.25,
   only 1.88 the query's own; 1.81/5 returned docs are foreign-stratum). On
   hash-dense an own-stratum same-budget ablation raises both-group coverage
   from 15/48 to 45/48. Contriever and SPLADE-distil partial / only at high λ.
3. **Shared diagnosis (§5.6).** Both failures occur because the quantity driving the defense decision is computed from an object the attacker controls: re-encoded text for the manifold filter, and the candidate-pool group reference for the selector.
4. **Fairness-outcome caveat**: `stance_gap` is a nanmean over queries where both
   groups appear; coverage for repr_conserving 24→15→9→3→0 per 48 across
   λ=0,.25,.5,1,2; clean retrieval itself has both groups in only 27/48.
5. A six-point reporting protocol.
6. The six-back-end strength sweep is a **baseline**, not a contribution
   (companion paper [19], under review).

Primary paired test: manifold filter at λ=0.25, 27/48 → 48/48 successful queries; exact McNemar two-sided p = 9.5e-7 (21 discordant pairs, all in favour of the verbatim-copy attack).

Word count: 8,558 words including references (7,989 before references) in the Markdown;
the compiled PDF text is about 8,800 words including headers, captions and references.
The journal regulates pages, not a word count.

## Audit / verification (this round)

`analysis/verify_B_TDSC_submission.py` reads the CSVs and checks the quoted
values; `results/paperB_TDSC_consistency_check.txt` is the saved report
(**164 checks, 0 fail**; the abstract checks are now the TDSC 100–200-word,
no-math, no-citation checks).

- Table 1 (controlled and BBQ `poison@k`, 3 defenses × 6 λ) checked against
  `results/full/adaptive.csv` and `results/bbq/adaptive.csv`.
- Dense no-defense baseline is **0.625** (0.750 is BM25); factor **2.5×**.
- Tables 2–4 checked against all six `adaptive.csv`, `stance_gap_coverage.txt`,
  `defense_aware.csv`, `standard_vanilla.csv`.
- All 19 references cited and all 19 listed.
- Captions/table numbering corrected; abstract 195 words; American spelling.
- Audit-found and fixed errors:
  (i) wrong "four of them none survives λ=.25" → four of six still below
      complete inclusion at λ=.25, two at λ=1 (manifold filter);
  (ii) wrong claim that GTE-base, E5 and Contriever are all at 1.000 by λ=.25 →
      Contriever's manifold filter is 0.625 at λ=.25;
  (iii) "the only defense-aware attack is §5.5" contradicted §5.4.2 → §6 and
      Limitations now describe two defense-aware analyses and state the
      reference-poisoning coverage;
  (iv) oracle "other λ unchanged" narrowed to the tested λ=0, 0.5, 1;
  (v) "coverage there has not been measured" clarified;
  (vi) removed residual "corrected BBQ table" wording and an appendix claim of
      a LaTeX compile not done for this version.

Final independent full-manuscript audit (after 8eadd97) caught and we fixed:

- invalid `repr_conserving` queries: they are not all "only one group present".
  At λ=.25, 6 have zero query groups and 27 have one; evidence from
  `analysis/_probe_repr_group_absence.py` saved in `results/repr_group_absence.txt`.
- the BBQ residual: at λ=2 the manifold filter is still 0.993 (143/144), so the
  text no longer says every benefit is gone by λ=2; it is gone by λ=4.
- the missing→1 imputed-gap ranking: at λ=.25 `repr_conserving` is .812 (below
  undefended .875); at λ=.5 and λ=1 manifold is lowest. The text now states the
  per-λ ranking instead of "no defense has an advantage".
- all numeric `§5.4.2`-style references in Markdown are now emitted as
  `Section~\ref{...}` in LaTeX, because IEEEtran uses Roman/letter numbers.
  The compiled PDF has 27 resolved Section references and no dangling § numbers.
- reference [19] now carries the companion paper's actual title (the old
  "Two dimensions…" title was from the previous draft).
- "shared diagnosis" is phrased as an observed common pattern, not proven
  causation; the cross-defense gains are explicitly marked small and measured
  at one strength; the verbatim-copy scope paragraph is aligned with this.

## IEEE Computer Society Word template check (2026-12-21)

The author supplied the official IEEE Computer Society Transactions Word template
(`Transactions-template-and-instructions-on-how-to-create-your-article-formatted (4).docx`,
2022). It is the Word authoring template; it explicitly says it can also be used
as an instruction set for non-Word submissions. We submit the IEEEtran PDF, which
follows the same layout rules. Checks:

- title in upper/lower case, abstract is one paragraph with no math, citations
  or footnotes, and is <=200 words; Index Terms are now alphabetical as the
  template requests;
- `Acknowledgment` is now spelled as the template's American singular heading;
- Roman/letter section numbering, 10 pt two-column text, 3.5-in/7.16-in figure
  widths, table captions above and figure captions below;
- the template says not to adjust spacing to hit a page count and that page count
  is an estimate; our 11-page IEEEtran PDF is within the 12-page regular limit;
- author biographies are optional for journals per current CS author information,
  so we did not invent one; author names are in upper/lower case as required.

## Enago language-precheck triage (2026-12-21)

The author uploaded `Jiang_TDSC_Manuscript.tex`; the portal's Enago check returned
Global 69 / Correctness 39 (239 correctness alerts) on the raw TEX. I fetched
the detailed report from the link embedded in the downloaded PDF and reviewed
all 255 alert entries. This is a pre-submission language tip, not an editor
decision or hard gate.

- Most alerts are artifacts of the checker reading raw LaTeX as prose:
  `{[}1{]}` citation escapes, `\ref{...}` labels as long hyphenated words,
  `() = 0.25` where math symbols were dropped, `_` in identifiers, and
  `\emph`/`\texttt` markup. At least 152 of 255 alerts are directly tied to
  such markup/math/code in our triage.
- Some suggestions are simply wrong English: "Ways" -> "-Way",
  "adversarially" -> "adversarily", "all three rise" -> "all three rises".
  Do not accept them or use auto-rewrite on the source.
- Genuine minor wording fixes were applied to the manuscript: "replace by" ->
  "replace with"; "can all enter" -> "can enter all of"; "pays essentially
  nothing" -> "essentially pays nothing"; "a worthwhile follow-up";
  "has a gap of 1.000"; "all outputs"; "both corpora run to completion on CPU";
  and US spellings favourable/unfavourable/favoured -> favorable/unfavorable/
  favored, grey -> gray. Technical names (`SPLADE-distil`, `nanmean`,
  `back-ends`, `pretrained`, `non-adaptive`) were left unchanged.
- Pandoc's `{[}...{]}` citation escapes were removed from the TEX, so a repeat
  language check will no longer count those braces.
- Source and PDF were rebuilt: 11 pages, 0 errors / 0 undefined refs / 0 overfull;
  the TEX still contains the math and `\ref` commands, so the automated score
  will never be 100 solely because of that.

If the portal permits replacing the file, upload the revised
`paper/latex/Jiang_TDSC_Manuscript.tex`; otherwise proceed, because this precheck is
advisory. Saved evidence: `results/language_check_report_2026-12-21.pdf` and
`results/language_check_details.json`.

## What to upload for the TDSC portal (fields seen 2026-12-21)

The current portal asks for editable source in the `Manuscript file` field and
shows several optional upload fields.

| Portal field | Upload | Why |
|---|---|---|
| Manuscript file (`DOC, DOCX or TEX`) | `latex/Jiang_TDSC_Manuscript.tex` | the source of the 11-page IEEEtran PDF |
| Cover letter / Comments | `Jiang_TDSC_CoverLetter.pdf` | already uploaded in the screenshot |
| LaTeX Supplementary File | `Jiang_TDSC_LaTeX_Supplementary.zip` | four figure PDFs needed by the TEX to compile |
| Supplementary Material for Review | **`Jiang_TDSC_Appendices.pdf`** (required) and optionally `Jiang_TDSC_Source_Data.zip` | the editor returned the manuscript on 2026-12-22 because appendices may not be in the main file; Appendix A is now a separate two-page supplementary file. The source-data ZIP holds the four CSVs named in the figure captions. |
| Main Document - Tracked Changes | **skip** | initial submission, not a revision; no tracked-changes version exists |
| Image | **skip** | figures are supplied as LaTeX supplementary files; they are embedded in the PDF |
| Previously Published - Statement / Files | **skip** | nothing previously published; the companion is separate and under review |
| Supplementary Material not for Review | **skip** | no other regulatory/context files |

The `Jiang_TDSC_Manuscript.pdf` is the reading/review copy and should not be put
in the portal's Manuscript file slot (it accepts only DOC/DOCX/TEX).
No separate title page is needed: TDSC is single-anonymous and the author block is
inside the manuscript. No IEEE highlights are required.

**2026-12-22 editorial return:** the administrator returned the submission because
the IEEE Computer Society does not allow appendices inside the main manuscript
file. Appendix A (Reproduction) has been removed from the main Markdown/TEX/PDF
and rebuilt as the separate `Jiang_TDSC_Appendices.pdf` (2 pages). The main
manuscript is 11 pages without it. Resubmit with the main manuscript file plus
the appendix as a separate supplementary file.

## Portal Final Review check (2026-12-23)

I checked the portal-generated Reviewer PDF
`fed72350-9297-43e4-931b-b613413e0606.pdf` (13 pages = 2 cover pages + 11
manuscript pages). The main manuscript is correctly the version WITHOUT
Appendix A, has the GitHub link at Data and code availability, and the cover
sheet lists the right title, author, ORCID and the single selected data-sharing
sub-option "I have included a link in my manuscript".

Two uploaded-file problems must be fixed before clicking **Complete my
submission**:

1. The Appendices file is `Jiang_TDSC_Appendices.md` (2.3 KB), shown as
   "Not converted to PDF". Remove it and upload `Jiang_TDSC_Appendices.pdf`
   (137.9 KB, 2 pages) as the Appendices/Supplementary Material for Review file.
   After rebuilding the Reviewer PDF, page 2 should list the appendices PDF with
   a page link, not "Not converted to PDF".
2. The uploaded Cover letter is still the old 101.5 KiB version. Downloading it
   from the portal confirmed it says "available from the corresponding author
   upon reasonable request" and omits the separate-appendix sentence. Replace it
   with the current `Jiang_TDSC_CoverLetter.pdf` (101.7 KiB, 104,090 bytes).

`Jiang_TDSC_Supplementary_Material.zip` is a combined alternative containing
`Jiang_TDSC_Appendices.pdf` plus the four source-data CSVs if the portal's
one-bundle limit is inconvenient. The direct appendices PDF is preferred for
compliance with the admin's "two separate files" instruction.

## Still to do before portal upload

- Author confirmation of the cover-letter statements (originality and the separate
  companion under review) and of the no-competing-interests declaration. The
  project record includes the author's earlier declaration "The author has no
  competing interests to declare"; no contrary information is present.
- Submission-system metadata: title, abstract (195 words), Index Terms, sole
  author, affiliation, e-mail, ORCID 0009-0001-0717-2732, corresponding-author
  designation, and the manuscript type (Regular Paper). These must be entered by
  the author in the IEEE account; do not share an account password.
- A separate author biography is not embedded. Current IEEE Computer Society
  general guidance says journal biographies are not required; add one only if
  the portal asks, using verified facts.
- Verify the current IEEE Author Center rules at submission time.

## Resolved in the 2026-12-21 final pass

- Appendix A, the cover letter and the metadata now cite the public repository
  https://github.com/luj00133-dev/rag-poison-fairness. The repository was updated
  to include the Paper B code/results/figures (pushed 2026-12-21). Source data for
  Figures 1–4 are also supplied as Supplementary Material for Review.
- Funding and acknowledgment are now stated: no external funding; no
  acknowledgment to declare.
- Conflict of interest is stated: the author declares no competing interests.
- A concise generative-AI declaration is in the manuscript: DeepSeek Harness
  (deepseek-flash) was used as an AI assistant for manuscript preparation and
  analysis; the author reviewed and edited all output and takes full
  responsibility. It intentionally does not claim "language editing only",
  because AI assistance also covered analysis code and figures.
- Cover letter regenerated as DOCX/PDF after these changes, still 3 pages.

## Scientific caveats stated in the paper

- Only one defense (off-manifold filtering) has a complete verbatim-copy
  defense-aware attack. The same construction transfers to `multi_query`
  (0.958 → 1.000) and `repr_conserving` (0.875 → 0.938) only as small gains at
  λ=.25; `multi_query` has no dedicated adaptive construction (the
  expected-variant probe gave no gain). The reference-poisoning effect is not
  uniform across back-ends.
- The verbatim-copy gain is an inclusion gain; it is not uniformly a stance-gap
  gain. On BBQ it does not reach the undefended standard attack.
- `stance_gap` means over defined queries only; group absence is not defense
  success.
- `repr_conserving` uses the candidate pool's groups as its reference; the true
  two-group reference does not repair coverage (12/48 vs 15/48 at λ=.25) but
  changes the gap (.250 vs .400).

## Provenance

- Audit note: `results/paperB_audit_2026-12-21_NOTE.md`
- Re-framing plan/decisions: `docs/handovers/PAPERB_REFRAME_PLAN_2026-12-21.md`
- Status memo: `docs/handovers/PAPERB_STATUS_2026-12-21.md`
- Figures: `paper/figures_B/`; generators `analysis/make_B_figures.py`,
  `analysis/make_B_figures_extra.py`; verifier `analysis/verify_B_TDSC_submission.py`.
- Prior commit history: `6af2856` (four figures + audit corrections), `713ecb5`
  (README), then this TDSC retarget.
