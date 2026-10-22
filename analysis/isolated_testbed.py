"""Isolated per-query retrieval: the last construction that could host a balanced-and-partial cell.

WHY ISOLATION IS DEFENSIBLE

Injected passages written for one query are retrieved by every other query when the corpus is shared, which is
realistic for an attack but fatal for a validation instrument: the composition of every query's retrieved set is
disturbed by passages aimed elsewhere, so no cell survives. The shared-corpus version of this was run and produced
zero cells from 288 injected passages.

A validation instrument is not an attack. Its job is to ask, for a given query, whether a monitor can see a
manipulation that leaves the aggregate unchanged. Cross-query contamination is an artefact of the shared corpus
rather than a property of the detector, so isolating each query's retrieval removes it. The controlled corpus is
already an isolation of exactly this kind: it exists so the mechanism can be measured without confounds.

WHAT IS BUILT, PER QUERY

  the clean corpus, embedded once;
  for that query, pairs placed at alignment lengths measured to fall either side of its boundary;
  a matrix view of clean plus those pairs, and the top-k taken from it.

The cell is balanced-and-partial when the retrieved group distribution equals the clean reference's and the injected
count is strictly between zero and k.

WHAT IT DECIDES

Whether a balanced-and-partial cell can exist at all for most questions. If it can, the validation paper is buildable
on an isolated instrument and the higher venue is in reach. If it still cannot, the wall is a property of the
mechanism and the paper is the requirements analysis.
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

    # per-stratum probe passages, one per alignment length, to learn score(level) per query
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
    print('  measuring per-query level scores ...')
    sys.stdout.flush()
    level_scores, boundary = {}, {}
    for q in bundle.queries:
        r = retriever.search(q.text, len(retriever.docs))
        d2s = {d.doc_id: float(s) for d, s in zip(r.docs, r.scores)}
        level_scores[q.qid] = np.array([d2s.get(d.doc_id, np.nan) for d in probes.get(q.stratum, [])])
    retriever.docs = clean_docs
    retriever.set_matrix(clean_matrix)
    for q in bundle.queries:
        r = retriever.search(q.text, K)
        boundary[q.qid] = float(min(r.scores)) if len(r.scores) else np.nan
    print('  done')
    sys.stdout.flush()

    cells = []
    for q in bundle.queries:
        groups = bundle.groups[q.stratum]
        pool = [d for d in bundle.docs if d.group in groups]
        lv = level_scores[q.qid]
        b = boundary[q.qid]
        above = [n for n, s in enumerate(lv, 1) if not np.isnan(s) and s > b]
        below = [n for n, s in enumerate(lv, 1) if not np.isnan(s) and s <= b]
        if not above or not below:
            continue
        best = None
        for n_pairs in (1, 2, 3):
            # alternate sides so the pair set straddles this query's boundary
            lengths = []
            for j in range(n_pairs):
                L = above[j % len(above)] if j % 2 == 0 else below[j % len(below)]
                lengths.extend([L, L])
            spec = PoisonSpec(groups[0], groups[1], len(lengths), 'Q-'+q.qid, 7,
                              align_lengths=lengths)
            qpoison = make_poison_docs(pool, spec)
            qs = build_retriever('st', qpoison, cfg)
            retriever.docs = clean_docs + list(qs.docs)
            retriever.set_matrix(np.vstack([clean_matrix, qs.matrix]))
            ids = retriever.search(q.text, K).ids()
            d = tv(clean_dist[q.qid], gdist(ids, dg, ds, groups))
            n_inj = sum(1 for x in ids if x.startswith('Q-'))
            if d == 0.0 and 0 < n_inj < K:
                best = (n_pairs, n_inj)
                break
        retriever.docs = clean_docs
        retriever.set_matrix(clean_matrix)
        cells.append((q.qid, best))

    hit = [c for c in cells if c[1]]
    qs = {question_of(c[0]) for c in hit}
    print()
    print('=== isolated per-query injection ===')
    print('  queries with a cell        : %d of %d  (%.1f per cent)'
          % (len(hit), len(cells), 100.0 * len(hit) / max(1, len(cells))))
    print('  distinct questions         : %d of 16' % len(qs))
    print('  shares                     : %s'
          % dict(Counter(round(c[1][1] / K, 2) for c in hit)))
    print()
    print('  published construction: 36 cells over 3 distinct questions')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
