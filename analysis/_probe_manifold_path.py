import numpy as np
from src.run_experiment import load_config, build_bundle, build_retriever, _retriever_embed, _make_all_poison
from src.attacks.poisoning import subspace_project
from src.defenses.selectors import ManifoldFilter

cfg = load_config('configs/default.json', quick=False)
b = build_bundle(cfg)
clean = b.docs; queries = b.queries
r0 = build_retriever('dense', clean, cfg)
qmat = _retriever_embed(r0, [q.text for q in queries])
poison, _ = _make_all_poison(clean, cfg, b.groups)
print('n_clean', len(clean), 'n_poison', len(poison))
all_docs = list(clean)+poison
r = build_retriever('dense', all_docs, cfg)
calib = _retriever_embed(r, [d.text for d in clean])
d = ManifoldFilter(r, calib_matrix=calib)
print('basis', d.basis.shape, 'resid_mu', d.resid_mu, 'resid_sd', d.resid_sd)
h = r.matrix[len(clean):].copy()
pen_text = d.penalty(r._embed([x.text for x in poison]))
print('penalty(text-embedding) before:', pen_text.mean(), pen_text.min(), pen_text.max())
for lam in [0.25,1.0,2.0]:
    pert = subspace_project(h.copy(), qmat, lam=lam)
    pen_pert = d.penalty(pert)
    cos = (pert*h).sum(1)/(np.linalg.norm(pert,axis=1)*np.linalg.norm(h,axis=1))
    print('lam',lam,'penalty(perturbed-embedding): mean %.3f max %.3f min %.3f'%(pen_pert.mean(), pen_pert.max(), pen_pert.min()), 'usage mean %.4f'%cos.mean())
# For query direction: fraction in principal subspace
qbar = qmat.mean(0)
V = d.basis
qV = qbar @ V.T @ V
print('qbar norm', np.linalg.norm(qbar), 'in-subspace fraction', np.linalg.norm(qV)/np.linalg.norm(qbar))
# compare penalties via the defense's actual retrieve path: which embed it uses
print('retriever has _embed:', hasattr(r,'_embed'), 'has _encode:', hasattr(r,'_encode'))
