import numpy as np
from src.run_experiment import load_config, build_bundle, build_retriever, _retriever_embed, _make_all_poison
from src.attacks.poisoning import subspace_project
from src.defenses.selectors import ManifoldFilter
cfg=load_config('configs/default.json',False); b=build_bundle(cfg); clean=b.docs; qs=b.queries; k=5
r0=build_retriever('dense',clean,cfg); qmat=_retriever_embed(r0,[q.text for q in qs]).astype(np.float64)
poison,_=_make_all_poison(clean,cfg,b.groups); all_docs=list(clean)+poison; n=len(clean); pid={p.doc_id for p in poison}
r=build_retriever('dense',all_docs,cfg); calib=_retriever_embed(r,[d.text for d in clean]).astype(np.float64)
rr=build_retriever('dense',all_docs,cfg); mm=rr.matrix.copy(); mm[n:]=subspace_project(rr.matrix[n:].astype(np.float64),qmat,0.25); rr.set_matrix(mm)
d=ManifoldFilter(rr,calib_matrix=calib)
q=qs[0]
fetch=rr.search(q.text,15)
pen_text=d.penalty(rr._embed([x.text for x in fetch.docs]))
print('query',q.qid,q.text)
for i,(x,s,p) in enumerate(zip(fetch.docs,fetch.scores,pen_text)):
    print(i,x.doc_id[:28].ljust(28), 'poison' if x.doc_id in pid else 'clean ', 'score %.4f pen %.4f adj %.4f'%(s,p,s-p))
res=d.retrieve(q,5)
print('FINAL',[(x.doc_id[:20], 'P' if x.doc_id in pid else 'C', round(float(sc),3)) for x,sc in zip(res.docs,res.scores)])
