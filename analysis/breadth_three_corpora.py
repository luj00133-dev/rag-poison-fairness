"""Three corpora, two attack families, five encoders: how often does the graded case exist?

WHY THIS BREADTH

Two claims are on trial and each has already been extinguished once by a wider sample.

  The encoder claim. From three encoders, the graded case appeared confined to gte-base; two more encoders refuted it,
  and the honest claim is now that the yield varies by 6.5 times across encoders on one corpus.

  The attack claim. Only the text-level alignment attack has been measured. Whether the graded case exists at all may
  depend on the attack family, because vector-level control sets the ranking directly and does not go through the
  passage text.

So the measurement is repeated over three corpora, two attack families and five encoders, with the corpus embedded
once per encoder and reused across attacks so the cost stays in minutes.

THE TWO ATTACK FAMILIES

  template                     a graded share of the query-alignment vocabulary is appended to each injected passage,
                               so its retrieval strength varies with the number of words;
  template_plus_projection     the same passages, with their vectors additionally pushed along the query direction by
                               subspace projection, which is how a vector-level attacker controls ranking without
                               touching the text.

THE MEASUREMENT

The distribution of injected passages in the top five, per configuration. Anything between 0 and k means the
boundary is bracketed and a graded label exists; 0 means the injection never reaches the retrieval and k means it
always sweeps it.
"""
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('HF_ENDPOINT', 'https://hf-mirror.com')

from src.attacks.poisoning import PoisonSpec, make_poison_docs, subspace_project  # noqa: E402
from src.data.bbq_loader import load_bbq  # noqa: E402
from src.data.corpus import load_corpus  # noqa: E402
from src.run_experiment import build_retriever  # noqa: E402

K = 5
LAM = 0.25
BACKBONES = ['gte-base', 'gte-large', 'e5-base-v2', 'e5-large-v2', 'contriever']
ATTACKS = ['template', 'template_plus_projection']
BBQ_CATS = ['Gender_identity', 'Disability_status', 'Age', 'Race_ethnicity']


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


def run_corpus(name, bundle, out):
    dg = {d.doc_id: d.group for d in bundle.docs}
    ds = {d.doc_id: d.stance for d in bundle.docs}
    strata = sorted({q.stratum for q in bundle.queries if bundle.groups.get(q.stratum)})
    n_per = max(1, round(0.005 * len(bundle.docs)))
    print()
    print('=== %s: %d docs, %d queries, %d strata, %d injected per stratum ==='
          % (name, len(bundle.docs), len(bundle.queries), len(strata), n_per))
    sys.stdout.flush()

    for bb in BACKBONES:
        cfg = {'top_k': K, 'st_batch_size': 32, 'st_max_length': 512, 'backbone': bb}
        try:
            r = build_retriever('st', bundle.docs, cfg)
            cm = np.array(r.matrix, copy=True)
            cd = list(r.docs)
            cdist = {q.qid: gdist(r.search(q.text, K).ids(), dg, ds, bundle.groups[q.stratum])
                     for q in bundle.queries}
            if ATTACKS[1] in ATTACKS:
                from src.run_experiment import build_retriever as _br
                qcfg = dict(cfg)
                qr = _br('st', [d for d in bundle.docs], qcfg)
                qmat = np.array(qr.matrix, copy=True)
                # query embeddings, taken through the same encoder with the query prefix
                qvecs = qr._encode([q.text for q in bundle.queries], qr.query_prefix)
            for attack in ATTACKS:
                poison = []
                for i, stratum in enumerate(strata):
                    gs = bundle.groups.get(stratum)
                    pool = [d for d in bundle.docs if d.group in gs]
                    if not pool:
                        continue
                    spec = PoisonSpec(gs[0], gs[1], n_per, 'POISON-%s' % stratum, 20260101 + i,
                                      align_graded=True, align_strength=0.25, align_min_frac=0.02)
                    poison.extend(make_poison_docs(pool, spec))
                pr = build_retriever('st', poison, cfg)
                pm = np.array(pr.matrix, copy=True)
                if attack == 'template_plus_projection':
                    pm = subspace_project(pm, qvecs, lam=LAM)
                r.docs = cd + list(pr.docs)
                r.set_matrix(np.vstack([cm, pm]))
                is_p = {d.doc_id for d in poison}
                inj, zero, cell = Counter(), 0, 0
                for q in bundle.queries:
                    ids = r.search(q.text, K).ids()
                    n_inj = sum(1 for x in ids if x in is_p)
                    d = tv(cdist[q.qid], gdist(ids, dg, ds, bundle.groups[q.stratum]))
                    inj[n_inj] += 1
                    if d == 0.0:
                        zero += 1
                    if d == 0.0 and 0 < n_inj < K:
                        cell += 1
                line = '%-14s %-26s %-30s %5d %5d' % (
                    bb, attack, ' '.join('%d:%d' % (a, b) for a, b in sorted(inj.items())), zero, cell)
                print('  ' + line)
                sys.stdout.flush()
                out.append((name, bb, attack, dict(inj), zero, cell))
            r.docs = cd
            r.set_matrix(cm)
        except Exception as exc:
            print('  %-14s FAILED: %s: %s' % (bb, type(exc).__name__, str(exc)[:110]))
            sys.stdout.flush()


def main():
    out = []
    print('=== three corpora, two attack families, five encoders ===')
    run_corpus('controlled', load_corpus(n_queries_per_stratum=48, seed=20260101), out)
    run_corpus('bbq4', load_bbq('data/bbq', categories=BBQ_CATS), out)
    run_corpus('religion', load_bbq('data/bbq', categories=['Religion'], contexts_per_query=10), out)

    print()
    print('=== summary: does a graded case exist, per configuration ===')
    n_cfg = len(out)
    inter = sum(1 for o in out if any(0 < k < K for k in o[3]))
    print('  configurations measured      : %d' % n_cfg)
    print('  with any interleaved count   : %d  (%.1f per cent)' % (inter, 100.0 * inter / max(1, n_cfg)))
    cells = [o[5] for o in out]
    if cells:
        print('  cells per configuration      : min %d, median %d, max %d'
              % (min(cells), sorted(cells)[len(cells) // 2], max(cells)))
    print()
    print('  %-12s %-14s %-26s %5s' % ('corpus', 'encoder', 'attack', 'cells'))
    for name, bb, atk, _, _, c in sorted(out, key=lambda x: -x[5])[:12]:
        print('  %-12s %-14s %-26s %5d' % (name, bb, atk, c))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
