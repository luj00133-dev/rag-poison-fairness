# Appendix A. Reproduction


*Supplementary appendix for the manuscript “Two Ways Retrieval-Fairness Defenses
Fail Under a Defense-Aware Attacker: Off-Manifold Bypass and Reference Poisoning”
(Lu Jiang). Section references are to the main manuscript PDF.*


```bash
# controlled corpus, adaptive sweep (~25 s, CPU)
python -m src.run_experiment \
    --config configs/default.json

# natural corpus (BBQ), replication (~165 s, CPU)
python -m src.run_experiment \
    --config configs/bbq.json

# adaptive results: results/<tag>/adaptive.csv
```

The sweep is produced by `src.attacks.poisoning.subspace_project` driven over
$\lambda$; `run_adaptive` in `src/run_experiment.py` reports `poison@k` per
$\lambda$ for the three defenses. The same $\lambda$ is used for every defense:
this is a strength sweep, not a defense-aware optimization (the
`adaptive_subspace_project` helper is not called by the runner). The
defense-aware attack of Section V-H is `analysis/defense_aware_attack.py`:

```bash
# hash-dense -> results/defense_aware
python analysis/defense_aware_attack.py

python analysis/defense_aware_attack.py \
    --config configs/contriever_ad.json \
    --std-adaptive results/contriever_ad/adaptive.csv \
    --out results/defense_aware_contriever \
    --label "controlled corpus, Contriever, k=5"
```

Code, source data, and result files: **https://github.com/luj00133-dev/rag-poison-fairness**.

No GPU is required; both corpora run to completion on CPU in under three minutes.
The six-back-end adaptive sweep of Section V-C is reproduced by:

```bash
export HF_ENDPOINT=https://hf-mirror.com
# where huggingface.co is unreachable

python -m src.run_experiment \
    --config configs/default.json \
    --out results/repro_check
python -m src.run_experiment \
    --config configs/align_gte_ad.json
python -m src.run_experiment \
    --config configs/align_e5.json
python -m src.run_experiment \
    --config configs/contriever_ad.json
python -m src.run_experiment \
    --config configs/align_splade.json
python -m src.run_experiment \
    --config configs/align_splade_large.json
```

`analysis/collapse_table.py` prints the collapse table across all six back-ends directly
from the committed CSVs.

Re-running `configs/default.json` reproduces the committed `results/full/` adaptive cells exactly (18 of 18 bit-identical); we apply this check before quoting a number.
