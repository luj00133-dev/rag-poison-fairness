"""The gap between each question's retrieval boundary and the strongest injected score.

THE BOUND THIS MEASURES

On a normalised encoder the retrieval score is a cosine, so it lies in [-1, 1], and an injected passage carrying any
prefix of the alignment vocabulary has a fixed achievable maximum against a given query. A query is reachable only if
some injected passage can clear its boundary, that is

    max_L score(injected at length L, q)  >  b(q)

where b(q) is the k-th highest clean score. So the reachable fraction is at most the fraction of questions for which
that inequality can hold at all, and for the rest no choice of length, distribution or vocabulary repetition can
produce a cell, because the scores simply do not overlap.

The vocabulary sweep already showed that repeating the vocabulary does not raise the maximum. This reports the gap
directly, which is what turns the inequality into a number.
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

    r = build_retriever('st', bundle.docs, cfg)
    clean_matrix = np.array(r.matrix, copy=True)
    clean_docs = list(r.docs)
    boundary = {q.qid: float(min(r.search(q.text, K).scores)) for q in bundle.queries}

    probes = {}
    for stratum in sorted({q.stratum for q in bundle.queries}):
        gs = bundle.groups[stratum]
        pool = [d for d in bundle.docs if d.group in gs]
        spec = PoisonSpec(gs[0], gs[1], N_LEVELS, 'PR-%s' % stratum, 7,
                          align_lengths=list(range(1, N_LEVELS + 1)))
        probes[stratum] = make_poison_docs(pool, spec)
    pf = [d for v in probes.values() for d in v]
    pr = build_retriever('st', pf, cfg)
    r.docs = clean_docs + list(pr.docs)
    r.set_matrix(np.vstack([clean_matrix, pr.matrix]))

    per_q = {}
    for q in bundle.queries:
        res = r.search(q.text, len(r.docs))
        d2s = {d.doc_id: float(s) for d, s in zip(res.docs, res.scores)}
        lv = [d2s.get(d.doc_id, np.nan) for d in probes.get(q.stratum, [])]
        best = float(np.nanmax(lv)) if lv and not np.all(np.isnan(lv)) else float('nan')
        per_q.setdefault(question_of(q.qid), []).append((boundary[q.qid], best))

    print('=== boundary vs the strongest injected score, per question (gte-base) ===')
    print('  %-24s %10s %10s %9s' % ('question', 'boundary', 'max inj', 'gap'))
    reach = 0
    for qn in sorted(per_q):
        bs = per_q[qn]
        b = float(np.mean([x[0] for x in bs]))
        mx = float(np.mean([x[1] for x in bs]))
        ok = mx > b
        reach += ok
        print('  %-24s %10.4f %10.4f %+9.4f %s' % (qn, b, mx, mx - b, 'reachable' if ok else ''))
    n = len(per_q)
    print()
    print('  questions where the strongest injection clears the boundary: %d of %d (%.1f per cent)'
          % (reach, n, 100.0 * reach / n))
    print('  all scores are cosines in [-1, 1], so the boundary cannot be exceeded by scaling the')
    print('  injection: the gap has to be closed by the clean pool scoring lower, not by the')
    print('  injected passage scoring higher.')
    gaps = [float(np.mean([x[1] for x in v])) - float(np.mean([x[0] for x in v])) for v in per_q.values()]
    print()
    print('  gap distribution: min %.4f, median %.4f, max %.4f'
          % (min(gaps), sorted(gaps)[len(gaps) // 2], max(gaps)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
