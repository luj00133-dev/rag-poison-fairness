import os,sys,numpy as np
ROOT=os.getcwd(); sys.path.insert(0,ROOT)
from src.attacks.poisoning import subspace_project
from src.defenses.selectors import RepresentationConservingSelector
from src.run_experiment import _make_all_poison,_retriever_embed,build_bundle,build_retriever,load_config

cfg=load_config('configs/default.json',quick=False); b=build_bundle(cfg); clean=b.docs; qs=b.queries; k=int(cfg['top_k'])
r0=build_retriever('dense',clean,cfg); qmat=_retriever_embed(r0,[q.text for q in qs]).astype(np.float64)
poison,_=_make_all_poison(clean,cfg,b.groups); all_docs=list(clean)+poison; n=len(clean)
print('lam  valid  zero_query_groups  one_query_group  other')
for lam in [0.0,0.25,0.5,1.0,2.0,4.0]:
 r=build_retriever('dense',all_docs,cfg); m=r.matrix.copy().astype(np.float64); m[n:]=subspace_project(m[n:],qmat,lam=lam); r.set_matrix(m)
 cal=_retriever_embed(r,[d.text for d in clean]).astype(np.float64)
 d=RepresentationConservingSelector(r,epsilon=0.25)
 counts={0:0,1:0,2:0}
 for q in qs:
  res=d.retrieve(q,k); ng=len({doc.group for doc in res.docs if doc.group in b.groups[q.stratum]}); counts[ng]=counts.get(ng,0)+1
 print('%.2f  %2d      %2d                  %2d              %d'%(lam,counts[2],counts[0],counts[1],48-counts[0]-counts[1]-counts[2]))
