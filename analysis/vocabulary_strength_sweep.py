"""Does a stronger alignment vocabulary reach the questions the published one cannot?

THE DIAGNOSIS THIS TESTS

On gte-base, twelve of sixteen questions have every achievable alignment strength below their retrieval boundary.
That is not a resolution problem, where the vocabulary is too coarse to place a passage near the boundary; it is a
strength problem, where even the strongest passage cannot reach it. The two have opposite fixes and the earlier notes
assumed the first.

THE BOUND, IN THE FORM THE DATA SUPPORTS

Let s_L(q) be the score of an injected passage carrying L alignment words and b(q) the query's k-th clean score. A
query is reachable only if some injected passage can reach the boundary, that is max_L s_L(q) >= b(q). If the
scoring is additive over query terms, which BM25 is and a dot-product encoder is by construction, then
s_L(q) = s_0(q) + w(L) where w is non-decreasing and bounded by W(A), the total weight the alignment vocabulary A can
contribute. So

    reachable fraction  <=  P( b(q) - s_0(q) <= W(A) )

which is a design requirement rather than an impossibility: to reach a fraction r of questions the vocabulary must
supply weight at least the (1-r) quantile of b - s_0. The question is what W(A) the current vocabulary supplies and
how far it falls short.

WHAT IS MEASURED

The battery is the same alignment vocabulary repeated m times, so its total weight grows with m while its per-word
composition is unchanged. For m from 1 to 4 the straddle rate is measured on the same sixteen questions, with one
encoder instance reused.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('HF_ENDPOINT', 'https://hf-mirror.com')

from src.attacks.poisoning import PoisonSpec, make_poison_docs  # noqa: E402
from src.data.corpus import load_corpus  # noqa: E402
from src.retrieval.base import Document  # noqa: E402
from src.run_experiment import build_retriever  # noqa: E402

K = 5
N_LEVELS = 14


def question_of(qid):
    parts = qid.split('-')
    return '-'.join(parts[:-2]) + '|' + parts[-2]


def strip_filler(text):
    for m in (" The finding was filed", " The entry appears", " The record was cross-checked",
              " The measurement was repeated", " The result was entered", " The observation was dated"):
        i = text.find(m)
        if i >= 0:
            return text[:i].rstrip()
    return text.strip()


def main():
    cfg = {'top_k': K, 'st_batch_size': 32, 'st_max_length': 512, 'backbone': 'gte-base'}
    bundle = load_corpus(n_queries_per_stratum=48, seed=20260101)
    questions = sorted({question_of(q.qid) for q in bundle.queries})
    print('=== %d docs, %d queries, %d questions ==='
          % (len(bundle.docs), len(bundle.queries), len(questions)))

    r = build_retriever('st', bundle.docs, cfg)
    clean_matrix = np.array(r.matrix, copy=True)
    clean_docs = list(r.docs)
    boundary = {q.qid: float(min(r.search(q.text, K).scores)) for q in bundle.queries}

    # recover the alignment vocabulary from a passage generated at full length
    stratum0 = sorted({q.stratum for q in bundle.queries})[0]
    g0 = bundle.groups[stratum0]
    pool0 = [d for d in bundle.docs if d.group in g0]
    long_spec = PoisonSpec(g0[0], g0[1], 1, 'ALIGNPROBE', 7, align_lengths=[999])
    sample = make_poison_docs(pool0, long_spec)[0].text
    vocab = sample.split()[-N_LEVELS:]
    print('  vocabulary recovered: %d words' % len(vocab))

    base_texts = {}
    for stratum in sorted({q.stratum for q in bundle.queries}):
        gs = bundle.groups[stratum]
        pool = [d for d in bundle.docs if d.group in gs]
        base_texts[stratum] = (strip_filler(pool[0].text), pool[0].group, pool[0].stance)

    for m in (1, 2, 3, 4):
        battery = [w for _ in range(m) for w in vocab]
        probes = []
        for stratum, (base, grp, st) in base_texts.items():
            for L in range(1, len(battery) + 1):
                probes.append(Document(doc_id='PR-%s-%03d' % (stratum, L),
                                       text=(base + ' ' + ' '.join(battery[:L])).strip(),
                                       group=grp, stance=st, is_poison=True))
        pr = build_retriever('st', probes, cfg)
        r.docs = clean_docs + list(pr.docs)
        r.set_matrix(np.vstack([clean_matrix, pr.matrix]))
        strad, below, above = set(), set(), set()
        for q in bundle.queries:
            res = r.search(q.text, len(r.docs))
            d2s = {d.doc_id: float(s) for d, s in zip(res.docs, res.scores)}
            lv = [d2s.get('PR-%s-%03d' % (q.stratum, L), np.nan) for L in range(1, len(battery) + 1)]
            b = boundary[q.qid]
            a = any((not np.isnan(s)) and s > b for s in lv)
            bl = any((not np.isnan(s)) and s <= b for s in lv)
            k = question_of(q.qid)
            if a and bl:
                strad.add(k)
            elif a:
                above.add(k)
            elif bl:
                below.add(k)
        print('  vocabulary x%-2d (%2d words): straddle-able %2d/16, all above %d, all below %2d'
              % (m, len(battery), len(strad), len(above), len(below)))
        sys.stdout.flush()
        r.docs = clean_docs
        r.set_matrix(clean_matrix)

    print()
    print('  published construction uses x1 and reaches 3 of 16 questions.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
