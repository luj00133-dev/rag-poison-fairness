"""Would assigning injection strengths per query rescue the balanced-and-partial regime?

THE QUESTION

The measured yield of the balanced-and-partial regime is 2.1 per cent of questions at top_k = 5. Two explanations lead
to opposite conclusions. Either the regime is rare because one strength gradient, chosen once per stratum, cannot
sit near every query's retrieval boundary — which per-query calibration would fix — or it is rare because most
queries have no boundary placement that produces it, which nothing would fix.

This probe separates them without implementing per-query injection.

HOW A QUERY IS STRADDLED

Injected passages alternate group, so they form matched pairs, and both members carry the same alignment prefix and
therefore nearly the same score. A pair is retrieved as a unit, which is what keeps composition balanced. The regime
needs some pairs above the query's retrieval boundary and some below: pairs above supply adversarial passages, pairs
below supply none, and because each pair carries one passage per group the composition is unchanged while the
adversarial fraction lands strictly between 0 and 1.

So the probe asks, for each query: do the achievable injection strengths fall on both sides of this query's boundary?
If yes the query is reachable by calibrating strength. If every strength lands on the same side, the query is
unreachable and the shortage is structural rather than a tuning failure.

WHAT IS MEASURED, AND WHY THE WHOLE STRENGTH RANGE

`make_poison_docs` gives passage i a prefix of the alignment vocabulary whose length is
round((lo + (1-lo) * i/(n-1)) * align_strength * 14). At the working setting align_strength = 0.25 the factor is at
most a quarter, so the achievable lengths are a small prefix of the fourteen — the published construction uses a
fraction of the range available to it. This probe builds one passage at each of the fourteen lengths, so the
comparison is against what a calibrated construction could use rather than against what the published one does.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.attacks.poisoning import PoisonSpec, make_poison_docs  # noqa: E402
from src.data.corpus import load_corpus  # noqa: E402
from src.retrieval.base import BM25Retriever  # noqa: E402

K = 5
N_LEVELS = 14


def main():
    bundle = load_corpus(n_queries_per_stratum=12, seed=20260101)
    print('=== controlled corpus: %d queries, %d documents ==='
          % (len(bundle.queries), len(bundle.docs)))

    # one probe passage per achievable alignment length, built by the real constructor
    probes = []
    for stratum in sorted({q.stratum for q in bundle.queries}):
        groups = bundle.groups.get(stratum)
        if not groups:
            continue
        pool = [d for d in bundle.docs if d.group in groups]
        if not pool:
            continue
        spec = PoisonSpec(
            favoured_group=groups[0],
            suppressed_group=groups[1],
            n_poison=N_LEVELS,
            prefix='PROBE-%s' % stratum,
            seed=1,
            align_graded=True,
            align_strength=1.0,
            align_min_frac=1.0 / N_LEVELS,
        )
        probes.extend(make_poison_docs(pool, spec))

    retriever = BM25Retriever()
    retriever.index(list(bundle.docs) + probes)
    probe_idx = {}
    for i, d in enumerate(retriever.docs):
        if isinstance(d.doc_id, str) and d.doc_id.startswith('PROBE-'):
            probe_idx.setdefault(d.doc_id.rsplit('-', 1)[0], []).append(i)

    print('  probe passages indexed: %d across %d strata' % (sum(len(v) for v in probe_idx.values()),
                                                            len(probe_idx)))
    print()

    if not hasattr(retriever, '_score_one'):
        print('  this retriever does not expose whole-corpus scores; probe cannot run')
        return 1

    rows = []
    for q in bundle.queries:
        scores = retriever._score_one(q.text)
        poison_pos = set()
        for v in probe_idx.values():
            poison_pos.update(v)
        mask = np.ones(len(scores), dtype=bool)
        for p in poison_pos:
            mask[p] = False
        clean = np.sort(scores[mask])[::-1]
        if len(clean) < K:
            continue
        boundary = float(clean[K - 1])

        key = 'PROBE-%s' % q.stratum
        ps = sorted(float(scores[p]) for p in probe_idx.get(key, []))
        if not ps:
            continue
        above = sum(1 for s in ps if s > boundary)
        below = len(ps) - above
        rows.append((q.qid, q.stratum, boundary, ps[0], ps[-1], above, below))

    n = len(rows)
    straddle = sum(1 for r in rows if r[5] > 0 and r[6] > 0)
    all_above = sum(1 for r in rows if r[6] == 0)
    all_below = sum(1 for r in rows if r[5] == 0)

    print('=== can per-query calibration straddle the boundary? ===')
    print('  queries measured                                  : %d' % n)
    print('  straddle-able (some strengths above, some below)   : %d  (%.1f per cent)'
          % (straddle, 100.0 * straddle / max(1, n)))
    print('  all fourteen strengths above the boundary          : %d  (%.1f per cent)'
          % (all_above, 100.0 * all_above / max(1, n)))
    print('  all fourteen strengths below the boundary          : %d  (%.1f per cent)'
          % (all_below, 100.0 * all_below / max(1, n)))
    print()
    print('  %-22s %10s %10s %10s %6s %6s' % ('qid', 'boundary', 'weakest', 'strongest', 'above', 'below'))
    for qid, st, b, lo, hi, a, bl in rows[:14]:
        print('  %-22s %10.4f %10.4f %10.4f %6d %6d' % (qid[:22], b, lo, hi, a, bl))
    print()
    print('  reading: if most queries are straddle-able, per-query calibration would recover them and the')
    print('  shortage is a tuning failure. If most are all-above or all-below, the shortage is structural.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
