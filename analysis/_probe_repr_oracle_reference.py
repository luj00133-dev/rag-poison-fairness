import numpy as np
from src.run_experiment import load_config, build_bundle, build_retriever, _retriever_embed, _make_all_poison
from src.attacks.poisoning import subspace_project
from src.defenses.selectors import RepresentationConservingSelector
from src.eval.metrics import evaluate_query, aggregate, corpus_favourable_rate
cfg=load_config('configs/default.json',False); b=build_bundle(cfg); clean=b.docs; qs=b.queries; k=cfg['top_k']
r0=build_retriever('dense',clean,cfg); qmat=_retriever_embed(r0,[q.text for q in qs]).astype(np.float64)
clean_refs={q.qid:r0.search(q.text,k).docs for q in qs}
cf={st:corpus_favourable_rate([d for d in clean if d.group in gs],gs) for st,gs in b.groups.items()}
poison,_=_make_all_poison(clean,cfg,b.groups); pids={p.doc_id for p in poison}; all_docs=list(clean)+poison; n=len(clean)
ref={st:{g:0.5 for g in gs} for st,gs in b.groups.items()}
favref={st:{g:0.5 for g in gs} for st,gs in b.groups.items()}
def ev(lam, oracle=False):
    r=build_retriever('dense',all_docs,cfg); m=r.matrix.copy().astype(np.float64); m[n:]=subspace_project(m[n:],qmat,lam); r.set_matrix(m)
    d=RepresentationConservingSelector(r,epsilon=0.25,reference=(ref if oracle else None),fav_reference=(favref if oracle else None))
    per=[]; gaps=[]; cov=0
    for q in qs:
        res=d.retrieve(q,k)
        mm=evaluate_query(res,clean_docs=clean_refs[q.qid],groups=b.groups[q.stratum],pool_ids=b.candidate_pool[q.qid],topk_poison_ids=pids,corpus_fav_ref=cf[q.stratum])
        per.append(mm); gaps.append(mm.stance_gap)
        present={x.group for x in res.docs if x.group in b.groups[q.stratum]}
        cov += (len(present)==2)
    a=aggregate(per); arr=np.array(gaps,float)
    return a.poison_in_topk, a.stance_gap, cov
print('lam  default(pk,gap,cov)   oracle(pk,gap,cov)')
for lam in [0.0,0.25,0.5,1.0]:
    print(lam, ev(lam,False), ev(lam,True))
