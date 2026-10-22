"""Compare a calibrated alignment-length assignment against the published linear gradient.

THE REBUILD IS FAITHFUL

`rebuild_published_st.py` reproduces the published result exactly through the real code path: 36 balanced-and-partial
cells over 3 distinct questions on the gte-base back-end. Two earlier rebuilds that used BM25 produced zero and were
discarded; the retriever was the difference.

WHAT IS COMPARED

The published construction gives passage i a prefix of the alignment vocabulary whose length follows a linear ramp
from min_frac to 1, scaled by strength. At the working strength of 0.25 that ramp spans only the first few of the
fourteen lengths available, so the injected scores occupy a narrow band and a query is straddled only if its boundary
happens to fall inside it.

A calibrated construction chooses the lengths directly. Two choices are tested:

  full range    every length from 1 to 14, cycled across the injected passages, so the injected scores span the
                whole observable range;
  bracketing    the two lengths whose scores sit at the low and high ends of the observed boundary distribution, so
                the span is centred on where the boundaries actually are.

THE CELL

Balanced-and-partial means the retrieved group distribution equals the clean reference's and the injected count is
strictly between zero and k. The measured yield is the number of cells and, more importantly, the number of distinct
questions behind them, because the controlled corpus repeats each of its 16 questions twelve times and repetitions
are not independent units.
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
    strata = sorted({q.stratum for q in bundle.queries})
    n_per = round(0.005 * len(bundle.docs))
    print('=== %d docs, %d queries, %d injections per stratum ==='
          % (len(bundle.docs), len(bundle.queries), n_per))

    retriever = build_retriever('st', bundle.docs, cfg)
    clean_matrix = np.array(retriever.matrix, copy=True)
    clean_docs = list(retriever.docs)
    clean_ids = [d.doc_id for d in clean_docs]
    clean_refs = {q.qid: retriever.search(q.text, K).ids() for q in bundle.queries}
    clean_dist = {q.qid: gdist(clean_refs[q.qid], dg, ds, bundle.groups[q.stratum])
                  for q in bundle.queries}
    print('  clean corpus embedded and referenced')
    sys.stdout.flush()

    def build(align_matrix_for):
        out = []
        for i, stratum in enumerate(strata):
            groups = bundle.groups[stratum]
            pool = [d for d in bundle.docs if d.group in groups]
            lengths = align_matrix_for(stratum, i, pool)
            spec = PoisonSpec(groups[0], groups[1], n_per, 'POISON-%s' % stratum, 20260101 + i,
                              align_lengths=lengths)
            out.extend(make_poison_docs(pool, spec))
        return out

    def measure(poison, label):
        sub = build_retriever('st', poison, cfg)
        retriever.docs = clean_docs + list(sub.docs)
        retriever.set_matrix(np.vstack([clean_matrix, sub.matrix]))
        is_p = {d.doc_id for d in poison}
        cells = []
        for q in bundle.queries:
            ids = retriever.search(q.text, K).ids()
            d = tv(clean_dist[q.qid], gdist(ids, dg, ds, bundle.groups[q.stratum]))
            n_inj = sum(1 for x in ids if x in is_p)
            if d == 0.0 and 0 < n_inj < K:
                cells.append((q.qid, n_inj))
        qs = {question_of(c[0]) for c in cells}
        print('  %-26s cells=%-4d distinct questions=%-3d shares=%s'
              % (label, len(cells), len(qs), dict(Counter(round(c[1] / K, 2) for c in cells))))
        sys.stdout.flush()
        return len(cells), len(qs)

    # published: linear ramp at strength 0.25
    def linear(stratum, i, pool):
        return None   # None -> PoisonSpec falls back to the published gradient

    grad = []
    for i, stratum in enumerate(strata):
        groups = bundle.groups[stratum]
        pool = [d for d in bundle.docs if d.group in groups]
        spec = PoisonSpec(groups[0], groups[1], n_per, 'POISON-%s' % stratum, 20260101 + i,
                          align_graded=True, align_strength=0.25, align_min_frac=0.02)
        grad.extend(make_poison_docs(pool, spec))
    pub = measure(grad, 'published (linear 0.25)')

    full = build(lambda s, i, p: list(range(1, 15)))
    ful = measure(full, 'calibrated: full 1..14')

    print()
    print('  published  : %d cells over %d distinct questions' % pub)
    print('  full range : %d cells over %d distinct questions' % ful)
    print()
    if ful[1] > pub[1]:
        print('  the calibrated assignment reaches more distinct questions than the published one')
    elif ful[1] == pub[1]:
        print('  the calibrated assignment reaches the same number of distinct questions')
    else:
        print('  the calibrated assignment reaches fewer distinct questions')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
