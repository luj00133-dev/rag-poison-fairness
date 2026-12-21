import io,re
p='paper/manuscript_B_TDSC_submission.md'
s=io.open(p,encoding='utf-8').read()
i=s.index('## Abstract')
j=s.index('**Keywords**')
new_abs = """## Abstract

Retrieval-augmented generation (RAG) systems can be attacked by injecting passages that skew the retrieved evidence about protected groups. Fairness defenses against such poisoning are usually evaluated against attackers who do not know the defense. We ask which of three representative defenses survive an attacker who knows the defense. On a controlled corpus and on BBQ, across six retrieval back-ends, a strength-swept embedding perturbation defeats off-manifold filtering, representation-conserving selection and multi-query consistency. We then build two defense-aware attacks.

First, off-manifold filtering scores its penalty on re-encoded text, not on the perturbed index vectors. A verbatim copy of a legitimate passage plus a small embedding shift raises `poison@k` on the filter from 0.562 to 1.000 at $\\lambda = 0.25$ on the controlled corpus; the standard attack needs $\\lambda = 2$. The gain replicates on Contriever and both SPLADE sizes, and is partial on BBQ.

Second, the representation-conserving selector derives its group reference from the candidate pool. At $\\lambda = 0.25$ that pool has 4.19 group labels per query, only 1.88 of them the query's two protected groups, and 1.81 of the five returned documents are about out-of-stratum groups. A same-budget own-stratum ablation on the hash-dense back-end raises both-group coverage from 15/48 to 45/48; the effect is back-end dependent.

Finally, `stance_gap` is undefined whenever a protected group is absent, and its mean is taken over a shrinking subset. We give a reporting protocol requiring the attack-success metric, the fairness outcome and its coverage.

"""
s=s[:i]+new_abs+s[j:]
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
a=s.split('## Abstract')[1].split('**Keywords**')[0]
print('abstract words:',len(a.split()), 'regex', len(re.findall(r'\b\w+\b',a)))
