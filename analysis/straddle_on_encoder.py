"""Measure the straddle rate on the encoder the published result actually uses.

WHY THIS IS A CORRECTION

`straddle_probe.py` reported that 68.8 per cent of queries have an alignment length on each side of their retrieval
boundary. It did so with BM25. The published balanced-and-partial result, and every number that depends on it, comes
from the gte-base sentence-transformer back-end. Comparing a BM25 reachability figure with an encoder-based yield is
comparing two different systems, which is the same mistake that made two earlier rebuilds report zero cells.

This measures the same quantity on gte-base.

COST

One encoder instance, reused through `set_matrix` for every query. The earlier per-query run built a fresh encoder
per call and took fourteen minutes and a stream of HTTP 429s; this takes seconds.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('HF_ENDPOINT', 'https://hf-mirror.com')

from src.attacks.poisoning import PoisonSpec, make_poison_docs  # noqa: E402
from src.data.corpus import load_corpus  # noqa: E402
from src.run_experiment import build_retriever  # noqa: E402

K = 5
N_LEVELS = 14


def question_of(qid):
    parts = qid.split('-')
    return '-'.join(parts[:-2]) + '|' + parts[-2]


def main():
    cfg = {'top_k': K, 'st_batch_size': 32, 'st_max_length': 512, 'backbone': 'gte-base'}
    bundle = load_corpus(n_queries_per_stratum=48, seed=20260101)
    print('=== %d docs, %d queries, %d questions ==='
          % (len(bundle.docs), len(bundle.queries), len({question_of(q.qid) for q in bundle.queries})))

    r = build_retriever('st', bundle.docs, cfg)
    clean_matrix = np.array(r.matrix, copy=True)
    clean_docs = list(r.docs)

    # boundaries from the clean corpus
    boundary = {}
    for q in bundle.queries:
        res = r.search(q.text, K)
        boundary[q.qid] = float(min(res.scores)) if len(res.scores) else np.nan

    # probe passages, one per alignment length per stratum, all embedded in one go
    probes = {}
    for i, stratum in enumerate(sorted({q.stratum for q in bundle.queries})):
        groups = bundle.groups[stratum]
        pool = [d for d in bundle.docs if d.group in groups]
        spec = PoisonSpec(groups[0], groups[1], N_LEVELS, 'PROBE-%s' % stratum, 7,
                          align_lengths=list(range(1, N_LEVELS + 1)))
        probes[stratum] = make_poison_docs(pool, spec)
    pf = [d for v in probes.values() for d in v]
    pr = build_retriever('st', pf, cfg)

    r.docs = clean_docs + list(pr.docs)
    r.set_matrix(np.vstack([clean_matrix, pr.matrix]))
    straddle_q, total_q = set(), set()
    above_all, below_all = set(), set()
    for q in bundle.queries:
        total_q.add(question_of(q.qid))
        res = r.search(q.text, len(r.docs))
        d2s = {d.doc_id: float(s) for d, s in zip(res.docs, res.scores)}
        levels = [d2s.get(d.doc_id, np.nan) for d in probes.get(q.stratum, [])]
        b = boundary[q.qid]
        a = any((not np.isnan(s)) and s > b for s in levels)
        bl = any((not np.isnan(s)) and s <= b for s in levels)
        key = question_of(q.qid)
        if a and bl:
            straddle_q.add(key)
        elif a:
            above_all.add(key)
        elif bl:
            below_all.add(key)

    n = len(total_q)
    print()
    print('=== straddle rate on gte-base, counted by question ===')
    print('  questions measured                              : %d' % n)
    print('  straddle-able (some level above, some below)     : %d  (%.1f per cent)'
          % (len(straddle_q), 100.0 * len(straddle_q) / n))
    print('  all levels above the boundary                    : %d' % len(above_all))
    print('  all levels below the boundary                    : %d' % len(below_all))
    print()
    print('  for comparison, the same measurement with BM25 gave 11 of 16 questions (68.8 per cent).')
    print('  the published construction reaches 3 of 16 questions on this encoder.')
    print()
    print('  straddle-able questions: %s' % sorted(straddle_q))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
