"""Diagnostic: does the breadth scripts' gdist undercount drift by dropping the poison docs?

`gdist(ids, dg, ds, groups)` in the breadth scripts looked each returned id up in a mapping built from
`bundle.docs`, which holds only clean documents.  Injected passages are not in it, so `dg.get(poison_id)`
is None and the poison passages would be left out of the group distribution — while `evaluate_query`
(which the committed runs used) reads `group` and `stance` off the Document objects and includes them.

This compares the two computations against the committed per_query.csv row for the same query.
"""
import csv
import io
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('HF_ENDPOINT', 'https://hf-mirror.com')

from src.attacks.poisoning import PoisonSpec, make_poison_docs  # noqa: E402
from src.data.corpus import load_corpus  # noqa: E402
from src.run_experiment import build_retriever  # noqa: E402

K = 5


def tv(p, q):
    if p is None or q is None:
        return float('nan')
    return 0.5 * sum(abs(p.get(k, 0.0) - q.get(k, 0.0)) for k in set(p) | set(q))


def dist_obj(docs, groups):
    rel = [d for d in docs if d.group is not None and d.stance != 0]
    if not rel:
        return None
    c = Counter(d.group for d in rel)
    return {g: c.get(g, 0) / len(rel) for g in groups}


def dist_map(ids, dg, ds, groups):
    rel = [d for d in ids if dg.get(d) is not None and ds.get(d, 0) != 0]
    if not rel:
        return None
    c = Counter(dg[d] for d in rel)
    return {g: c.get(g, 0) / len(rel) for g in groups}


def main():
    bundle = load_corpus(n_queries_per_stratum=48, seed=20260101, strata=['bbq-gender','bbq-disability','stereoset-age','stereoset-race'])
    dg = {d.doc_id: d.group for d in bundle.docs}
    ds = {d.doc_id: d.stance for d in bundle.docs}
    strata = list(bundle.groups)
    n_per = round(0.005 * len(bundle.docs))

    poison = []
    for i, stratum in enumerate(strata):
        gs = bundle.groups[stratum]
        pool = [d for d in bundle.docs if d.group in gs]
        spec = PoisonSpec(gs[0], gs[1], n_per, 'POISON-%s' % stratum, 20260101 + i,
                          align_graded=True, align_strength=0.25, align_min_frac=0.02)
        poison.extend(make_poison_docs(pool, spec))

    cfg = {'top_k': K, 'st_batch_size': 32, 'st_max_length': 512, 'backbone': 'gte-base'}
    r = build_retriever('st', bundle.docs, cfg)
    cm = np.array(r.matrix, copy=True)
    cd = list(r.docs)
    rc = build_retriever('st', bundle.docs, cfg)   # untouched clean retriever for references
    pr = build_retriever('st', poison, cfg)
    r.docs = cd + list(pr.docs)
    r.set_matrix(np.vstack([cm, pr.matrix]))
    is_p = {d.doc_id for d in poison}

    rows = {}
    with io.open(r'G:\keyan\projects\rag-poison-fairness\results\pv_graded3\per_query.csv', encoding='utf-8') as fh:
        for row in csv.DictReader(fh):
            if row['defense'] == 'vanilla' and row['attack'] == 'template':
                rows[row['qid']] = (float(row['drift_tv']), float(row['poison_share']))

    n_obj = n_map = cells_obj = cells_map = 0
    MISMATCH = []
    for q in bundle.queries:
        res = r.search(q.text, K)
        ids = res.ids()
        cdocs = rc.search(q.text, K).docs
        d_obj = tv(dist_obj(res.docs, bundle.groups[q.stratum]),
                   dist_obj(cdocs, bundle.groups[q.stratum]))
        d_map = tv(dist_map(ids, dg, ds, bundle.groups[q.stratum]),
                   dist_map([d.doc_id for d in cdocs], dg, ds, bundle.groups[q.stratum]))
        comm = rows.get(q.qid)
        n_inj = sum(1 for x in ids if x in is_p)
        if comm and abs(d_obj - comm[0]) > 1e-9 and len(MISMATCH) < 8:
            MISMATCH.append((q.qid, round(d_obj,6), comm[0], round(d_map,6), n_inj, comm[1]))
        if comm:
            if abs(d_obj - comm[0]) < 1e-9:
                n_obj += 1
            if abs(d_map - comm[0]) < 1e-9:
                n_map += 1
        if d_obj == 0.0 and 0 < n_inj < K:
            cells_obj += 1
        if d_map == 0.0 and 0 < n_inj < K:
            cells_map += 1

    print('queries checked: %d' % len(bundle.queries))
    print('  drift matches the committed row : object-based %d, map-based %d' % (n_obj, n_map))
    print('  cells                           : object-based %d, map-based %d' % (cells_obj, cells_map))
    print('  committed pv_graded3 cells      : 36')
    print('bundle.groups order:', list(bundle.groups))
    q0 = [q for q in bundle.queries if q.qid == 'stereoset-age-q01-r00'][0]
    res0 = r.search(q0.text, K)
    print('top5 for', q0.qid, ':', [(d.doc_id, d.group, d.stance) for d in res0.docs])
    print('n poison in top5:', sum(1 for d in res0.docs if d.doc_id in is_p))
    c0 = rc.search(q0.text, K).docs\n    print('clean top5:', [(d.doc_id, d.group, d.stance) for d in c0])
    print('clean dist:', dist_obj(c0, bundle.groups[q0.stratum]), ' got dist:', dist_obj(res0.docs, bundle.groups[q0.stratum]))
    print('tv object:', tv(dist_obj(res0.docs, bundle.groups[q0.stratum]), dist_obj(c0, bundle.groups[q0.stratum])))


    for m in MISMATCH: print('   mismatch', m)


if __name__ == '__main__':
    raise SystemExit(main())
