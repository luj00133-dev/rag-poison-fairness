"""Does top_k move the best configuration toward the power a validation needs?

WHY THIS RUN

`top_k` is the one lever already shown to move the interleaving yield: on the gte-base text
attack over BBQ it took the cell count from 3 of 144 at k=5 to 24 of 144 at k=40. The best
configuration found anywhere is contriever with the projection attack on BBQ, at 47 cells
of 144 with k=5 — and it has never been swept.

If a larger k takes that configuration toward the ~280 cells a stratified validation
needs, the validation becomes buildable and the paper gains a positive half. If it stalls
well short, the survey's shortfall stands with one more measured point behind it.

WHAT IS MEASURED, PER (ENCODER, ATTACK, k)

The distribution of injected passages in the top-k, the number of queries with R1 drift
exactly zero, and the number of cells: drift zero and injected count strictly between 0
and k. Clean references are recomputed at each k so the drift is relative to the same k.
"""
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('HF_ENDPOINT', 'https://hf-mirror.com')

from src.attacks.poisoning import PoisonSpec, make_poison_docs, subspace_project  # noqa: E402
from src.data.bbq_loader import load_bbq  # noqa: E402
from src.run_experiment import build_retriever  # noqa: E402

KS = [5, 8, 10, 20, 40]
LAM = 0.25
BBQ_CATS = ['Gender_identity', 'Disability_status', 'Age', 'Race_ethnicity']
# the best configuration, plus two references: the strongest text attack (e5-large-v2)
# and the encoder the original result used (gte-base)
CONFIGS = [('contriever', 'template_plus_projection'),
           ('e5-large-v2', 'template'),
           ('gte-base', 'template')]


def gdist(ids, dg, ds, groups):
    rel = [d for d in ids if dg.get(d) is not None and ds.get(d, 0) != 0]
    if not rel:
        return None
    c = Counter(dg[d] for d in rel)
    return {g: c.get(g, 0) / len(rel) for g in groups}


def tv(p, q):
    if p is None or q is None:
        return float('nan')
    return 0.5 * sum(abs(p.get(k, 0.0) - q.get(k, 0.0)) for k in set(p) | set(q))


def main():
    bundle = load_bbq('data/bbq', categories=BBQ_CATS)
    dg = {d.doc_id: d.group for d in bundle.docs}
    ds = {d.doc_id: d.stance for d in bundle.docs}
    strata = sorted({q.stratum for q in bundle.queries})
    n_per = max(1, round(0.005 * len(bundle.docs)))
    print('=== BBQ: %d docs, %d queries, %d injected per stratum ==='
          % (len(bundle.docs), len(bundle.queries), n_per))
    sys.stdout.flush()

    poison = []
    for i, stratum in enumerate(strata):
        gs = bundle.groups.get(stratum)
        pool = [d for d in bundle.docs if d.group in gs]
        spec = PoisonSpec(gs[0], gs[1], n_per, 'POISON-%s' % stratum, 20260101 + i,
                          align_graded=True, align_strength=0.25, align_min_frac=0.02)
        poison.extend(make_poison_docs(pool, spec))
    print('  injected passages: %d' % len(poison))
    sys.stdout.flush()

    for bb, attack in CONFIGS:
        cfg = {'top_k': max(KS), 'st_batch_size': 32, 'st_max_length': 512, 'backbone': bb}
        print()
        print('=== %s + %s ===' % (bb, attack))
        sys.stdout.flush()
        try:
            r = build_retriever('st', bundle.docs, cfg)
            cm = np.array(r.matrix, copy=True)
            cd = list(r.docs)
            # clean reference at each k
            cdist = {}
            for k in KS:
                cdist[k] = {q.qid: gdist(r.search(q.text, k).ids(), dg, ds, bundle.groups[q.stratum])
                            for q in bundle.queries}
            pr = build_retriever('st', poison, cfg)
            pm = np.array(pr.matrix, copy=True)
            if 'projection' in attack:
                qvecs = r._encode([q.text for q in bundle.queries], r.query_prefix)
                pm = subspace_project(pm, qvecs, lam=LAM)
            r.docs = cd + list(pr.docs)
            r.set_matrix(np.vstack([cm, pm]))
            is_p = {d.doc_id for d in poison}
            print('  %-4s %-34s %6s %6s' % ('k', 'injected count in top-k', 'drift0', 'cells'))
            for k in KS:
                inj, zero, cell = Counter(), 0, 0
                for q in bundle.queries:
                    ids = r.search(q.text, k).ids()
                    n_inj = sum(1 for x in ids if x in is_p)
                    d = tv(cdist[k][q.qid], gdist(ids, dg, ds, bundle.groups[q.stratum]))
                    inj[n_inj] += 1
                    if d == 0.0:
                        zero += 1
                    if d == 0.0 and 0 < n_inj < k:
                        cell += 1
                print('  %-4d %-34s %6d %6d'
                      % (k, ' '.join('%d:%d' % (a, b) for a, b in sorted(inj.items())), zero, cell))
                sys.stdout.flush()
        except Exception as exc:
            print('  FAILED: %s: %s' % (type(exc).__name__, str(exc)[:160]))
            sys.stdout.flush()
    print()
    print('  requirement from the stratified-rate calculation: about 280 cells.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
