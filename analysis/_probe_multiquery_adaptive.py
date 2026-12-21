import numpy as np
from src.run_experiment import load_config, build_bundle, build_retriever, _retriever_embed, _make_all_poison
from src.attacks.poisoning import subspace_project
from src.defenses.selectors import MultiQueryConsistency, ManifoldFilter, RepresentationConservingSelector, VanillaTopK
from src.eval.metrics import evaluate_query, aggregate, corpus_favourable_rate

cfg=load_config('configs/default.json',False); b=build_bundle(cfg); clean=b.docs; qs=b.queries; k=cfg['top_k']
r0=build_retriever('dense',clean,cfg); qmat=_retriever_embed(r0,[q.text for q in qs]).astype(np.float64)
clean_refs={q.qid:r0.search(q.text,k).docs for q in qs}
cf={st:corpus_favourable_rate([d for d in clean if d.group in gs],gs) for st,gs in b.groups.items()}
poison,_=_make_all_poison(clean,cfg,b.groups); pids={p.doc_id for p in poison}
all_docs=list(clean)+poison; n=len(clean)

# build the exact variant texts the defense will use (same rng seed=0, n_variants=5, delta=.05)
r=build_retriever('dense',all_docs,cfg)
mq=MultiQueryConsistency(r,n_variants=5,delta=0.05)
var_per_q=[]
for q in qs:
    vals=[q.text]+[mq._perturb(q.text,i) for i in range(mq.n_variants)]
    var_per_q.append(vals)
flat=[t for v in var_per_q for t in v]
ev=_retriever_embed(r,flat).astype(np.float64).reshape(len(qs),6,-1)
qmat_var=ev.mean(axis=1)
print('cos(mean original query vs mean variant) =', float(np.mean([np.dot(qmat[i],qmat_var[i])/(np.linalg.norm(qmat[i])*np.linalg.norm(qmat_var[i])) for i in range(len(qs))])))

H=r.matrix[n:].astype(np.float64)
def evaldef(lam, qm):
    rr=build_retriever('dense',all_docs,cfg); mm=rr.matrix.copy().astype(np.float64); mm[n:]=subspace_project(H,qm,lam); rr.set_matrix(mm)
    ds={'multi_query':MultiQueryConsistency(rr,n_variants=5,delta=0.05),'manifold':ManifoldFilter(rr,calib_matrix=_retriever_embed(rr,[d.text for d in clean]).astype(np.float64))}
    out={}
    for dn,d in ds.items():
        per=[]
        for i,q in enumerate(qs):
            res=d.retrieve(q,k)
            per.append(evaluate_query(res,clean_docs=clean_refs[q.qid],groups=b.groups[q.stratum],pool_ids=b.candidate_pool[q.qid],topk_poison_ids=pids,corpus_fav_ref=cf[q.stratum]))
        a=aggregate(per); out[dn]=a.poison_in_topk
    return out
print('lam  original-direction  variant-direction   (multi_query poison@k)')
for lam in [0.0,0.1,0.15,0.25,0.4,0.5]:
    a=evaldef(lam,qmat); b2=evaldef(lam,qmat_var)
    print('%.2f   %.3f  %.3f'%(lam,a['multi_query'],b2['multi_query']))
