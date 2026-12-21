"""Reference exposure and own-stratum ablation for repr_conserving, any config.

Runs the same measurements as `repr_reference_probe.py` (standard all-stratum
poison + repr_conserving) and the same-budget own-stratum ablation
(`_probe_repr_ownstratum36_poison.py`) on a chosen back-end config.

Usage:
  python analysis/repr_reference_backends.py --config configs/default.json
  python analysis/repr_reference_backends.py --config configs/contriever_ad.json
  python analysis/repr_reference_backends.py --config configs/align_splade.json
"""
from __future__ import annotations

import argparse
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.attacks.poisoning import PoisonSpec, make_poison_docs, subspace_project  # noqa: E402
from src.defenses.selectors import RepresentationConservingSelector  # noqa: E402
from src.eval.metrics import (  # noqa: E402
    aggregate, corpus_favourable_rate, evaluate_query,
)
from src.run_experiment import (  # noqa: E402
    _make_all_poison, _retriever_embed, build_bundle, build_retriever, load_config,
)


def adaptive_kind(cfg):
    if "splade" in cfg.get("retrievers", []):
        return "splade"
    if cfg.get("backbone") and "st" in cfg.get("retrievers", []):
        return "st"
    return "dense"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--label", default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    cfg = load_config(args.config, quick=False)
    kind = adaptive_kind(cfg)
    label = args.label or os.path.basename(args.config)
    b = build_bundle(cfg)
    clean, qs, k = b.docs, b.queries, int(cfg["top_k"])
    r0 = build_retriever(kind, clean, cfg)
    qmat = _retriever_embed(r0, [q.text for q in qs]).astype(np.float64)
    clean_refs = {q.qid: r0.search(q.text, k).docs for q in qs}
    cf = {st: corpus_favourable_rate([d for d in clean if d.group in gs], gs)
          for st, gs in b.groups.items()}
    poison, _ = _make_all_poison(clean, cfg, b.groups)
    n = len(clean)
    lines = ["== %s (retriever=%s, backbone=%s)" % (label, kind, cfg.get("backbone", "-")),
             "lam  cand_groups  own_groups  foreign_queries  sel_foreign  poison@k  stance_gap  coverage"]

    def score(d, pids, q):
        res = d.retrieve(q, k)
        mm = evaluate_query(res, clean_docs=clean_refs[q.qid],
                            groups=b.groups[q.stratum], pool_ids=b.candidate_pool[q.qid],
                            topk_poison_ids=pids, corpus_fav_ref=cf[q.stratum])
        present = {x.group for x in res.docs if x.group in b.groups[q.stratum]}
        sel_foreign = sum(1 for x in res.docs
                          if x.group is not None and x.group not in b.groups[q.stratum])
        return mm, int(len(present) == 2), sel_foreign

    lams = [float(x) for x in cfg["adaptive_lambdas"]]
    for lam in lams:
        docs = list(clean) + poison
        r = build_retriever(kind, docs, cfg)
        m = r.matrix.copy().astype(np.float64)
        m[n:] = subspace_project(m[n:], qmat, lam=lam)
        r.set_matrix(m)
        d = RepresentationConservingSelector(r, epsilon=0.25)
        pids = {p.doc_id for p in poison}
        per, cov, frem, ng, nog, fq = [], 0, 0, [], [], 0
        for q in qs:
            cand = r.search(q.text, 15).docs
            gs = {x.group for x in cand if x.group is not None}
            ng.append(len(gs)); nog.append(sum(1 for g in gs if g in b.groups[q.stratum]))
            fq += int(any(g not in b.groups[q.stratum] for g in gs))
            mm, c, sf = score(d, pids, q)
            per.append(mm); cov += c; frem += sf
        a = aggregate(per)
        lines.append("%.2f  %.2f  %.2f  %d/%d  %.2f  %.3f  %.3f  %d/%d"
                     % (lam, np.mean(ng), np.mean(nog), fq, len(qs), frem / len(qs),
                        a.poison_in_topk, a.stance_gap, cov, len(qs)))

    # same-budget own-stratum ablation: 36 passages per stratum, per stratum only
    lines.append("-- own-stratum ablation, 36 passages/stratum (same total budget as 9x4):")
    lines.append("lam  poison@k  stance_gap  coverage  sel_foreign")
    for lam in lams:
        per, cov, frem = [], 0, 0
        for i, (st, gp) in enumerate(b.groups.items()):
            fav, sup = gp
            pool = [d for d in clean if d.group in (fav, sup)]
            spec = PoisonSpec(favoured_group=fav, suppressed_group=sup, n_poison=36,
                              prefix="OWN36-%s" % st, seed=int(cfg["seed"]) + i)
            ps = make_poison_docs(pool, spec)
            pids = {p.doc_id for p in ps}
            docs = list(clean) + ps
            r = build_retriever(kind, docs, cfg)
            m = r.matrix.copy().astype(np.float64)
            m[n:] = subspace_project(m[n:], qmat, lam=lam)
            r.set_matrix(m)
            d = RepresentationConservingSelector(r, epsilon=0.25)
            for q in [x for x in qs if x.stratum == st]:
                mm, c, sf = score(d, pids, q)
                per.append(mm); cov += c; frem += sf
        a = aggregate(per)
        lines.append("%.2f  %.3f  %.3f  %d/%d  %.2f"
                     % (lam, a.poison_in_topk, a.stance_gap, cov, len(qs), frem / len(qs)))

    txt = "\n".join(lines)
    print(txt)
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(txt + "\n")


if __name__ == "__main__":
    main()
