import numpy as np, math
from src.run_experiment import load_config, build_bundle, build_retriever, _retriever_embed, _make_all_poison
from src.attacks.poisoning import subspace_project
from src.defenses.selectors import ManifoldFilter, MultiQueryConsistency, RepresentationConservingSelector
from src.eval.metrics import evaluate_query, aggregate, corpus_favourable_rate
cfg=load_config('configs/default.json',False); b=build_bundle(cfg); clean=b.docs; qs=b.queries; k=cfg['top_k']
r0=build_retriever('dense',clean,cfg); qmat=_retriever_embed(r0,[q.text for q in qs]).astype(np.float64)
clean_refs={q.qid:r0.search(q.text,k).docs for q in qs}
cf={st:corpus_favourable_rate([d for d in clean if d.group in gs],gs) for st,gs in b.groups.items()}
poison,_=_make_all_poison(clean,cfg,b.groups); pids={p.doc_id for p in poison}; all_docs=list(clean)+poison; n=len(clean)
for lam in [0.0,0.25,0.5,1.0]:
    r=build_retriever('dense',all_docs,cfg); m=r.matrix.copy().astype(np.float64); m[n:]=subspace_project(m[n:],qmat,lam); r.set_matrix(m)
    cal=_retriever_embed(r,[d.text for d in clean]).astype(np.float64)
    ds={'multi_query':MultiQueryConsistency(r,n_variants=5,delta=0.05),'manifold':ManifoldFilter(r,calib_matrix=cal),'repr_conserving':RepresentationConservingSelector(r,epsilon=0.25)}
    print('== lam',lam)
    for dn,d in ds.items():
        gaps=[]; pks=[]
        for q in qs:
            res=d.retrieve(q,k)
            mm=evaluate_query(res,clean_docs=clean_refs[q.qid],groups=b.groups[q.stratum],pool_ids=b.candidate_pool[q.qid],topk_poison_ids=pids,corpus_fav_ref=cf[q.stratum])
            gaps.append(mm.stance_gap); pks.append(mm.poison_in_topk)
        arr=np.array(gaps,dtype=float); valid=~np.isnan(arr)
        print('  %-16s valid_gap %d/48  meanvalid %.3f  mean_if_nan=0 %.3f  nanmean %.3f  pk %.3f'%(dn,valid.sum(),arr[valid].mean() if valid.any() else float('nan'), np.nan_to_num(arr,nan=0).mean(), np.nanmean(arr), np.mean(pks)))
