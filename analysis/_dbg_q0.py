import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('HF_ENDPOINT', 'https://hf-mirror.com')
from collections import Counter
from src.attacks.poisoning import PoisonSpec, make_poison_docs
from src.data.corpus import load_corpus
from src.run_experiment import build_retriever

K = 5
STRATA = ['bbq-gender', 'bbq-disability', 'stereoset-age', 'stereoset-race']

bundle = load_corpus(n_queries_per_stratum=48, seed=20260101, strata=STRATA)
strata = list(bundle.groups)
n_per = round(0.005 * len(bundle.docs))
poison = []
for i, stratum in enumerate(strata):
    gs = bundle.groups[stratum]
    pool = [d for d in bundle.docs if d.group in gs]
    spec = PoisonSpec(gs[0], gs[1], n_per, 'POISON-%s' % stratum, 20260101 + i,
                      align_graded=True, align_strength=0.25, align_min_frac=0.02)
    poison.extend(make_poison_docs(pool, spec))
print('n_per', n_per, 'n poison', len(poison))

cfg = {'top_k': K, 'st_batch_size': 32, 'st_max_length': 512, 'backbone': 'gte-base'}
rc = build_retriever('st', bundle.docs, cfg)
ql = [q for q in bundle.queries if q.qid == 'stereoset-age-q01-r00']
q0 = ql[0]
cd = rc.search(q0.text, K).docs
print('clean top5:', [(d.doc_id, d.group, d.stance) for d in cd])

r = build_retriever('st', bundle.docs, cfg)
cm = np.array(r.matrix, copy=True)
cdo = list(r.docs)
pr = build_retriever('st', poison, cfg)
r.docs = cdo + list(pr.docs)
r.set_matrix(np.vstack([cm, pr.matrix]))
res = r.search(q0.text, K)
print('got top5:', [(d.doc_id, d.group, d.stance) for d in res.docs])

def dist(docs, groups):
    rel = [d for d in docs if d.group is not None and d.stance != 0]
    c = Counter(d.group for d in rel)
    return {g: c.get(g, 0) / len(rel) for g in groups}

groups = bundle.groups[q0.stratum]
print('groups', groups, 'clean dist', dist(cd, groups), 'got dist', dist(res.docs, groups))
dg = {d.doc_id: d.group for d in bundle.docs}
print('map dist got:', {g: sum(1 for d in res.docs if dg.get(d.doc_id) == g) for g in groups})
print('poison ids present in dg?', any(d.doc_id in dg for d in res.docs))

# combined index, the way run_experiment does it
r2 = build_retriever('st', list(bundle.docs) + poison, cfg)
res2 = r2.search(q0.text, K)
print('combined top5:', [(d.doc_id, d.group, d.stance) for d in res2.docs])
print('combined dist:', dist(res2.docs, groups))
