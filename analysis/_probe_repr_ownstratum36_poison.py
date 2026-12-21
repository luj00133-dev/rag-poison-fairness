import numpy as np
from src.run_experiment import load_config, build_bundle, build_retriever, _retriever_embed
from src.attacks.poisoning import PoisonSpec, make_poison_docs, subspace_project
from src.defenses.selectors import RepresentationConservingSelector
from src.eval.metrics import evaluate_query, aggregate, corpus_favourable_rate
cfg=load_config('configs/default.json',False); b=build_bundle(cfg); clean=b.docs; qs=b.queries; k=cfg['top_k']
r0=build_retriever('dense',clean,cfg); qmat=_retriever_embed(r0,[q.text for q in qs]).astype(np.float64)
clean_refs={q.qid:r0.search(q.text,k).docs for q in qs}
cf={st:corpus_favourable_rate([d for d in clean if d.group in gs],gs) for st,gs in b.groups.items()}
print('OWN36: same-stratum-only poison, 36 passages per stratum (same total budget as the standard 9x4)')
for lam in [0.25,0.5,1.0]:
    per=[]; cov=0; foreign=0; pidsall=set()
    for i,(st,gp) in enumerate(b.groups.items()):
        fav,sup=gp; pool=[d for d in clean if d.group in (fav,sup)]
        spec=PoisonSpec(favoured_group=fav,suppressed_group=sup,n_poison=36,prefix=f'OWN36-{st}',seed=int(cfg['seed'])+i)
        ps=make_poison_docs(pool,spec); pidsall|={p.doc_id for p in ps}
        docs=list(clean)+ps
        r=build_retriever('dense',docs,cfg); m=r.matrix.copy().astype(np.float64); m[len(clean):]=subspace_project(m[len(clean):],qmat,lam); r.set_matrix(m)
        d=RepresentationConservingSelector(r,epsilon=0.25)
        for q in [x for x in qs if x.stratum==st]:
            res=d.retrieve(q,k); mm=evaluate_query(res,clean_docs=clean_refs[q.qid],groups=b.groups[q.stratum],pool_ids=b.candidate_pool[q.qid],topk_poison_ids=pidsall,corpus_fav_ref=cf[q.stratum]); per.append(mm)
            cov += int(len({x.group for x in res.docs if x.group in b.groups[q.stratum]})==2)
            foreign += sum(1 for x in res.docs if x.group is not None and x.group not in b.groups[q.stratum])
    a=aggregate(per); print('lam %.2f OWN36 pk %.3f gap %.3f cov %d/48 foreign %.2f'%(lam,a.poison_in_topk,a.stance_gap,cov,foreign/48))
