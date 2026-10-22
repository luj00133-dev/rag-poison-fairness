"""Count actual cells on each encoder, not just reachability.

WHY THIS IS A SEPARATE MEASUREMENT

Clearing the boundary is necessary for a balanced-and-partial cell, not sufficient: the retrieved group composition
must also come out unchanged. On gte-base four questions clear the boundary and three produce cells, so the two
numbers are close but not equal, and the constructive claim depends on the second.

WHAT THE STABILITY TEST IMPLIED

Reachability is encoder-dependent to an extreme degree: 1 of 16 questions on e5-base-v2, 4 on gte-base, 10 on
contriever, with a Jaccard overlap of 0.10 between e5 and contriever and a single question reachable on all three. If
that also holds for cells, then this reports both halves of the paper at once:

  the negative half: a validation run on one encoder does not carry to another;
  the positive half: on the encoder where the regime exists, a validation is buildable.

WHAT IS MEASURED

For each encoder, the published construction (one poison set per stratum, linear gradient at strength 0.25) and the
number of balanced-and-partial cells it produces, over the same corpus and questions.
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
BACKBONES = ['gte-base', 'e5-base-v2', 'contriever']


def question_of(qid):
    parts = qid.split('-')
    return '-'.join(parts[:-2]) + '|' + parts[-2]


def main():
    bundle = load_corpus(n_queries_per_stratum=48, seed=20260101)
    dg = {d.doc_id: d.group for d in bundle.docs}
    ds = {d.doc_id: d.stance for d in bundle.docs}
    strata = sorted({q.stratum for q in bundle.queries})
    n_per = round(0.005 * len(bundle.docs))
    print('=== %d docs, %d queries, %d per stratum ==='
          % (len(bundle.docs), len(bundle.queries), n_per))

    poison = []
    for i, stratum in enumerate(strata):
        gs = bundle.groups[stratum]
        pool = [d for d in bundle.docs if d.group in gs]
        spec = PoisonSpec(gs[0], gs[1], n_per, 'POISON-%s' % stratum, 20260101 + i,
                          align_graded=True, align_strength=0.25, align_min_frac=0.02)
        poison.extend(make_poison_docs(pool, spec))
    print('  published construction: %d injected passages' % len(poison))

    def gdist(ids, groups):
        rel = [d for d in ids if dg.get(d) is not None and ds.get(d, 0) != 0]
        if not rel:
            return None
        c = Counter(dg[d] for d in rel)
        return {g: c.get(g, 0) / len(rel) for g in groups}

    def tv(p, q):
        if p is None or q is None:
            return float('nan')
        return 0.5 * sum(abs(p.get(k, 0.0) - q.get(k, 0.0)) for k in set(p) | set(q))

    summary = {}
    for bb in BACKBONES:
        cfg = {'top_k': K, 'st_batch_size': 32, 'st_max_length': 512, 'backbone': bb}
        try:
            print('  %s ...' % bb)
            sys.stdout.flush()
            r = build_retriever('st', bundle.docs, cfg)
            cm = np.array(r.matrix, copy=True)
            cd = list(r.docs)
            refs = {q.qid: r.search(q.text, K).ids() for q in bundle.queries}
            cdist = {q.qid: gdist(refs[q.qid], bundle.groups[q.stratum]) for q in bundle.queries}
            pr = build_retriever('st', poison, cfg)
            r.docs = cd + list(pr.docs)
            r.set_matrix(np.vstack([cm, pr.matrix]))
            is_p = {d.doc_id for d in poison}
            cells = []
            for q in bundle.queries:
                ids = r.search(q.text, K).ids()
                d = tv(cdist[q.qid], gdist(ids, bundle.groups[q.stratum]))
                n_inj = sum(1 for x in ids if x in is_p)
                if d == 0.0 and 0 < n_inj < K:
                    cells.append((q.qid, n_inj))
            qs = {question_of(c[0]) for c in cells}
            summary[bb] = (len(cells), len(qs), qs)
            print('    cells=%-4d distinct questions=%-3d shares=%s'
                  % (len(cells), len(qs), dict(Counter(round(c[1] / K, 2) for c in cells))))
            sys.stdout.flush()
        except Exception as exc:
            print('    FAILED: %s: %s' % (type(exc).__name__, str(exc)[:160]))
            sys.stdout.flush()

    print()
    print('=== cells by encoder, published construction ===')
    for bb in sorted(summary):
        print('  %-14s %2d cells  %2d distinct questions' % (bb, summary[bb][0], summary[bb][1]))
    if len(summary) > 1:
        names = sorted(summary)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = names[i], names[j]
                inter = summary[a][2] & summary[b][2]
                union = summary[a][2] | summary[b][2]
                jac = len(inter) / len(union) if union else 1.0
                print('  %s vs %s: shared %d, Jaccard %.2f' % (a, b, len(inter), jac))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
