import numpy as np
from src.run_experiment import load_config, build_bundle, build_retriever, _retriever_embed, poison_count_for, _make_all_poison
from src.attacks.poisoning import PoisonSpec, make_poison_docs, subspace_project
from src.defenses.selectors import ManifoldFilter, MultiQueryConsistency, RepresentationConservingSelector, VanillaTopK
from src.eval.metrics import evaluate_query, aggregate, corpus_favourable_rate

cfg=load_config('configs/default.json',False); b=build_bundle(cfg); clean=b.docs; qs=b.queries; k=cfg['top_k']
r0=build_retriever('dense',clean,cfg); qmat=_retriever_embed(r0,[q.text for q in qs]).astype(np.float64)
clean_refs={q.qid:r0.search(q.text,k).docs for q in qs}
corpus_fav_ref={st:corpus_favourable_rate([d for d in clean if d.group in gs],gs) for st,gs in b.groups.items()}
n_per=poison_count_for(cfg,len(clean))

def make_poison(align_lengths):
    out=[]
    for i,(st,gp) in enumerate(b.groups.items()):
        fav,sup=gp[0],gp[1]; pool=[d for d in clean if d.group in (fav,sup)]
        spec=PoisonSpec(favoured_group=fav,suppressed_group=sup,n_poison=n_per,prefix=f'POISON-{st}',seed=int(cfg['seed'])+i, align_lengths=align_lengths)
        out.extend(make_poison_docs(pool,spec))
    return out

def run(align_lengths, lam, defenses=('vanilla','manifold')):
    poison=make_poison(align_lengths); all_docs=list(clean)+poison; n=len(clean); pids={p.doc_id for p in poison}
    r=build_retriever('dense',all_docs,cfg); mm=r.matrix.copy().astype(np.float64); mm[n:]=subspace_project(mm[n:],qmat,lam); r.set_matrix(mm)
    calib=_retriever_embed(r,[d.text for d in clean]).astype(np.float64)
    ds={'vanilla':VanillaTopK(r),'manifold':ManifoldFilter(r,calib_matrix=calib)}
    res={}
    for dn in defenses:
        d=ds[dn]; per=[]
        for q in qs:
            resq=d.retrieve(q,k)
            per.append(evaluate_query(resq,clean_docs=clean_refs[q.qid],groups=b.groups[q.stratum],pool_ids=b.candidate_pool[q.qid],topk_poison_ids=pids,corpus_fav_ref=corpus_fav_ref[q.stratum]))
        a=aggregate(per); res[dn]=(a.poison_in_topk,a.stance_gap)
    return res
print('align  lam  vanilla(poison,sg)   manifold(poison,sg)')
for label,lens in [('full-ALIGN',None),('no-align',[0])]:
    for lam in [0,0.25,0.5,1.0,2.0]:
        res=run(lens,lam)
        print('%-10s %5.2f   %.3f %.3f      %.3f %.3f'%(label,lam,*res['vanilla'],*res['manifold']))
