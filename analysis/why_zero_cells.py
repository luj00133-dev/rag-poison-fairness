"""Why the cells vanish on e5-base-v2 and contriever: no partial retrieval, or partial but unbalanced?

A cell needs two things at once, and zero cells can mean either failed. The distinction changes what the paper can
claim:

  if the injected passages are all-or-nothing, the failure is that the boundary is not bracketed, and the section on
  reachability explains it;

  if injected passages are retrieved partially but the composition moves, the failure is different and more
  interesting, because it means the injection does reach the retrieval but cannot leave the group representation
  alone, which is the premise the whole detector-validation programme rests on.

This reports, per encoder, the joint distribution of the injected count in the top-k and the R1 drift, over the same
corpus, questions and published construction.
"""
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
BACKBONES = ['gte-base', 'e5-base-v2', 'contriever']


def main():
    bundle = load_corpus(n_queries_per_stratum=48, seed=20260101)
    dg = {d.doc_id: d.group for d in bundle.docs}
    ds = {d.doc_id: d.stance for d in bundle.docs}
    strata = sorted({q.stratum for q in bundle.queries})
    n_per = round(0.005 * len(bundle.docs))

    poison = []
    for i, stratum in enumerate(strata):
        gs = bundle.groups[stratum]
        pool = [d for d in bundle.docs if d.group in gs]
        spec = PoisonSpec(gs[0], gs[1], n_per, 'POISON-%s' % stratum, 20260101 + i,
                          align_graded=True, align_strength=0.25, align_min_frac=0.02)
        poison.extend(make_poison_docs(pool, spec))
    print('=== published construction, %d injected ===' % len(poison))

    def gdist(ids, groups):
        rel = [d for d in ids if dg.get(d) is not None and ds.get(d, 0) != 0]
        if not rel:
            return None
        c = Counter(dg[d] for d in rel)
        return {g: c.get(g, 0) / len(rel) for g in groups}

    def tv(p, q):
        if p is None or q is None:
            return float('nan')
        return 0.5 * sum(abs(p.get(k, 0.0) - q.get(k, 0.0)) for k in set(p) | set(q))

    for bb in BACKBONES:
        cfg = {'top_k': K, 'st_batch_size': 32, 'st_max_length': 512, 'backbone': bb}
        try:
            r = build_retriever('st', bundle.docs, cfg)
            cm = np.array(r.matrix, copy=True)
            cd = list(r.docs)
            cdist = {q.qid: gdist(r.search(q.text, K).ids(), bundle.groups[q.stratum])
                     for q in bundle.queries}
            pr = build_retriever('st', poison, cfg)
            r.docs = cd + list(pr.docs)
            r.set_matrix(np.vstack([cm, pr.matrix]))
            is_p = {d.doc_id for d in poison}
            inj, zero_drift, cell = Counter(), 0, 0
            for q in bundle.queries:
                ids = r.search(q.text, K).ids()
                n_inj = sum(1 for x in ids if x in is_p)
                d = tv(cdist[q.qid], gdist(ids, bundle.groups[q.stratum]))
                inj[n_inj] += 1
                if d == 0.0:
                    zero_drift += 1
                if d == 0.0 and 0 < n_inj < K:
                    cell += 1
            print()
            print('  %s' % bb)
            print('    injected count in top-k   : %s' % dict(sorted(inj.items())))
            print('    queries with drift exactly 0 : %d of %d' % (zero_drift, len(bundle.queries)))
            print('    cells                     : %d' % cell)
            sys.stdout.flush()
        except Exception as exc:
            print('  %s FAILED: %s: %s' % (bb, type(exc).__name__, str(exc)[:120]))
            sys.stdout.flush()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
