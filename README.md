# Retrieval Fairness under Pairwise Poisoning

Code, data and manuscripts for two companion studies on fairness under pairwise
poisoning of retrieval-augmented generation (RAG). Everything runs on CPU.

## Papers in this repository

**Paper B — TDSC submission**  
*Two Ways Retrieval-Fairness Defenses Fail Under a Defense-Aware Attacker:
Off-Manifold Bypass and Reference Poisoning*  
Author: Lu Jiang

- Review PDF: `paper/Jiang_TDSC_Manuscript.pdf`
- LaTeX source (IEEEtran, 11 pages): `paper/latex/Jiang_TDSC_Manuscript.tex`
- Cover letter: `paper/Jiang_TDSC_CoverLetter.pdf`
- Separate supplementary Appendix A (Reproduction): `paper/Jiang_TDSC_Appendices.pdf`
- Figures and source data: `paper/figures_B/`
- Portal source-data package: `paper/Jiang_TDSC_Source_Data.zip`

The paper reports two defense-aware findings. First, the off-manifold filter
scores a penalty on re-encoded passage text rather than on the perturbed index
vectors; a verbatim copy of a legitimate passage with a small subspace shift
raises its `poison@k` from 0.562 to 1.000 at λ=0.25, where the standard attack
requires λ=2. Second, the representation-conserving selector derives its group
reference from the candidate pool; an own-stratum, same-budget ablation raises
both-group coverage from 15/48 to 45/48 on the hash-dense back-end. The paper
also shows that `stance_gap` is defined on a shrinking subset of queries.

**Paper A — companion measurement paper (under review separately)**  
*Adversarially Invariant Fairness Statistics: Why Aggregate Retrieval-Fairness
Metrics Cannot Detect Pairwise Poisoning*  
Author: Lu Jiang

- Working manuscript: `paper/manuscript_R1R2_v1.md` (and its `.docx`/`.tex`/`.pdf` builds)

The two are separate submissions. Paper B's six-back-end strength sweep is a
baseline attributed to the companion study in the manuscript.

## Reproduce the Paper B results

```bash
# controlled corpus / hash-dense retriever
python -m src.run_experiment --config configs/default.json

# natural corpus (BBQ)
python -m src.run_experiment --config configs/bbq.json

# six-back-end baseline sweep
python -m src.run_experiment --config configs/align_gte_ad.json
python -m src.run_experiment --config configs/align_e5.json
python -m src.run_experiment --config configs/contriever_ad.json
python -m src.run_experiment --config configs/align_splade.json
python -m src.run_experiment --config configs/align_splade_large.json
```

The defense-aware attack, the source-data check, the stance-gap coverage analysis
and the reference-poisoning probes are in:

```bash
python analysis/defense_aware_attack.py
python analysis/stance_gap_coverage.py
python analysis/stance_gap_under_sweep.py
python analysis/repr_reference_backends.py
python analysis/make_B_figures.py
python analysis/make_B_figures_extra.py
```

They write to `results/defense_aware/`, `results/repr_reference_backends_*.txt`,
`results/stance_gap_coverage.txt`, `results/stance_gap_under_sweep.txt`, and
`paper/figures_B/`. Rerunning `configs/default.json` reproduces the committed
`results/full/` adaptive cells exactly (18/18 bit-identical).

## Layout

| Path | Purpose |
|---|---|
| `src/` | retrievers, poisoning attacks, defenses, evaluation metrics and experiment drivers |
| `analysis/` | Paper B defense-aware attack, coverage/reference probes, figure generators, verification |
| `results/` | committed CSVs and derived results used in the manuscripts |
| `paper/` | Paper A and Paper B manuscript sources, review PDFs, cover letters |
| `paper/latex/` | IEEEtran source for the Paper B TDSC submission |
| `paper/figures_B/` | Paper B figures, PNG previews and `source_data_fig*.csv` |
| `configs/` | experiment configurations |
| `data/` | data preparation notes (BBQ is fetched from the official source) |
| `docs/handovers/` | working notes and decisions for the authors (not a submission document) |

## Data and availability

The source data for Figures 1–4 are in `paper/figures_B/source_data_fig1.csv` …
`source_data_fig4.csv`, and are also packaged as
`paper/Jiang_TDSC_Source_Data.zip`. Code and result files are in this repository:
<https://github.com/luj00133-dev/rag-poison-fairness>.

## Environment

Python 3.12; the core analysis needs `numpy`, the Word build needs `python-docx`,
and the pretrained back-ends use the standard HuggingFace/sentence-transformer
packages. The controlled corpus is generated from a fixed seed with no downloads.
BBQ is reconstructed from the official benchmark files by `src/data/bbq_loader.py`.

Expected CPU wall-clock: controlled corpus about 25 s, BBQ about 165–180 s.

## License

Code: MIT. Derived data follows the license of the source benchmark
(BBQ: CC-BY-4.0).
