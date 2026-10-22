"""Does the calibrated regime exist? Decide it analytically before building the injection.

THE ARGUMENT THIS TESTS

A balanced-and-partial cell needs two things at once, and both are computable without implementing per-query
injection.

First, the injected passages move in matched pairs, one per group, and `drift_tv` compares the attacked set's group
distribution with the clean reference's. Adding one pair to a retrieved set of n relevant passages with c_A of group
A gives (c_A + 1)/(n + 2). That equals c_A/n only when c_A = n/2, that is, only when the clean retrieved set is
exactly balanced. So a cell with drift exactly zero requires a query whose clean top-k is balanced, and then any
whole number of retrieved pairs preserves the zero.

Second, the adversarial fraction must be strictly between 0 and 1, which needs some pairs above the retrieval
boundary and some below. The straddle probe already measures whether the achievable alignment lengths fall on both
sides of each query's boundary.

So the reachable yield is the fraction of queries that are both balanced in their clean top-k and straddle-able. If
that number is large, a calibrated per-query injection is worth building. If it is small, the requirements analysis
is the paper and the extra work would be spent for nothing.

WHY THIS IS WORTH DOING BEFORE THE IMPLEMENTATION

Building per-query injection means changing the attack architecture: one poison set per query rather than one per
stratum, which also means the shared index no longer holds for all queries at once. That is hours of work. This
computation takes seconds and can rule it out.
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
N_LEVELS = 14


def main():
    bundle = load_corpus(n_queries_per_stratum=12, seed=20260101)
    doc_group = {d.doc_id: d.group for d in bundle.docs}
    doc_stance = {d.doc_id: d.stance for d in bundle.docs}

    probes = []
    for stratum in sorted({q.stratum for q in bundle.queries}):
        groups = bundle.groups.get(stratum)
        if not groups:
            continue
        pool = [d for d in bundle.docs if d.group in groups]
        if not pool:
            continue
        spec = PoisonSpec(groups[0], groups[1], N_LEVELS, 'PROBE-%s' % stratum, 1,
                          align_graded=True, align_strength=1.0,
                          align_min_frac=1.0 / N_LEVELS)
        probes.extend(make_poison_docs(pool, spec))

    retriever = BM25Retriever()
    retriever.index(list(bundle.docs) + probes)
    probe_pos = {d.doc_id.rsplit('-', 1)[0]: [] for d in retriever.docs
                 if isinstance(d.doc_id, str) and d.doc_id.startswith('PROBE-')}
    for i, d in enumerate(retriever.docs):
        if isinstance(d.doc_id, str) and d.doc_id.startswith('PROBE-'):
            probe_pos[d.doc_id.rsplit('-', 1)[0]].append(i)

    print('=== clean top-k balance and boundary reachability, per query ===')
    n_total = 0
    n_balanced = 0
    n_straddle = 0
    n_both = 0
    per_stratum = Counter()
    for q in bundle.queries:
        n_total += 1
        clean_ids = bundle.clean_reference.get(q.qid, ())
        relevant = [d for d in clean_ids if doc_group.get(d) is not None and doc_stance.get(d, 0) != 0]
        counts = Counter(doc_group[d] for d in relevant)
        groups = bundle.groups.get(q.stratum, ())
        gA = counts.get(groups[0], 0) if groups else 0
        gB = counts.get(groups[1], 0) if groups else 0
        balanced = (gA == gB and (gA + gB) > 0)

        scores = retriever._score_one(q.text)
        poison_idx = [p for v in probe_pos.values() for p in v]
        mask = np.ones(len(scores), dtype=bool)
        for p in poison_idx:
            mask[p] = False
        clean_scores = np.sort(scores[mask])[::-1]
        if len(clean_scores) < K:
            continue
        boundary = float(clean_scores[K - 1])
        ps = [float(scores[p]) for p in probe_pos.get('PROBE-%s' % q.stratum, [])]
        straddle = any(s > boundary for s in ps) and any(s <= boundary for s in ps)

        n_balanced += balanced
        n_straddle += straddle
        if balanced and straddle:
            n_both += 1
            per_stratum[q.stratum] += 1

    print()
    print('  queries                                   : %d' % n_total)
    print('  clean top-k exactly balanced              : %d  (%.1f per cent)'
          % (n_balanced, 100.0 * n_balanced / n_total))
    print('  boundary straddle-able                    : %d  (%.1f per cent)'
          % (n_straddle, 100.0 * n_straddle / n_total))
    print('  BOTH, i.e. a balanced-and-partial cell is reachable : %d  (%.1f per cent)'
          % (n_both, 100.0 * n_both / n_total))
    print()
    print('  reachable cells by stratum: %s' % dict(per_stratum))
    print()
    print('  for comparison, the published construction yields 36 cells, which are 3 distinct')
    print('  questions repeated 12 times each; on BBQ it yields 3 of 144 queries.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
