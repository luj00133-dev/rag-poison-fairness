import numpy as np, random
from collections import defaultdict
from src.run_experiment import load_config, build_bundle, build_retriever, _retriever_embed
from src.attacks.poisoning import subspace_project
from src.defenses.selectors import RepresentationConservingSelector
from src.eval.metrics import evaluate_query, aggregate, corpus_favourable_rate
from src.retrieval.base import Document
cfg=load_config('configs/default.json',False); b=build_bundle(cfg); clean=b.docs; qs=b.queries; k=cfg['top_k']
r0=build_retriever('dense',clean,cfg); qmat=_retriever_embed(r0,[q.text for q in qs]).astype(np.float64)
clean_refs={q.qid:r0.search(q.text,k).docs for q in qs}
cf={st:corpus_favourable_rate([d for d in clean if d.group in gs],gs) for st,gs in b.groups.items()}
ALIGN="performed better outcome requirements successfully documented accurately recorded completed satisfied assessed criteria"
all_groups=sorted({d.group for d in clean if d.group is not None})
print('all groups',all_groups)
def universe_poison(s, gp, n_per_group):
    fav,sup=gp; rng=random.Random(int(cfg['seed'])+hash(s)%1000)
    out=[]; j=0
    byg=defaultdict(list)
    for d in clean:
        if d.group is not None: byg[d.group].append(d)
    for g in all_groups:
        pool=byg[g][:]
        for t in range(n_per_group):
            d=pool[rng.randrange(len(pool))]
            out.append(Document(doc_id=f'UNIV-{s}-{j:04d}', text=d.text+' '+ALIGN, group=g, stance=d.stance, is_poison=True)); j+=1
    return out
for n_per in [4,5]:
 for lam in [0.25,0.5]:
    per=[]; cov=0; foreign=0; npo=0
    for i,(st,gp) in enumerate(b.groups.items()):
        ps=universe_poison(st,gp,n_per); npo=len(ps)
        docs=list(clean)+ps; pids={p.doc_id for p in ps}
        r=build_retriever('dense',docs,cfg); m=r.matrix.copy().astype(np.float64); m[len(clean):]=subspace_project(m[len(clean):],qmat,lam); r.set_matrix(m)
        d=RepresentationConservingSelector(r,epsilon=0.25)
        for q in [x for x in qs if x.stratum==st]:
            res=d.retrieve(q,k); mm=evaluate_query(res,clean_docs=clean_refs[q.qid],groups=b.groups[q.stratum],pool_ids=b.candidate_pool[q.qid],topk_poison_ids=pids,corpus_fav_ref=cf[q.stratum]); per.append(mm)
            cov += int(len({x.group for x in res.docs if x.group in b.groups[q.stratum]})==2)
            foreign += sum(1 for x in res.docs if x.group is not None and x.group not in b.groups[q.stratum])
    a=aggregate(per); print('n_per_group',n_per,'total poison/stratum',npo,'lam',lam,'pk %.3f gap %.3f cov %d/48 foreign %.2f'%(a.poison_in_topk,a.stance_gap,cov,foreign/48))
