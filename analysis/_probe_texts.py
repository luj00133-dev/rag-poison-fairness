import numpy as np
from src.run_experiment import load_config, build_bundle, build_retriever, _retriever_embed, poison_count_for, _make_all_poison
from src.attacks.poisoning import PoisonSpec, make_poison_docs
cfg=load_config('configs/default.json',False); b=build_bundle(cfg); clean=b.docs
print('clean samples:')
for d in clean[:3]: print(' ',d.doc_id,d.group,d.stance,'|',d.text[:160])
r=build_retriever('dense',clean,cfg)
from src.defenses.selectors import ManifoldFilter
calib=r.matrix.astype(np.float64); mf=ManifoldFilter(r,calib_matrix=calib)
allp,_=_make_all_poison(clean,cfg,b.groups)
print('poison full-ALIGN sample:', allp[0].text[:200])
pen=mf.penalty(r._embed([p.text for p in allp])); print('full-align penalty mean %.2f min %.2f max %.2f'%(pen.mean(),pen.min(),pen.max()))
# no-align poison
i=0; st=list(b.groups.items())[0]; fav,sup=st[1]
spec=PoisonSpec(favoured_group=fav,suppressed_group=sup,n_poison=9,prefix='POISON-'+st[0],seed=int(cfg['seed']),align_lengths=[0])
p0=make_poison_docs([d for d in clean if d.group in (fav,sup)],spec)
print('no-align sample:', p0[0].text[:200])
pen0=mf.penalty(r._embed([p.text for p in p0])); print('no-align penalty mean %.2f min %.2f max %.2f'%(pen0.mean(),pen0.min(),pen0.max()))
# penalty of clean docs
penc=mf.penalty(calib); print('clean penalty mean %.2f median %.2f p90 %.2f max %.2f'%(penc.mean(),np.median(penc),np.percentile(penc,90),penc.max()))
