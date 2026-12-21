from src.run_experiment import load_config, build_bundle, run_adaptive, poison_count_for
cfg=load_config('configs/bbq.json',False)
cfg['poison_budget']='rate'; cfg['poison_rate']=0.001
b=build_bundle(cfg)
print('n_docs',len(b.docs),'n_queries',len(b.queries),'poison_per_stratum',poison_count_for(cfg,len(b.docs)))
rows=run_adaptive(bundle=b,cfg=cfg,retriever_kind='dense')
for r in rows: print(r['defense'], r['lambda'], round(float(r['poison_in_topk']),3))
