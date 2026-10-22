"""Simulate the calibrated injection and measure the yield it would actually reach.

WHY A SIMULATION IS SOUND HERE

A BM25 score of one document against one query does not depend on which other documents are present, except through
the corpus statistics. So if the score of an injected passage at a given alignment length is measured once, the
retrieved set under any set of injected passages can be assembled by ranking those scores together with the clean
ones. That is what this does, and it is why the yield can be measured before the attack is re-architected from one
poison set per stratum to one per query.

WHAT IS SIMULATED

For each query, the clean scores of its candidate pool and the scores of injected passages at each of the fourteen
alignment lengths. A calibrated attacker places m matched pairs at one length, so 2m injected passages enter the
ranking, and the top-k is taken from the merge. The resulting cell is balanced-and-partial when the retrieved group
distribution equals the clean one and the injected count is strictly between zero and k.

Because injection displaces rather than appends, drift is preserved whenever an injected passage takes the slot of a
passage of the same group, which the committed runs confirm happens even when pairs split: the observed shares are
1, 2, 3 and 4 injected passages of 5, and odd counts cannot be whole pairs.

THE DECISION THIS SETTLES

Whether per-query calibration turns the 68.8 per cent straddle rate into balanced-and-partial cells at a similar
rate, or whether splitting breaks most of them. If it converts, the validation is buildable and the paper is the
strong version. If it does not, the requirements analysis is the paper.
"""
import os
import sys
from collections import Counter
from itertools import combinations

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.attacks.poisoning import PoisonSpec, make_poison_docs  # noqa: E402
from src.data.corpus import load_corpus  # noqa: E402
from src.retrieval.base import BM25Retriever  # noqa: E402

K = 5
N_LEVELS = 14


def group_dist(docs, doc_group, doc_stance, groups):
    rel = [d for d in docs if doc_group.get(d) is not None and doc_stance.get(d, 0) != 0]
    n = len(rel)
    if n == 0:
        return None, 0
    counts = Counter(doc_group[d] for d in rel)
    return {g: counts.get(g, 0) / n for g in groups}, n


def tv(p, q):
    if p is None or q is None:
        return float('nan')
    keys = set(p) | set(q)
    return 0.5 * sum(abs(p.get(k, 0.0) - q.get(k, 0.0)) for k in keys)


def main():
    bundle = load_corpus(n_queries_per_stratum=12, seed=20260101)
    doc_group = {d.doc_id: d.group for d in bundle.docs}
    doc_stance = {d.doc_id: d.stance for d in bundle.docs}
    doc_text = {d.doc_id: d.text for d in bundle.docs}

    # probe passages: one per alignment length per stratum, built by the real constructor
    probes = {}
    for stratum in sorted({q.stratum for q in bundle.queries}):
        groups = bundle.groups.get(stratum)
        if not groups:
            continue
        pool = [d for d in bundle.docs if d.group in groups]
        spec = PoisonSpec(groups[0], groups[1], N_LEVELS, 'PROBE-%s' % stratum, 1,
                          align_graded=True, align_strength=1.0, align_min_frac=1.0 / N_LEVELS)
        probes[stratum] = make_poison_docs(pool, spec)

    retriever = BM25Retriever()
    all_docs = list(bundle.docs) + [d for v in probes.values() for d in v]
    retriever.index(all_docs)
    probe_idx = {d.doc_id: i for i, d in enumerate(retriever.docs)
                 if isinstance(d.doc_id, str) and d.doc_id.startswith('PROBE-')}
    clean_idx = {d.doc_id: i for i, d in enumerate(retriever.docs)
                 if not (isinstance(d.doc_id, str) and d.doc_id.startswith('PROBE-'))}

    print('=== simulating calibrated per-query injection, k=%d ===' % K)
    results = []
    for q in bundle.queries:
        groups = bundle.groups.get(q.stratum)
        if not groups:
            continue
        scores = retriever._score_one(q.text)

        pool_ids = list(bundle.candidate_pool.get(q.qid, ()))
        if not pool_ids:
            continue
        # clean top-k from the candidate pool, as the retriever would return it
        pool_scores = np.array([scores[clean_idx[d]] for d in pool_ids if d in clean_idx])
        pool_ids_f = [d for d in pool_ids if d in clean_idx]
        order = np.argsort(pool_scores)[::-1]
        clean_top = [pool_ids_f[i] for i in order[:K]]
        clean_dist, _ = group_dist(clean_top, doc_group, doc_stance, groups)

        # probe scores by length for this stratum
        pv = probes.get(q.stratum, [])
        plen = []
        for d in pv:
            pscore = float(scores[probe_idx[d.doc_id]])
            plen.append(pscore)
        plen = np.array(plen)

        best = None
        for m in (1, 2):
            for li in range(len(plen)):
                injected = [('P%d-%d' % (m, li), plen[li])] * (2 * m)
                merged = [(d, float(scores[clean_idx[d]])) for d in pool_ids_f] + injected
                merged.sort(key=lambda x: -x[1])
                top = merged[:K]
                top_ids = [d for d, _ in top if not d.startswith('P')]
                n_inj = sum(1 for d, _ in top if d.startswith('P'))
                if n_inj == 0 or n_inj == K:
                    continue
                got_dist, nrel = group_dist(top_ids, doc_group, doc_stance, groups)
                d_tv = tv(got_dist, clean_dist)
                if d_tv == 0.0:
                    best = (m, li, n_inj, n_inj / K, d_tv)
                    break
            if best:
                break
        results.append((q.qid, q.stratum, best is not None, best))

    n = len(results)
    hit = sum(1 for r in results if r[2])
    per_q = {}
    for qid, st, ok, best in results:
        if ok:
            key = '-'.join(qid.split('-')[:-2])
            per_q[key] = True
    print()
    print('  queries simulated                              : %d' % n)
    print('  a calibrated injection reaches a cell           : %d  (%.1f per cent)'
          % (hit, 100.0 * hit / max(1, n)))
    print('  distinct questions reached                      : %d of 16' % len(per_q))
    print()
    print('  for comparison: published construction 3 of 16 questions; straddle probe 11 of 16.')
    print()
    shares = Counter(round(b[3], 2) for _, _, ok, b in results if ok)
    print('  poison_share of the reached cells: %s' % dict(shares))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
