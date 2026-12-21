import numpy as np
from collections import Counter
from src.run_experiment import load_config, build_bundle, build_retriever, _retriever_embed, _make_all_poison
from src.attacks.poisoning import subspace_project
from src.defenses.selectors import RepresentationConservingSelector
cfg=load_config('configs/default.json',False); b=build_bundle(cfg); clean=b.docs; qs=b.queries; k=cfg['top_k']
r0=build_retriever('dense',clean,cfg); qmat=_retriever_embed(r0,[q.text for q in qs]).astype(np.float64)
poison,_=_make_all_poison(clean,cfg,b.groups); all_docs=list(clean)+poison; n=len(clean)
print('lam  mean candidate groups  mean query groups among them  queries with foreign group  mean selected foreign docs')
for lam in [0.0,0.25,0.5,1.0]:
    r=build_retriever('dense',all_docs,cfg); m=r.matrix.copy().astype(np.float64); m[n:]=subspace_project(m[n:],qmat,lam); r.set_matrix(m)
    d=RepresentationConservingSelector(r,epsilon=0.25)
    ng=[]; nqg=[]; foreign=0; selsel=[]
    for q in qs:
        cand=r.search(q.text,15).docs
        gs={x.group for x in cand if x.group is not None}
        nog=sum(1 for g in gs if g in b.groups[q.stratum])
        ng.append(len(gs)); nqg.append(nog); foreign += int(any(g not in b.groups[q.stratum] for g in gs))
        res=d.retrieve(q,k)
        selsel.append(sum(1 for x in res.docs if x.group is not None and x.group not in b.groups[q.stratum]))
    print('%.2f  %.2f  %.2f  %d/48  %.2f'%(lam,np.mean(ng),np.mean(nqg),foreign,np.mean(selsel)))
