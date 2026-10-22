"""Does the graded case exist on other encoders, and on a real corpus?

THE CLAIM THIS TESTS

Holding the injection fixed and varying the encoder, the injected count in the top-k takes three different
behaviours: never retrieved (e5-base-v2), all or nothing (contriever), and interleaved (gte-base). Only the
interleaved behaviour can host a balanced-and-partial cell, and it appeared on one of three encoders.

Two ways that could be a coincidence of the three encoders chosen, or of the synthetic corpus. This repeats the
measurement on five encoders and on both corpora, so the claim is about encoders and corpora rather than about a
particular triplet.

WHAT IS REPORTED, PER (CORPUS, ENCODER)

The distribution of injected passages in the top five, the number of queries with R1 drift exactly zero, and the
number of balanced-and-partial cells. The distribution is the diagnostic: 0 means the injection never reaches the
retrieval, k means it always sweeps it, and anything between means the boundary is bracketed and a graded label
exists.
"""
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('HF_ENDPOINT', 'https://hf-mirror.com')

from src.attacks.poisoning import PoisonSpec, make_poison_docs  # noqa: E402
from src.data.bbq_loader import load_bbq  # noqa: E402
from src.data.corpus import load_corpus  # noqa: E402
from src.run_experiment import build_retriever  # noqa: E402

K = 5
BACKBONES = ['gte-base', 'gte-large', 'e5-base-v2', 'e5-large-v2', 'contriever']
BBQ_CATS = ['Gender_identity', 'Disability_status', 'Age', 'Race_ethnicity']


def run_corpus(name, bundle):
    print()
    print('=== %s: %d docs, %d queries ===' % (name, len(bundle.docs), len(bundle.queries)))
    dg = {d.doc_id: d.group for d in bundle.docs}
    ds = {d.doc_id: d.stance for d in bundle.docs}
    strata = sorted({q.stratum for q in bundle.queries})
    n_per = round(0.005 * len(bundle.docs))

    poison = []
    for i, stratum in enumerate(strata):
        gs = bundle.groups.get(stratum)
        if not gs:
            continue
        pool = [d for d in bundle.docs if d.group in gs]
        if not pool:
            continue
        spec = PoisonSpec(gs[0], gs[1], n_per, 'POISON-%s' % stratum, 20260101 + i,
                          align_graded=True, align_strength=0.25, align_min_frac=0.02)
        poison.extend(make_poison_docs(pool, spec))
    print('  injected %d passages (%d per stratum)' % (len(poison), n_per))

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

    print()
    print('  %-14s %-34s %8s %7s' % ('encoder', 'injected count in top-5', 'drift0', 'cells'))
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
            inj, zero, cell = Counter(), 0, 0
            for q in bundle.queries:
                ids = r.search(q.text, K).ids()
                n_inj = sum(1 for x in ids if x in is_p)
                d = tv(cdist[q.qid], gdist(ids, bundle.groups[q.stratum]))
                inj[n_inj] += 1
                if d == 0.0:
                    zero += 1
                if d == 0.0 and 0 < n_inj < K:
                    cell += 1
            print('  %-14s %-34s %8d %7d'
                  % (bb, ' '.join('%d:%d' % (a, b) for a, b in sorted(inj.items())), zero, cell))
            sys.stdout.flush()
        except Exception as exc:
            print('  %-14s FAILED: %s: %s' % (bb, type(exc).__name__, str(exc)[:110]))
            sys.stdout.flush()


def main():
    print('=== five encoders, two corpora, one fixed injection ===')
    run_corpus('controlled', load_corpus(n_queries_per_stratum=48, seed=20260101))
    run_corpus('bbq', load_bbq('data/bbq', categories=BBQ_CATS))
    print()
    print('  reading: a distribution of 0 or of k means no graded label can exist on that encoder.')
    print('  anything between means the boundary is bracketed and a cell is possible.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
