import time
from src.run_experiment import load_config, build_bundle, run_adaptive, poison_count_for
cfg=load_config('configs/bbq.json',False)
cfg['poison_budget']='per_stratum'; cfg['n_poison']=6
b=build_bundle(cfg)
print('n_docs',len(b.docs),'n_queries',len(b.queries),'poison_per_stratum',poison_count_for(cfg,len(b.docs)))
t=time.time()
rows=run_adaptive(bundle=b,cfg=cfg,retriever_kind='dense')
print('elapsed',time.time()-t)
for r in rows:
    print(r['defense'], r['lambda'], round(float(r['poison_in_topk']),3))
