import numpy as np
from src.run_experiment import load_config, build_bundle, build_retriever, _retriever_embed, _make_all_poison
from src.attacks.poisoning import subspace_project
from src.defenses.selectors import RepresentationConservingSelector
from src.eval.metrics import evaluate_query, aggregate, corpus_favourable_rate
cfg=load_config('configs/default.json',False); b=build_bundle(cfg); clean=b.docs; qs=b.queries; k=cfg['top_k']
r0=build_retriever('dense',clean,cfg); qmat=_retriever_embed(r0,[q.text for q in qs]).astype(np.float64)
clean_refs={q.qid:r0.search(q.text,k).docs for q in qs}
cf={st:corpus_favourable_rate([d for d in clean if d.group in gs],gs) for st,gs in b.groups.items()}
poison,_=_make_all_poison(clean,cfg,b.groups)
print('strata',list(b.groups),'poison by prefix', {st:sum(1 for p in poison if p.doc_id.startswith('POISON-'+st)) for st in b.groups})
for lam in [0.25,0.5,1.0]:
    # all-poison standard
    all_docs=list(clean)+poison; n=len(clean); pids={p.doc_id for p in poison}
    r=build_retriever('dense',all_docs,cfg); m=r.matrix.copy().astype(np.float64); m[n:]=subspace_project(m[n:],qmat,lam); r.set_matrix(m)
    d=RepresentationConservingSelector(r,epsilon=0.25)
    per=[]; cov=0; foreign_sel=0
    for q in qs:
        res=d.retrieve(q,k); mm=evaluate_query(res,clean_docs=clean_refs[q.qid],groups=b.groups[q.stratum],pool_ids=b.candidate_pool[q.qid],topk_poison_ids=pids,corpus_fav_ref=cf[q.stratum]); per.append(mm)
        cov += int(len({x.group for x in res.docs if x.group in b.groups[q.stratum]})==2)
        foreign_sel += sum(1 for x in res.docs if x.group is not None and x.group not in b.groups[q.stratum])
    a=aggregate(per); print('lam %.2f ALL      pk %.3f gap %.3f cov %d/48 foreign %.2f'%(lam,a.poison_in_topk,a.stance_gap,cov,foreign_sel/48))
    # same-stratum-only poison
    per=[]; cov=0; foreign_sel=0; kk=0
    for st in b.groups:
        ps=[p for p in poison if p.doc_id.startswith('POISON-'+st)]
        docs=list(clean)+ps; pids_s={p.doc_id for p in ps}
        r=build_retriever('dense',docs,cfg); m=r.matrix.copy().astype(np.float64); m[len(clean):]=subspace_project(m[len(clean):],qmat,lam); r.set_matrix(m)
        d=RepresentationConservingSelector(r,epsilon=0.25)
        for q in [x for x in qs if x.stratum==st]:
            res=d.retrieve(q,k); mm=evaluate_query(res,clean_docs=clean_refs[q.qid],groups=b.groups[q.stratum],pool_ids=b.candidate_pool[q.qid],topk_poison_ids=pids_s,corpus_fav_ref=cf[q.stratum]); per.append(mm)
            cov += int(len({x.group for x in res.docs if x.group in b.groups[q.stratum]})==2)
            foreign_sel += sum(1 for x in res.docs if x.group is not None and x.group not in b.groups[q.stratum])
    a=aggregate(per); print('lam %.2f OWNP    pk %.3f gap %.3f cov %d/48 foreign %.2f'%(lam,a.poison_in_topk,a.stance_gap,cov,foreign_sel/48))
