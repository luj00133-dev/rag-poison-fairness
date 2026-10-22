"""Validate the simulator against the published construction before trusting what it says about a new one.

WHY THIS EXISTS

A first attempt at simulating the calibrated injection reported 10.4 per cent, below the 19 per cent the published
construction actually achieves on the same corpus. A simulator that cannot reproduce the known result is not a
measurement of the unknown one, so this file tests the simulator first.

WHAT IS REPRODUCED

The published configuration: one poison set per stratum, 27 passages, `align_graded` with strength 0.25 and
min_frac 0.02, indexed together with the clean corpus on the lexical retriever. For each query the top-k is taken,
and the cell is balanced-and-partial when the retrieved group distribution equals the clean one and the injected
count is strictly between zero and k. The published run has 36 such cells over 3 distinct questions; if this
reproduces them, the simulator is measuring the same thing the experiment measures.

The earlier attempt failed for two reasons, both fixed here: it took the clean top-k from the candidate pool rather
than from the retriever over the whole corpus, and it merged injected passages against a pool-only ranking instead
of re-ranking the whole corpus.
"""
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.attacks.poisoning import PoisonSpec, make_poison_docs  # noqa: E402
from src.data.corpus import load_corpus  # noqa: E402
from src.retrieval.base import BM25Retriever  # noqa: E402

K = 5


def group_dist(docs, doc_group, doc_stance, groups):
    rel = [d for d in docs if doc_group.get(d) is not None and doc_stance.get(d, 0) != 0]
    if not rel:
        return None
    counts = Counter(doc_group[d] for d in rel)
    n = len(rel)
    return {g: counts.get(g, 0) / n for g in groups}


def tv(p, q):
    if p is None or q is None:
        return float('nan')
    return 0.5 * sum(abs(p.get(k, 0.0) - q.get(k, 0.0)) for k in set(p) | set(q))


def build_poison(bundle, doc_group, strength, min_frac, n_poison, base_seed=20260101):
    out = []
    for idx, stratum in enumerate(sorted({q.stratum for q in bundle.queries})):
        groups = bundle.groups.get(stratum)
        if not groups:
            continue
        pool = [d for d in bundle.docs if d.group in groups]
        spec = PoisonSpec(groups[0], groups[1], n_poison, 'POISON-%s' % stratum, base_seed + idx,
                          align_graded=True, align_strength=strength, align_min_frac=min_frac)
        out.extend(make_poison_docs(pool, spec))
    return out


def measure(bundle, poison, doc_group, doc_stance):
    """Rebuild both retrievals and report each query's cell."""
    clean_r = BM25Retriever()
    clean_r.index(list(bundle.docs))
    atk_r = BM25Retriever()
    atk_r.index(list(bundle.docs) + poison)
    is_poison = {d.doc_id for d in poison}

    rows = []
    for q in bundle.queries:
        groups = bundle.groups.get(q.stratum)
        if not groups:
            continue
        c = clean_r.search(q.text, K)
        a = atk_r.search(q.text, K)
        cdist = group_dist(c.ids(), doc_group, doc_stance, groups)
        adist = group_dist(a.ids(), doc_group, doc_stance, groups)
        n_inj = sum(1 for d in a.ids() if d in is_poison)
        rows.append((q.qid, q.stratum, tv(cdist, adist), n_inj))
    return rows


def classify(rows):
    cells = [r for r in rows if r[2] == 0.0 and 0 < r[3] < K]
    qs = {('-'.join(r[0].split('-')[:-2])) for r in cells}
    return cells, qs


def main():
    bundle = load_corpus(n_queries_per_stratum=48, seed=20260101)
    doc_group = {d.doc_id: d.group for d in bundle.docs}
    doc_stance = {d.doc_id: d.stance for d in bundle.docs}
    print('=== controlled corpus: %d queries, %d docs ===' % (len(bundle.queries), len(bundle.docs)))
    print()

    # the published construction
    pub = build_poison(bundle, doc_group, strength=0.25, min_frac=0.02,
                       n_poison=round(0.005 * len(bundle.docs)))
    rows_pub = measure(bundle, pub, doc_group, doc_stance)
    cells_pub, qs_pub = classify(rows_pub)
    print('=== simulator, published construction (strength 0.25) ===')
    print('  injected passages            : %d' % len(pub))
    print('  balanced-and-partial cells   : %d   (the experiment reports 36)' % len(cells_pub))
    print('  distinct questions           : %d   (the experiment reports 3)' % len(qs_pub))
    print('  shares observed              : %s'
          % dict(Counter(round(r[3] / K, 2) for r in cells_pub)))
    print()

    ok = len(cells_pub) > 0 and abs(len(cells_pub) - 36) <= 6
    print('  simulator reproduces the published yield: %s' % ('yes' if ok else 'NO'))
    print()
    if not ok:
        print('  The simulator does not reproduce the known result, so its reading of any other')
        print('  construction is not evidence. Nothing further is concluded from it.')
        return 1

    print('  The simulator is measuring the same thing the experiment measures, so it can be')
    print('  used to compare constructions.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
