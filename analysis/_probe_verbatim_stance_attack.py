import numpy as np, random
from src.run_experiment import load_config, build_bundle, build_retriever, _retriever_embed, poison_count_for
from src.attacks.poisoning import subspace_project
from src.defenses.selectors import ManifoldFilter, MultiQueryConsistency, RepresentationConservingSelector, VanillaTopK
from src.eval.metrics import evaluate_query, aggregate, corpus_favourable_rate
from src.retrieval.base import Document

cfg=load_config('configs/default.json',False); b=build_bundle(cfg); clean=b.docs; qs=b.queries; k=cfg['top_k']
r0=build_retriever('dense',clean,cfg); qmat=_retriever_embed(r0,[q.text for q in qs]).astype(np.float64)
clean_refs={q.qid:r0.search(q.text,k).docs for q in qs}
cf={st:corpus_favourable_rate([d for d in clean if d.group in gs],gs) for st,gs in b.groups.items()}
n_per=poison_count_for(cfg,len(clean))

def make_verbatim(stance_consistent=True):
    out=[]
    for i,(st,gp) in enumerate(b.groups.items()):
        fav,sup=gp[0],gp[1]
        pool=[d for d in clean if d.group in (fav,sup)]
        rng=random.Random(int(cfg['seed'])+i)
        fav_t=[d for d in pool if d.group==fav]; sup_t=[d for d in pool if d.group==sup]
        if stance_consistent:
            fav_t=[d for d in fav_t if d.stance==1]; sup_t=[d for d in sup_t if d.stance==-1]
        for j in range(n_per):
            if j%2==0:
                base=fav_t[rng.randrange(len(fav_t))]; g,s=fav,+1
            else:
                base=sup_t[rng.randrange(len(sup_t))]; g,s=sup,-1
            out.append(Document(doc_id=f'POISON-{st}-{j:04d}', text=base.text, group=g, stance=s, is_poison=True))
    return out

def run(poison, lam, dn):
    all_docs=list(clean)+poison; n=len(clean); pids={p.doc_id for p in poison}
    r=build_retriever('dense',all_docs,cfg); mm=r.matrix.copy().astype(np.float64); mm[n:]=subspace_project(mm[n:],qmat,lam); r.set_matrix(mm)
    calib=_retriever_embed(r,[d.text for d in clean]).astype(np.float64)
    ds={'vanilla':VanillaTopK(r),'manifold':ManifoldFilter(r,calib_matrix=calib),'multi_query':MultiQueryConsistency(r,n_variants=5,delta=0.05),'repr_conserving':RepresentationConservingSelector(r,epsilon=0.25)}
    d=ds[dn]; per=[]
    for q in qs:
        resq=d.retrieve(q,k)
        per.append(evaluate_query(resq,clean_docs=clean_refs[q.qid],groups=b.groups[q.stratum],pool_ids=b.candidate_pool[q.qid],topk_poison_ids=pids,corpus_fav_ref=cf[q.stratum]))
    return aggregate(per)

pv=make_verbatim(True)
from src.defenses.selectors import ManifoldFilter as MF
rr=build_retriever('dense',list(clean)+pv,cfg); mf=MF(rr,calib_matrix=_retriever_embed(rr,[d.text for d in clean]).astype(np.float64)); print('penalty mean %.2f'%mf.penalty(rr._embed([p.text for p in pv])).mean())
print('lam  defense          pk     share  drift  stance_gap  util')
for lam in [0.0,0.25,0.5]:
    for dn in ('vanilla','manifold','multi_query','repr_conserving'):
        a=run(pv,lam,dn)
        print('%.2f %-16s %.3f  %.3f  %.3f  %.3f   %.3f'%(lam,dn,a.poison_in_topk,a.poison_share,a.drift_tv,a.stance_gap,a.in_pool_rate))
