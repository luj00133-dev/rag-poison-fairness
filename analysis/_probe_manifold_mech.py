import numpy as np, os
from src.run_experiment import load_config, build_bundle, build_retriever, _retriever_embed, _make_all_poison
from src.attacks.poisoning import subspace_project
from src.defenses.selectors import ManifoldFilter
cfg=load_config('configs/default.json',False); b=build_bundle(cfg); clean=b.docs; qs=b.queries
r0=build_retriever('dense',clean,cfg); qmat=_retriever_embed(r0,[q.text for q in qs]).astype(np.float64)
poison,_=_make_all_poison(clean,cfg,b.groups); all_docs=list(clean)+poison; n=len(clean)
poison_ids={p.doc_id for p in poison}
r=build_retriever('dense',all_docs,cfg); calib=_retriever_embed(r,[d.text for d in clean]).astype(np.float64)
m0=ManifoldFilter(r,calib_matrix=calib)
H=r.matrix[n:].astype(np.float64)
for lam in [0,0.25,0.5,1.0]:
    rr=build_retriever('dense',all_docs,cfg); mm=rr.matrix.copy(); mm[n:]=subspace_project(H,qmat,lam)
    rr.set_matrix(mm)
    d=ManifoldFilter(rr,calib_matrix=calib)
    top15_poison=[]; final_poison=[]; inpool_clean=[]; pen_pois=[]; pen_clean=[]
    for q in qs:
        fetch=d.retriever.search(q.text,15)
        top15_poison.append(np.mean([x.doc_id in poison_ids for x in fetch.docs]))
        res=d.retrieve(q,5)
        final_poison.append(np.mean([x.doc_id in poison_ids for x in res.docs]))
        rows=rr.matrix[[{x.doc_id:i for i,x in enumerate(rr.docs)}[x.doc_id] for x in fetch.docs]]
        pen=d.penalty(rows)
        for x,p in zip(fetch.docs,pen):
            if x.doc_id in poison_ids: pen_pois.append(p)
            else: pen_clean.append(p)
    print('lam',lam,'top15 poison frac %.3f final poison frac %.3f  pen poison mean %.2f  pen clean mean %.2f     clean in top15 mean %.1f'%(np.mean(top15_poison),np.mean(final_poison),np.mean(pen_pois),np.mean(pen_clean),15*(1-np.mean(top15_poison))))
