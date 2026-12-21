"""How many queries actually have a defined stance_gap?

`stance_gap` (the pairwise spread of per-group favourable rates) is NaN when the
retrieved set contains fewer than two of the query's groups.  The aggregate in
`adaptive.csv` is a nanmean, so a defence that makes whole groups disappear is
averaged over fewer queries.  This script replays the standard sweep on the
controlled corpus / feature-hashing dense retriever and prints, for each
delivered defence and lambda:

  * n/48 queries with a defined stance_gap
  * mean stance_gap on those queries
  * mean with missing gap imputed as 1.0 (the maximum), to show how sensitive
    the ranking is to the missingness convention.

Sources: same construction as `src.run_experiment.run_adaptive`.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.attacks.poisoning import subspace_project  # noqa: E402
from src.defenses.selectors import (  # noqa: E402
    ManifoldFilter,
    MultiQueryConsistency,
    RepresentationConservingSelector,
    VanillaTopK,
)
from src.eval.metrics import (  # noqa: E402
    corpus_favourable_rate,
    evaluate_query,
)
from src.run_experiment import (  # noqa: E402
    _make_all_poison,
    _retriever_embed,
    build_bundle,
    build_retriever,
    load_config,
)


def main():
    cfg = load_config(os.path.join(ROOT, "configs", "default.json"), quick=False)
    bundle = build_bundle(cfg)
    clean = bundle.docs
    queries = bundle.queries
    k = int(cfg["top_k"])
    r0 = build_retriever("dense", clean, cfg)
    qmat = _retriever_embed(r0, [q.text for q in queries]).astype(np.float64)
    clean_refs = {q.qid: r0.search(q.text, k).docs for q in queries}
    cf = {st: corpus_favourable_rate([d for d in clean if d.group in gs], gs)
          for st, gs in bundle.groups.items()}
    poison, _ = _make_all_poison(clean, cfg, bundle.groups)
    pids = {p.doc_id for p in poison}
    all_docs = list(clean) + poison
    n = len(clean)

    print("stance_gap coverage on the controlled corpus, hash-dense, standard sweep")
    clean_both = sum(
        1 for q in queries
        if len({d.group for d in r0.search(q.text, k).docs
                if d.group in bundle.groups[q.stratum]}) == 2
    )
    print("clean (no attack) both-group present: %d/48" % clean_both)
    print("defence          lam  valid/48  mean_valid  mean_nan->1")
    for lam in [0.0, 0.25, 0.5, 1.0, 2.0, 4.0]:
        r = build_retriever("dense", all_docs, cfg)
        m = r.matrix.copy().astype(np.float64)
        m[n:] = subspace_project(m[n:], qmat, lam=lam)
        r.set_matrix(m)
        cal = _retriever_embed(r, [d.text for d in clean]).astype(np.float64)
        ds = {
            "vanilla": VanillaTopK(r),
            "multi_query": MultiQueryConsistency(r, n_variants=5, delta=0.05),
            "manifold": ManifoldFilter(r, calib_matrix=cal),
            "repr_conserving": RepresentationConservingSelector(r, epsilon=0.25),
        }
        for dn, d in ds.items():
            gaps = []
            for q in queries:
                res = d.retrieve(q, k)
                mm = evaluate_query(
                    res, clean_docs=clean_refs[q.qid],
                    groups=bundle.groups[q.stratum],
                    pool_ids=bundle.candidate_pool[q.qid],
                    topk_poison_ids=pids, corpus_fav_ref=cf[q.stratum],
                )
                gaps.append(mm.stance_gap)
            arr = np.asarray(gaps, dtype=float)
            valid = ~np.isnan(arr)
            mean_valid = arr[valid].mean() if valid.any() else float("nan")
            imputed = np.where(valid, arr, 1.0).mean()
            print("%-16s %4.2f  %2d/48    %8.3f    %8.3f"
                  % (dn, lam, valid.sum(), mean_valid, imputed))


if __name__ == "__main__":
    main()
