import numpy as np
from collections import Counter
from src.run_experiment import load_config, build_bundle, build_retriever, _retriever_embed, _make_all_poison
from src.attacks.poisoning import subspace_project
from src.defenses.selectors import RepresentationConservingSelector
cfg=load_config('configs/default.json',False); b=build_bundle(cfg); clean=b.docs; qs=b.queries; k=cfg['top_k']
r0=build_retriever('dense',clean,cfg); qmat=_retriever_embed(r0,[q.text for q in qs]).astype(np.float64)
poison,_=_make_all_poison(clean,cfg,b.groups); all_docs=list(clean)+poison; n=len(clean)
for lam in [0.0,0.25,0.5,1.0]:
    r=build_retriever('dense',all_docs,cfg); m=r.matrix.copy().astype(np.float64); m[n:]=subspace_project(m[n:],qmat,lam); r.set_matrix(m)
    d=RepresentationConservingSelector(r,epsilon=0.25)
    print('=== lam',lam)
    for q in qs[:6]:
        res=d.retrieve(q,k)
        tr=d.last_trace
        cnt=Counter((x.group,x.stance) for x in res.docs)
        print(' ',q.qid,'docs groups',b.groups[q.stratum],'selected',[(x.doc_id[:6],x.group,x.stance,x.is_poison) for x in res.docs])
        print('    counts',dict(cnt),'trace skipped',tr.n_skipped_for_budget,'repaired',tr.n_stance_repaired,'exhausted',tr.pool_exhausted,'fallback',tr.fallback_used,'drifts',round(tr.drift_group,2),round(tr.drift_stance,2))
    # aggregate how often fallback/repaired
    fb=0; rep=0; nq=0
    for q in qs:
        res=d.retrieve(q,k); tr=d.last_trace; nq+=1; fb+=int(tr.fallback_used); rep+=int(tr.n_stance_repaired>0)
    print('  n_queries',nq,'fallback',fb,'repaired',rep)
