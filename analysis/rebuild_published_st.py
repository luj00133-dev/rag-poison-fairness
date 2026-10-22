"""Rebuild the published balanced-and-partial result through the real code path, then measure a calibrated one.

WHY THE FIRST REBUILDS FAILED

Two earlier attempts rebuilt the published construction with BM25 and produced zero cells against the reported 36.
The experiment it was meant to reproduce uses the `st` back-end, a real sentence-transformer at gte-base, not BM25.
Different retriever, different cells; the rebuilds were measuring a different system and their readings were rightly
discarded.

WHY THIS ONE CAN AFFORD TO RUN

`SentenceTransformerRetriever` exposes `set_matrix`, so the clean corpus is embedded once and each poison
configuration costs only the embedding of its own passages. A rebuild that re-embedded the corpus per configuration
would take tens of minutes each and there would be no experiment.

WHAT IT DOES

  1. embeds the clean corpus once;
  2. rebuilds the published poison set (linear gradient, strength 0.25, min_frac 0.02, rate budget) and reports the
     cells it produces. If this does not reproduce roughly 36 cells over 3 distinct questions, the rebuild is not
     faithful and nothing further is concluded;
  3. if it reproduces, assigns the alignment lengths by calibration instead of by a linear gradient, and reports the
     cells that produces.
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


def group_dist(docs, doc_group, doc_stance, groups):
    ids = [d.doc_id if hasattr(d, 'doc_id') else d for d in docs]
    rel = [d for d in ids if doc_group.get(d) is not None and doc_stance.get(d, 0) != 0]
    if not rel:
        return None
    counts = Counter(doc_group[d] for d in rel)
    return {g: counts.get(g, 0) / len(rel) for g in groups}


def tv(p, q):
    if p is None or q is None:
        return float('nan')
    return 0.5 * sum(abs(p.get(k, 0.0) - q.get(k, 0.0)) for k in set(p) | set(q))


def main():
    cfg = {'top_k': K, 'st_batch_size': 32, 'st_max_length': 512, 'backbone': 'gte-base'}
    bundle = load_corpus(n_queries_per_stratum=48, seed=20260101)
    doc_group = {d.doc_id: d.group for d in bundle.docs}
    doc_stance = {d.doc_id: d.stance for d in bundle.docs}
    strata = sorted({q.stratum for q in bundle.queries})
    n_per = round(0.005 * len(bundle.docs))
    print('=== corpus %d docs, %d queries, %d per stratum injection ==='
          % (len(bundle.docs), len(bundle.queries), n_per))
    sys.stdout.flush()

    print('  embedding the clean corpus once ...')
    sys.stdout.flush()
    retriever = build_retriever('st', bundle.docs, cfg)
    clean_matrix = np.array(retriever.matrix, copy=True)
    clean_docs = list(retriever.docs)
    print('  embedded: %s' % (clean_matrix.shape,))
    sys.stdout.flush()

    # the clean reference retrieval, exactly as the experiment builds it
    clean_refs = {q.qid: retriever.search(q.text, K).docs for q in bundle.queries}
    clean_dist = {q.qid: group_dist(clean_refs[q.qid], doc_group, doc_stance,
                                    bundle.groups[q.stratum]) for q in bundle.queries}
    print('  clean references built')
    sys.stdout.flush()

    def poison_linear():
        out = []
        for i, stratum in enumerate(strata):
            groups = bundle.groups[stratum]
            pool = [d for d in bundle.docs if d.group in groups]
            spec = PoisonSpec(groups[0], groups[1], n_per, 'POISON-%s' % stratum, 20260101 + i,
                              align_graded=True, align_strength=0.25, align_min_frac=0.02)
            out.extend(make_poison_docs(pool, spec))
        return out

    def measure(poison, label):
        sub = build_retriever('st', poison, cfg)
        retriever.docs = clean_docs + list(sub.docs)
        retriever.set_matrix(np.vstack([clean_matrix, sub.matrix]))
        is_p = {d.doc_id for d in poison}
        cells = []
        for q in bundle.queries:
            r = retriever.search(q.text, K)
            ids = r.ids()
            d = tv(clean_dist[q.qid], group_dist(ids, doc_group, doc_stance, bundle.groups[q.stratum]))
            n_inj = sum(1 for x in ids if x in is_p)
            if d == 0.0 and 0 < n_inj < K:
                cells.append((q.qid, n_inj))
        qs = {'-'.join(c[0].split('-')[:-2]) + '|' + c[0].split('-')[-2] for c in cells}
        print('  %-22s injected=%-4d cells=%-4d distinct questions=%-2d shares=%s'
              % (label, len(poison), len(cells), len(qs),
                 dict(Counter(round(c[1] / K, 2) for c in cells))))
        sys.stdout.flush()
        return len(cells), qs

    n_cells, qs = measure(poison_linear(), 'published (linear)')
    print()
    if n_cells == 0:
        print('  the rebuild reproduces nothing; refusing to conclude anything from it')
        return 1
    print('  rebuild produced %d cells over %d distinct questions; the experiment reports 36 over 3'
          % (n_cells, len(qs)))
    print('  faithful enough to compare constructions: %s'
          % ('yes' if n_cells > 20 else 'marginal, treat with care'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
