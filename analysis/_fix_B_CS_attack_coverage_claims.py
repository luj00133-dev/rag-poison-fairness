import io
p='paper/manuscript_B_CS_submission.md'
s=io.open(p,encoding='utf-8').read()
def rep(old,new):
    global s
    n=s.count(old); assert n==1,(n,old[:100]); s=s.replace(old,new)

rep("The sweep above uses one attack direction and one perturbation measure; a defense-aware attacker is given only for the manifold filter and only in §5.5. We therefore propose a minimal protocol, which we suggest should be required for any claim of robustness for a retrieval-fairness defense:",
    "The sweep above uses one attack direction and one perturbation measure. We complement it with two defense-aware analyses: the verbatim-copy attack for the manifold filter (§5.5) and reference poisoning of `repr_conserving` (§5.4.2). We therefore propose a minimal protocol, which we suggest should be required for any claim of robustness for a retrieval-fairness defense:")
rep(r"1. **Attacker strength.** The sweep uses a single scalar perturbation direction derived from the mean query and varies $\lambda$; except for §5.5 it is not a defense-aware attacker.",
    r"1. **Attacker strength.** The sweep uses a single scalar perturbation direction derived from the mean query and varies $\lambda$; the sweep itself is not a defense-aware attacker. The defense-aware analyses are those of §5.4.2 and §5.5.")
rep(r"The defense-aware attack of §5.5 is measured for the manifold filter on both corpora and all six back-ends; it has no counterpart yet for the other two defenses.",
    r"The verbatim-copy attack of §5.5 is measured for the manifold filter on both corpora and all six back-ends. The reference-poisoning result of §5.4.2 concerns `repr_conserving` and was tested on three back-ends, with a clear effect only on hash-dense; `multi_query` has no defense-aware attack beyond the expected-variant probe of §4.")
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
print('fixed contradictions')
