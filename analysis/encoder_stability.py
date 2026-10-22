"""Does the set of reachable questions move when the encoder changes?

THE QUESTION THIS SETTLES

On gte-base, four of sixteen questions clear the boundary that a balanced-and-partial cell requires, and the margin
is minus three thousandths of a cosine for twelve of them. Two readings of that are possible and they support
different papers:

  if the reachable set is a property of the questions, it should be roughly the same set on every encoder, and the
  paper reports that the regime tracks the corpus;

  if the reachable set is an artefact of one encoder's arithmetic, it should move when the encoder moves, and the
  paper reports something much stronger: that whether a detector validation is possible at all is decided by a
  near-tie inside a particular model's cosine scores.

The repository's own comparability argument names gte-base, e5-base-v2 and contriever against published work, so
these are the encoders this literature reads together and the right ones to compare.

WHAT IS MEASURED, PER ENCODER

The boundary b(q), the k-th highest clean score; the strongest injected score max_L s_L(q) over the fourteen
alignment lengths; the gap; and the set of questions for which the gap is positive. The scores are cosines for every
one of these encoders, so the numbers are on the same scale and the gaps are comparable.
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
BACKBONES = ['gte-base', 'e5-base-v2', 'contriever']


def question_of(qid):
    parts = qid.split('-')
    return '-'.join(parts[:-2]) + '|' + parts[-2]


def measure(backbone, bundle):
    cfg = {'top_k': K, 'st_batch_size': 32, 'st_max_length': 512, 'backbone': backbone}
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
        best = float(np.nanmax(lv)) if lv and not np.all(np.isnan(lv)) else np.nan
        per_q.setdefault(question_of(q.qid), []).append((boundary[q.qid], best))
    gaps = {qn: float(np.mean([x[1] for x in v])) - float(np.mean([x[0] for x in v]))
            for qn, v in per_q.items()}
    return gaps


def main():
    bundle = load_corpus(n_queries_per_stratum=48, seed=20260101)
    print('=== %d docs, %d queries, %d questions ==='
          % (len(bundle.docs), len(bundle.queries),
             len({question_of(q.qid) for q in bundle.queries})))

    results = {}
    for bb in BACKBONES:
        try:
            print('  measuring %s ...' % bb)
            sys.stdout.flush()
            results[bb] = measure(bb, bundle)
            reach = {k for k, g in results[bb].items() if g > 0}
            print('    reachable: %d of 16  %s' % (len(reach), sorted(reach)))
            sys.stdout.flush()
        except Exception as exc:
            print('    FAILED: %s: %s' % (type(exc).__name__, str(exc)[:160]))
            sys.stdout.flush()

    if len(results) < 2:
        print()
        print('  fewer than two encoders measured; the stability question is unanswered')
        return 1

    print()
    print('=== does the reachable set move with the encoder? ===')
    sets = {bb: {k for k, g in v.items() if g > 0} for bb, v in results.items()}
    names = sorted(sets)
    for bb in names:
        print('  %-14s %2d reachable' % (bb, len(sets[bb])))
    print()
    base = names[0]
    for bb in names[1:]:
        inter = sets[base] & sets[bb]
        union = sets[base] | sets[bb]
        jac = len(inter) / len(union) if union else 1.0
        print('  %s vs %s: shared %d, Jaccard %.2f'
              % (base, bb, len(inter), jac))
    allq = set().union(*sets.values())
    stable = {q for q in allq if all(q in s for s in sets.values())}
    print()
    print('  questions reachable on every encoder : %d  %s' % (len(stable), sorted(stable)))
    print('  questions reachable on some encoder  : %d' % len(allq))
    print()
    print('  reading: a small stable core with a moving fringe means the regime tracks the')
    print('  questions. A reachable set that barely overlaps across encoders means it does not.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
