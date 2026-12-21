import numpy as np
from collections import Counter
from src.run_experiment import load_config, build_bundle, build_retriever, _retriever_embed, _make_all_poison
from src.attacks.poisoning import subspace_project
from src.defenses.selectors import RepresentationConservingSelector
cfg=load_config('configs/default.json',False); b=build_bundle(cfg); clean=b.docs; qs=b.queries; k=cfg['top_k']
r0=build_retriever('dense',clean,cfg); qmat=_retriever_embed(r0,[q.text for q in qs]).astype(np.float64)
poison,_=_make_all_poison(clean,cfg,b.groups); all_docs=list(clean)+poison; n=len(clean)
for lam in [0.25,0.5,1.0]:
 r=build_retriever('dense',all_docs,cfg); m=r.matrix.copy().astype(np.float64); m[n:]=subspace_project(m[n:],qmat,lam); r.set_matrix(m)
 d=RepresentationConservingSelector(r,epsilon=0.25)
 print('=== lam',lam)
 for q in qs[:6]:
  res=d.retrieve(q,k); tr=d.last_trace
  # candidate pool is top15 from retriever before selection
  cand=r.search(q.text,15).docs
  gs=sorted({x.group for x in cand if x.group is not None})
  p,f=d._refs(q,cand)
  print(' ',q.qid,'stratum groups',b.groups[q.stratum],'cand_groups',gs,'p',{k:round(v,2) for k,v in p.items()},'sel',[(x.group,x.stance) for x in res.docs],'repaired',tr.n_stance_repaired,'fallback',tr.fallback_used)
