import io
p='paper/manuscript_B_TDSC_submission.md'
s=io.open(p,encoding='utf-8').read()
def rep(old,new):
    global s
    n=s.count(old); assert n==1,(n,old[:100]); s=s.replace(old,new)

# abstract/common-pattern wording
rep("The same construction also raises inclusion on the other two defenses. Both failures arise because the defense trusts a statistic computed from an object the attacker controls.",
    "The same construction also slightly raises inclusion on the other two defenses. A common pattern connects the two failures: each defense's decision rests on a statistic computed from an object the attacker can shape.")
rep("4. **A shared diagnosis and a reporting protocol.** Both failures occur because the defense's decision reads a proxy that the attacker controls: re-encoded text for the manifold filter, and the candidate-pool group reference for the selector.",
    "4. **A shared diagnosis and a reporting protocol.** In both cases the defense's decision reads a proxy that the attacker can shape: re-encoded text for the manifold filter, and the candidate-pool group reference for the selector.")

# Finding 1: BBQ residual at lambda=2
rep("Only off-manifold filtering has a static `poison@k` advantage, and it is gone by $\\lambda = 2$; `multi_query` is worse than no defense at $\\lambda = 0$ and `repr_conserving` equals it.",
    "Only off-manifold filtering has a static `poison@k` advantage; it is gone by $\\lambda = 2$ on the controlled corpus and by $\\lambda = 4$ on BBQ (0.993 remains at $\\lambda = 2$). At $\\lambda = 0$, `multi_query` is worse than no defense and `repr_conserving` equals it.")

# Section 5.4 summary sentence
rep("No configuration retains a measurable `poison@k` benefit beyond $\\lambda = 1$.",
    "Beyond $\\lambda = 1$ the only non-unit value is off-manifold filtering's 0.993 at $\\lambda = 2$ on BBQ (143/144 queries); at $\\lambda = 4$ every defense is at 1.000.")

# group absence count
rep("In the remaining queries the retrieved set contains only one of the query's two groups.",
    "In the remaining queries the retrieved set contains at most one of the query's two groups: at λ = 0.25, six contain none and 27 contain one.")

# imputation ranking
rep("The ranking then changes with λ and no defense has an advantage.",
    "The ranking then changes with λ: `multi_query` and `repr_conserving` tie at λ=0 (.688), `repr_conserving` is lowest at λ=0.25 (.812), and the manifold filter is lowest at λ=0.5 (.875) and λ=1 (.938); all are 1.000 at λ≥2. No single defense is best at every λ.")

# cross-defense gains: single-point caveat
rep("Beyond the filter, the same construction raises `poison@k` from 0.958 to 1.000 on multi-query consistency and from 0.875 to 0.938 on `repr_conserving` at $\\lambda = 0.25$.",
    "Beyond the filter, the same construction raises `poison@k` from 0.958 to 1.000 on multi-query consistency and from 0.875 to 0.938 on `repr_conserving` at $\\lambda = 0.25$. These two gains are small and measured only at that strength; the primary target of the construction is the manifold filter.")

# scope paragraph
rep("**Scope of this pilot.** One defense (off-manifold filtering). On the controlled corpus the attack produces a clean gain on hash-dense, Contriever, SPLADE-distil and SPLADE-large; GTE-base and E5-base-v2 are already saturated under the standard attack.",
    "**Scope of this pilot.** The construction was designed for one defense (off-manifold filtering); its transfer to the other two defenses is the small, single-strength gain reported above. On the controlled corpus the attack produces a clear gain on hash-dense, Contriever, SPLADE-distil and SPLADE-large; GTE-base and E5-base-v2 are already saturated under the standard attack.")

# companion title
rep("[19] L. Jiang. Two dimensions of retrieval fairness: Why group-proportion constraints cannot defend RAG against pairwise poisoning. *Under review*, 2026.",
    "[19] L. Jiang. Adversarially invariant fairness statistics: Why aggregate retrieval-fairness metrics cannot detect pairwise poisoning. *Under review*, 2026.")

io.open(p,'w',encoding='utf-8',newline='\n').write(s)
a=s.index('## Abstract'); b=s.index('**Index Terms**')
print('abstract words',len(s[a:b].split()))
