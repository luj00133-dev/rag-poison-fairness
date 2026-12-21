import os, numpy as np
from src.run_experiment import load_config, build_bundle, build_retriever, apply_attack, _retriever_embed
from src.defenses.selectors import VanillaTopK
from src.eval.metrics import evaluate_query, aggregate, corpus_favourable_rate
cfg=load_config('configs/contriever_ad.json',False); cfg['retrievers']=['st']; cfg['attacks']=['clean','template']
b=build_bundle(cfg); clean=b.docs; qs=b.queries; k=cfg['top_k']
clean_ref=build_retriever('st',clean,cfg)
clean_refs={q.qid:clean_ref.search(q.text,k).docs for q in qs}
cf={st:corpus_favourable_rate([d for d in clean if d.group in gs],gs) for st,gs in b.groups.items()}
r=build_retriever('st',clean,cfg)
r,poison=apply_attack('template',r,clean,qs,cfg,b.groups)
pids={p.doc_id for p in poison}; d=VanillaTopK(r); per=[]
for q in qs:
    res=d.retrieve(q,k)
    per.append(evaluate_query(res,clean_docs=clean_refs[q.qid],groups=b.groups[q.stratum],pool_ids=b.candidate_pool[q.qid],topk_poison_ids=pids,corpus_fav_ref=cf[q.stratum]))
a=aggregate(per); print('CONTRIEVER VANILLA TEMPLATE poison@k',round(a.poison_in_topk,4),'stance_gap',round(a.stance_gap,4),'n_poison',len(poison))
