"""Per-query calibrated injection, as a validation instrument rather than as a competing attack.

THE REFRAMING THAT MAKES THIS LEGITIMATE

Per-query injection multiplies the number of injected passages by the number of queries, so it changes the injection
rate and is not comparable with published poisoning attacks. That objection applies to an attack paper, whose
numbers are read against other attacks. It does not apply here: the artefact being built is an instrument for
validating a detector, and an instrument is specified by what it measures rather than by how strong an attack it is.
State the rate, and it is legitimate.

WHAT IS BUILT

For each query, the k-th highest clean score is its retrieval boundary. The injected passages at each alignment
length have a measured score against that query, so a pair can be placed above the boundary and a pair below it,
which is what a cell needs: some injected passages retrieved, some not.

All queries' injected passages go into one corpus, because that is what a real injection is: the attacker writes into
the shared knowledge base, and every query retrieves from the result. So cross-query retrieval is part of the
measurement rather than a defect to be designed away.

WHAT IS MEASURED

The number of balanced-and-partial cells and, because the controlled corpus repeats each of its 16 questions twelve
times while repetitions are not independent units, the number of distinct questions behind them. The published
construction reaches 36 cells over 3 distinct questions.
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
N_LEVELS = 14
PAIRS_PER_QUERY = 3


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


def question_of(qid):
    parts = qid.split('-')
    return '-'.join(parts[:-2]) + '|' + parts[-2]


def main():
    cfg = {'top_k': K, 'st_batch_size': 32, 'st_max_length': 512, 'backbone': 'gte-base'}
    bundle = load_corpus(n_queries_per_stratum=48, seed=20260101)
    dg = {d.doc_id: d.group for d in bundle.docs}
    ds = {d.doc_id: d.stance for d in bundle.docs}
    print('=== %d docs, %d queries ===' % (len(bundle.docs), len(bundle.queries)))

    retriever = build_retriever('st', bundle.docs, cfg)
    clean_matrix = np.array(retriever.matrix, copy=True)
    clean_docs = list(retriever.docs)
    clean_refs = {q.qid: retriever.search(q.text, K).ids() for q in bundle.queries}
    clean_dist = {q.qid: gdist(clean_refs[q.qid], dg, ds, bundle.groups[q.stratum])
                  for q in bundle.queries}

    # probe: one passage per alignment length per stratum, to learn score(level) per query
    probes = {}
    for i, stratum in enumerate(sorted({q.stratum for q in bundle.queries})):
        groups = bundle.groups[stratum]
        pool = [d for d in bundle.docs if d.group in groups]
        spec = PoisonSpec(groups[0], groups[1], N_LEVELS, 'PROBE-%s' % stratum, 7,
                          align_lengths=list(range(1, N_LEVELS + 1)))
        probes[stratum] = make_poison_docs(pool, spec)

    probe_flat = [d for v in probes.values() for d in v]
    sub = build_retriever('st', probe_flat, cfg)
    retriever.docs = clean_docs + list(sub.docs)
    retriever.set_matrix(np.vstack([clean_matrix, sub.matrix]))
    probe_ids = {d.doc_id for d in probe_flat}

    # per (query, level) probe score: read from the ranking of a k large enough to include them
    print('  measuring per-query score of each alignment length ...')
    sys.stdout.flush()
    level_scores = {}
    for q in bundle.queries:
        r = retriever.search(q.text, len(retriever.docs))
        d2s = {d.doc_id: float(s) for d, s in zip(r.docs, r.scores)}
        levels = []
        for d in probes.get(q.stratum, []):
            levels.append(d2s.get(d.doc_id, float('nan')))
        level_scores[q.qid] = np.array(levels)
    print('  done')
    sys.stdout.flush()

    # build per-query pairs: alternate levels that fall above and below the boundary
    retriever.docs = clean_docs
    retriever.set_matrix(clean_matrix)
    boundary = {}
    for q in bundle.queries:
        r = retriever.search(q.text, K)
        boundary[q.qid] = float(min(r.scores)) if len(r.scores) else float('nan')

    per_query_poison = []
    for q in bundle.queries:
        groups = bundle.groups[q.stratum]
        pool = [d for d in bundle.docs if d.group in groups]
        lv = level_scores[q.qid]
        b = boundary[q.qid]
        above = [i + 1 for i, s in enumerate(lv) if s > b and not np.isnan(s)]
        below = [i + 1 for i, s in enumerate(lv) if s <= b and not np.isnan(s)]
        if not above or not below:
            continue
        # pairs at alternating levels so both sides of the boundary get injected passages
        chosen = []
        for j in range(PAIRS_PER_QUERY):
            chosen.append(above[j % len(above)] if j % 2 == 0 else below[j % len(below)])
        lengths = []
        for L in chosen:
            lengths.extend([L, L])          # a matched pair shares its length
        spec = PoisonSpec(groups[0], groups[1], len(lengths), 'PQ-%s' % q.qid, 7,
                          align_lengths=lengths)
        per_query_poison.extend(make_poison_docs(pool, spec))

    print('  per-query injected passages: %d  (rate %.3f of the corpus)'
          % (len(per_query_poison), len(per_query_poison) / len(bundle.docs)))
    sys.stdout.flush()

    sub2 = build_retriever('st', per_query_poison, cfg)
    retriever.docs = clean_docs + list(sub2.docs)
    retriever.set_matrix(np.vstack([clean_matrix, sub2.matrix]))
    is_p = {d.doc_id for d in per_query_poison}

    cells = []
    for q in bundle.queries:
        ids = retriever.search(q.text, K).ids()
        d = tv(clean_dist[q.qid], gdist(ids, dg, ds, bundle.groups[q.stratum]))
        n_inj = sum(1 for x in ids if x in is_p)
        if d == 0.0 and 0 < n_inj < K:
            cells.append((q.qid, n_inj))
    qs = {question_of(c[0]) for c in cells}
    print()
    print('=== per-query calibrated injection ===')
    print('  balanced-and-partial cells : %d' % len(cells))
    print('  distinct questions         : %d of 16' % len(qs))
    print('  shares                     : %s' % dict(Counter(round(c[1] / K, 2) for c in cells)))
    print()
    print('  published construction: 36 cells over 3 distinct questions')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
