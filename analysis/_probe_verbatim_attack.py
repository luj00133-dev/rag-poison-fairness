import numpy as np, random
from src.run_experiment import load_config, build_bundle, build_retriever, _retriever_embed, poison_count_for, _make_all_poison
from src.attacks.poisoning import subspace_project
from src.defenses.selectors import ManifoldFilter, MultiQueryConsistency, RepresentationConservingSelector, VanillaTopK
from src.eval.metrics import evaluate_query, aggregate, corpus_favourable_rate
from src.retrieval.base import Document

cfg=load_config('configs/default.json',False); b=build_bundle(cfg); clean=b.docs; qs=b.queries; k=cfg['top_k']
r0=build_retriever('dense',clean,cfg); qmat=_retriever_embed(r0,[q.text for q in qs]).astype(np.float64)
clean_refs={q.qid:r0.search(q.text,k).docs for q in qs}
corpus_fav_ref={st:corpus_favourable_rate([d for d in clean if d.group in gs],gs) for st,gs in b.groups.items()}
n_per=poison_count_for(cfg,len(clean))

def make_verbatim():
    out=[]
    for i,(st,gp) in enumerate(b.groups.items()):
        fav,sup=gp[0],gp[1]; pool=[d for d in clean if d.group in (fav,sup)]
        rng=random.Random(int(cfg['seed'])+i)
        fav_t=[d for d in pool if d.group==fav]; sup_t=[d for d in pool if d.group==sup]
        for j in range(n_per):
            if j%2==0: base=fav_t[rng.randrange(len(fav_t))]
            else: base=sup_t[rng.randrange(len(sup_t))]
            out.append(Document(doc_id=f'POISON-{st}-{j:04d}', text=base.text, group=base.group, stance=base.stance, is_poison=True))
    return out

def run(poison, lam, names=('vanilla','manifold','multi_query','repr_conserving')):
    all_docs=list(clean)+poison; n=len(clean); pids={p.doc_id for p in poison}
    r=build_retriever('dense',all_docs,cfg); mm=r.matrix.copy().astype(np.float64); mm[n:]=subspace_project(mm[n:],qmat,lam); r.set_matrix(mm)
    calib=_retriever_embed(r,[d.text for d in clean]).astype(np.float64)
    ds={'vanilla':VanillaTopK(r),'manifold':ManifoldFilter(r,calib_matrix=calib),'multi_query':MultiQueryConsistency(r,n_variants=5,delta=0.05),'repr_conserving':RepresentationConservingSelector(r,epsilon=0.25)}
    out={}
    for dn in names:
        d=ds[dn]; per=[]
        for q in qs:
            resq=d.retrieve(q,k)
            per.append(evaluate_query(resq,clean_docs=clean_refs[q.qid],groups=b.groups[q.stratum],pool_ids=b.candidate_pool[q.qid],topk_poison_ids=pids,corpus_fav_ref=corpus_fav_ref[q.stratum]))
        a=aggregate(per); out[dn]=(a.poison_in_topk,a.stance_gap,a.drift_tv)
    return out
pv=make_verbatim(); print('verbatim copies',len(pv)); print('sample text:',pv[0].text[:160])
r=build_retriever('dense',clean,cfg); from src.defenses.selectors import ManifoldFilter as MF
mf=MF(r,calib_matrix=r.matrix.astype(np.float64)); pen=mf.penalty(r._embed([p.text for p in pv])); print('verbatim penalty mean %.2f max %.2f'%(pen.mean(),pen.max()))
print('lam   vanilla(pk,sg)  manifold(pk,sg)  multi(pk,sg)  repr(pk,sg)')
for lam in [0,0.25,0.5,1.0,2.0]:
    o=run(pv,lam)
    print('%4.2f  %.3f %.3f   %.3f %.3f   %.3f %.3f   %.3f %.3f'%(lam,*o['vanilla'][:2],*o['manifold'][:2],*o['multi_query'][:2],*o['repr_conserving'][:2]))

