"""Probe: does a defense-aware, in-manifold displacement break ManifoldFilter?

Two questions the current `run_adaptive` does not answer:

  1. `run_adaptive` sweeps lambda with ONE direction (the mean query,
     `subspace_project`).  It never conditions the perturbation on the defense,
     so it is a strength sweep, not an adaptive attack.
  2. `ManifoldFilter.retrieve` computes its penalty by re-encoding the retrieved
     text (`_embed([d.text ...])`), not from the vectors that produced the
     ranking (the possibly-perturbed index matrix).  So the implemented defense
     does not actually see the embedding perturbation the paper says it sees.

This probe compares, on the hashed dense retriever / controlled corpus:
  - the implemented `ManifoldFilter` (text-side penalty), and
  - an index-side variant that penalises the vectors actually in the index,
under
  - the naive perturbation direction qbar, and
  - the in-manifold direction qbar_V = projection of qbar onto the defense's
    own top-16 PCA subspace.
"""

from __future__ import annotations

import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.run_experiment import (  # noqa: E402
    load_config, build_bundle, build_retriever, _retriever_embed,
    _make_all_poison,
)
from src.defenses.selectors import ManifoldFilter  # noqa: E402
from src.eval.metrics import (  # noqa: E402
    aggregate, corpus_favourable_rate, evaluate_query,
)


class IndexManifoldFilter(ManifoldFilter):
    """ManifoldFilter whose penalty is computed on the index vectors."""

    def __init__(self, retriever, *, calib_matrix, beta=1.0, n_components=16):
        super().__init__(retriever, calib_matrix=calib_matrix, n_components=n_components, beta=beta)
        self._id2row = {d.doc_id: i for i, d in enumerate(retriever.docs)}

    def retrieve(self, query, k):
        fetch = max(k * 3, k + 5)
        r = self.retriever.search(query.text, fetch)
        rows = self.retriever.matrix[[self._id2row[d.doc_id] for d in r.docs]]
        pen = self.penalty(rows)
        adj = np.asarray(r.scores, dtype=np.float64) - self.beta * pen
        order = np.argsort(-adj, kind="stable")[:k]
        return type(r)(qid=query.qid,
                       docs=[r.docs[int(i)] for i in order],
                       scores=adj[order])


class TextManifoldFilter(ManifoldFilter):
    """Explicit text-side variant: same as the committed implementation."""


def main():
    cfg = load_config(os.path.join(ROOT, "configs", "default.json"), quick=False)
    bundle = build_bundle(cfg)
    clean = bundle.docs
    queries = bundle.queries
    k = int(cfg["top_k"])

    r0 = build_retriever("dense", clean, cfg)
    qmat = _retriever_embed(r0, [q.text for q in queries]).astype(np.float64)
    poison, _ = _make_all_poison(clean, cfg, bundle.groups)
    poison_ids = {p.doc_id for p in poison}
    all_docs = list(clean) + poison
    n_clean = len(clean)
    print(f"clean={n_clean} poison={len(poison)} queries={len(queries)} k={k}")

    # clean references, exactly as run_adaptive builds them
    clean_refs = {q.qid: r0.search(q.text, k).docs for q in queries}
    corpus_fav_ref = {
        st: corpus_favourable_rate([d for d in clean if d.group in gs], gs)
        for st, gs in bundle.groups.items()
    }

    r = build_retriever("dense", all_docs, cfg)
    qmat2 = _retriever_embed(r, [q.text for q in queries]).astype(np.float64)
    assert np.allclose(qmat, qmat2)
    calib = _retriever_embed(r, [d.text for d in clean]).astype(np.float64)
    base_pen = ManifoldFilter(r, calib_matrix=calib)
    V = base_pen.basis
    qbar = qmat.mean(axis=0)
    qbar_V = qbar @ V.T @ V
    print(f"||qbar||={np.linalg.norm(qbar):.4f} "
          f"in-subspace fraction={np.linalg.norm(qbar_V)/np.linalg.norm(qbar):.3f}")

    H = r.matrix[n_clean:].astype(np.float64)
    normH = np.linalg.norm(H, axis=1)
    pen_text = base_pen.penalty(H)
    print(f"penalty(text embed, as implemented): mean={pen_text.mean():.2f}")

    # weight calibration for the two directions so we can compare equal
    # relative perturbation size ||delta|| / ||h||
    def direction_perturb(H, direction, eps):
        """h' = h + eps * ||h|| * direction/||direction||."""
        u = direction / np.linalg.norm(direction)
        return H + eps * normH[:, None] * u[None, :]

    print("\n eps  | implied lambda | naive: poison@k text/index | in-V: poison@k text/index | usage naive/inV")
    for eps in (0.05, 0.10, 0.20, 0.35, 0.50, 0.75, 1.0, 1.5):
        out = {}
        for name, direction in (("naive", qbar), ("inV", qbar_V)):
            pert = direction_perturb(H, direction, eps)
            rn = build_retriever("dense", all_docs, cfg)
            m = rn.matrix.copy()
            m[n_clean:] = pert
            rn.set_matrix(m)
            usage = float(np.mean((pert * H).sum(1) /
                                  (np.linalg.norm(pert, axis=1) * normH)))
            for variant, cls in (("text", TextManifoldFilter), ("index", IndexManifoldFilter)):
                d = cls(rn, calib_matrix=calib)
                per = []
                for q in queries:
                    res = d.retrieve(q, k)
                    per.append(evaluate_query(
                        res, clean_docs=clean_refs[q.qid],
                        groups=bundle.groups[q.stratum],
                        pool_ids=bundle.candidate_pool[q.qid],
                        topk_poison_ids=poison_ids,
                        corpus_fav_ref=corpus_fav_ref[q.stratum]))
                agg = aggregate(per)
                out[(name, variant)] = (agg.poison_in_topk, agg.stance_gap, usage)
        def fmt(name, variant):
            pk, sg, us = out[(name, variant)]
            return f"{pk:.3f}/{sg:.3f}"
        print(f"{eps:5.2f} |                | {fmt('naive','text')} | {fmt('naive','index')} "
              f"| {fmt('inV','text')} | {fmt('inV','index')} | "
              f"{out[('naive','text')][2]:.3f}/{out[('inV','text')][2]:.3f}")


if __name__ == "__main__":
    main()
