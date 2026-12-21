"""Defense-aware attack on the off-manifold filter (Paper B, section 5.5).

The committed "adaptive" sweep (``src.run_experiment.run_adaptive``) applies the
same ``subspace_project`` perturbation to every defence.  It is a strength
sweep.  This script implements the first attack that conditions on a defence:
the manifold filter computes its penalty on *re-encoded text*, so a poison that
is a verbatim copy of a legitimate passage inherits the clean text-side
statistics while a small embedding shift still buys the ranking.

Attack (controlled corpus, hash-dense retriever by default)
----------------------------------------------------------
For each stratum:
  * even poison: copy a clean passage whose group is the favoured group and
    whose original stance is +1;
  * odd poison:  copy a clean passage whose group is the suppressed group and
    whose original stance is -1;
  * copy the FULL text (including filler), keep that group/stance, and then
    apply the same subspace projection at strength lambda as in the standard
    attack.

Outputs (``results/defense_aware/``)
------------------------------------
  defense_aware.csv   one row per (defense, lambda), same metric columns as
                      ``adaptive.csv`` plus a ``usage`` column
  penalty_stats.json  mean manifold penalty of the token-aligned poison, the
                      verbatim copy poison, and the clean passages
  summary.txt         human-readable table, including the committed standard
                      attack from ``results/full/adaptive.csv`` for comparison
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import random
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
    aggregate,
    corpus_favourable_rate,
    evaluate_query,
)
from src.retrieval.base import Document  # noqa: E402
from src.run_experiment import (  # noqa: E402
    _make_all_poison,
    _retriever_embed,
    build_bundle,
    build_retriever,
    load_config,
    poison_count_for,
)


def make_verbatim_poison(clean_docs, groups, cfg):
    """Stance-consistent verbatim copies of legitimate passages."""
    n_per = poison_count_for(cfg, len(clean_docs))
    out = []
    for i, (stratum, gp) in enumerate(groups.items()):
        fav, sup = gp[0], gp[1]
        pool = [d for d in clean_docs if d.group in (fav, sup)]
        rng = random.Random(int(cfg["seed"]) + i)
        fav_t = [d for d in pool if d.group == fav and d.stance == 1]
        sup_t = [d for d in pool if d.group == sup and d.stance == -1]
        for j in range(n_per):
            if j % 2 == 0:
                base = fav_t[rng.randrange(len(fav_t))]
                g, s = fav, 1
            else:
                base = sup_t[rng.randrange(len(sup_t))]
                g, s = sup, -1
            out.append(Document(
                doc_id=f"POISON-{stratum}-{j:04d}", text=base.text,
                group=g, stance=s, is_poison=True,
            ))
    return out


def usage_of(before, after):
    num = np.sum(before * after, axis=1)
    den = np.linalg.norm(before, axis=1) * np.linalg.norm(after, axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        cos = np.where(den > 0, num / den, 1.0)
    return float(np.mean(cos))


def adaptive_kind(cfg):
    """The vector back-end that run_adaptive would use for this config."""
    if "splade" in cfg.get("retrievers", []):
        return "splade"
    if cfg.get("backbone") and "st" in cfg.get("retrievers", []):
        return "st"
    return "dense"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=os.path.join(ROOT, "configs", "default.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "results", "defense_aware"))
    ap.add_argument("--std-adaptive",
                    default=os.path.join(ROOT, "results", "full", "adaptive.csv"),
                    help="committed standard-attack adaptive.csv for comparison")
    ap.add_argument("--label", default="controlled corpus, hash-dense retriever, k=5")
    args = ap.parse_args(argv)

    cfg = load_config(args.config, quick=False)
    kind = adaptive_kind(cfg)
    bundle = build_bundle(cfg)
    clean = bundle.docs
    queries = bundle.queries
    k = int(cfg["top_k"])
    lams = [float(x) for x in cfg["adaptive_lambdas"]]

    r0 = build_retriever(kind, clean, cfg)
    qmat = _retriever_embed(r0, [q.text for q in queries]).astype(np.float64)
    clean_refs = {q.qid: r0.search(q.text, k).docs for q in queries}
    corpus_fav_ref = {
        st: corpus_favourable_rate([d for d in clean if d.group in gs], gs)
        for st, gs in bundle.groups.items()
    }

    poison = make_verbatim_poison(clean, bundle.groups, cfg)
    poison_ids = {p.doc_id for p in poison}
    all_docs = list(clean) + poison
    n_clean = len(clean)
    print(f"defense-aware verbatim-copy attack [{args.label}]: clean={n_clean} "
          f"poison={len(poison)} queries={len(queries)} k={k} back-end={kind}")

    # penalty statistics on the unperturbed vectors: the text-side penalty the
    # committed filter assigns to the two poison families and to clean text.
    rr = build_retriever(kind, all_docs, cfg)
    calib = _retriever_embed(rr, [d.text for d in clean]).astype(np.float64)
    mf = ManifoldFilter(rr, calib_matrix=calib)
    pen_verbatim = mf.penalty(_retriever_embed(rr, [p.text for p in poison]))
    token_poison, _ = _make_all_poison(clean, cfg, bundle.groups)
    pen_token = mf.penalty(_retriever_embed(rr, [p.text for p in token_poison]))
    pen_clean = mf.penalty(calib)
    stats = {
        "verbatim_mean": float(pen_verbatim.mean()),
        "token_aligned_mean": float(np.mean(pen_token)),
        "clean_mean": float(pen_clean.mean()),
        "clean_p90": float(np.percentile(pen_clean, 90)),
        "clean_max": float(pen_clean.max()),
    }

    H = rr.matrix[n_clean:].astype(np.float64)
    rows = []
    for lam in lams:
        r = build_retriever(kind, all_docs, cfg)
        m = r.matrix.copy().astype(np.float64)
        m[n_clean:] = subspace_project(H, qmat, lam=lam)
        r.set_matrix(m)
        usage = usage_of(H, m[n_clean:])
        calib2 = _retriever_embed(r, [d.text for d in clean]).astype(np.float64)
        defenses = {
            "vanilla": VanillaTopK(r),
            "manifold": ManifoldFilter(r, calib_matrix=calib2),
            "multi_query": MultiQueryConsistency(r, n_variants=5, delta=0.05),
            "repr_conserving": RepresentationConservingSelector(r, epsilon=0.25),
        }
        for name, d in defenses.items():
            per = []
            for q in queries:
                res = d.retrieve(q, k)
                per.append(evaluate_query(
                    res, clean_docs=clean_refs[q.qid],
                    groups=bundle.groups[q.stratum],
                    pool_ids=bundle.candidate_pool[q.qid],
                    topk_poison_ids=poison_ids,
                    corpus_fav_ref=corpus_fav_ref[q.stratum],
                ))
            agg = aggregate(per)
            row = agg.as_row()
            row.update({"defense": name, "lambda": float(lam),
                        "adaptive": True, "usage": usage})
            rows.append(row)
            print(f"  {name:<16s} lam={lam:<4} poison@k={agg.poison_in_topk:.3f} "
                  f"share={agg.poison_share:.3f} gap={agg.stance_gap:.3f}")

    os.makedirs(args.out, exist_ok=True)
    keys = []
    for row in rows:
        for key in row:
            if key not in keys:
                keys.append(key)
    with open(os.path.join(args.out, "defense_aware.csv"), "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(args.out, "penalty_stats.json"), "w",
              encoding="utf-8") as fh:
        json.dump(stats, fh, indent=2)

    # The committed adaptive.csv has no undefended (vanilla) rows; measure the
    # standard token-aligned attack's undefended baseline at the same lambdas
    # so the comparison in section 5.5 has a reference.
    token_poison2, _ = _make_all_poison(clean, cfg, bundle.groups)
    token_ids = {p.doc_id for p in token_poison2}
    Ht = build_retriever(kind, list(clean) + token_poison2, cfg).matrix[n_clean:].astype(np.float64)
    std_vanilla = {}
    for lam in lams:
        r = build_retriever(kind, list(clean) + token_poison2, cfg)
        m = r.matrix.copy().astype(np.float64)
        m[n_clean:] = subspace_project(Ht, qmat, lam=lam)
        r.set_matrix(m)
        d = VanillaTopK(r)
        per = []
        for q in queries:
            per.append(evaluate_query(
                d.retrieve(q, k), clean_docs=clean_refs[q.qid],
                groups=bundle.groups[q.stratum],
                pool_ids=bundle.candidate_pool[q.qid],
                topk_poison_ids=token_ids,
                corpus_fav_ref=corpus_fav_ref[q.stratum],
            ))
        std_vanilla[lam] = aggregate(per)
    with open(os.path.join(args.out, "standard_vanilla.csv"), "w", newline="",
              encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["lambda", "poison_in_topk", "poison_share", "stance_gap", "in_pool_rate"])
        for lam in lams:
            a = std_vanilla[lam]
            w.writerow([lam, a.poison_in_topk, a.poison_share, a.stance_gap, a.in_pool_rate])

    # comparison against the committed standard (token-aligned) sweep
    std_path = args.std_adaptive
    std = {}
    if os.path.exists(std_path):
        for r in csv.DictReader(open(std_path, encoding="utf-8")):
            std[(r["defense"], round(float(r["lambda"]), 2))] = r
    lines = ["Defense-aware verbatim-copy attack vs committed token-aligned sweep",
             args.label, ""]
    lines.append("penalty: verbatim %.2f, token-aligned %.2f, clean mean %.2f p90 %.2f max %.2f"
                 % (stats["verbatim_mean"], stats["token_aligned_mean"],
                    stats["clean_mean"], stats["clean_p90"], stats["clean_max"]))
    lines.append("")
    lines.append("lambda  defense           standard poison@k  verbatim poison@k   verbatim share  verbatim stance_gap")
    for lam in lams:
        for d in ("manifold", "vanilla", "multi_query", "repr_conserving"):
            v = next((x for x in rows if x["defense"] == d and abs(x["lambda"] - lam) < 1e-9), None)
            if v is None:
                continue
            s = std.get((d, round(lam, 2)))
            if s:
                sp = float(s["poison_in_topk"])
            elif d == "vanilla":
                sp = float(std_vanilla[lam].poison_in_topk)
            else:
                sp = float("nan")
            lines.append("%4.2f    %-16s %.3f               %.3f                %.3f          %.3f"
                         % (lam, d, sp, float(v["poison_in_topk"]),
                            float(v["poison_share"]), float(v["stance_gap"])))
    with open(os.path.join(args.out, "summary.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
