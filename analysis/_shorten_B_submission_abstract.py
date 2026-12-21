import io,re
p='paper/manuscript_B_TDSC_submission.md'
s=io.open(p,encoding='utf-8').read()

abstract = """## Abstract

Retrieval-augmented generation (RAG) systems can be attacked by injecting passages that skew the retrieved evidence about protected groups. Fairness defenses against such poisoning are usually evaluated against attackers who do not know the defense. We ask which of three representative defenses survive an attacker who knows the defense. On a controlled corpus and on BBQ, across six retrieval back-ends, a strength-swept embedding perturbation defeats all three: off-manifold filtering, representation-conserving selection, and multi-query consistency. We then build two defense-aware attacks.

First, off-manifold filtering scores its penalty on re-encoded text, not on the perturbed index vectors. Replacing the token-aligned poison by a verbatim copy of a legitimate passage plus a small embedding shift raises `poison@k` on the filter from 0.562 to 1.000 at $\\lambda = 0.25$ on the controlled corpus; the standard attack needs $\\lambda = 2$ to reach 1.000. The gain replicates on Contriever and both SPLADE sizes, and is partial on BBQ.

Second, the representation-conserving selector derives its group reference from the candidate pool. At $\\lambda = 0.25$ that pool has 4.19 group labels per query, only 1.88 of them the query's two protected groups, and 1.81 of the five returned documents are about out-of-stratum groups. On the hash-dense back-end a same-budget own-stratum ablation raises both-group coverage from 15/48 to 45/48; the effect is back-end dependent.

Finally, `stance_gap` is undefined whenever a protected group is absent, and its mean is taken over a shrinking subset (15/48 queries at $\\lambda = 0.25$ for `repr_conserving`). Missingness cannot be read as defense success. We give a reporting protocol requiring the attack-success metric, the fairness outcome, and its coverage.

**Keywords**: defense-aware attacks, retrieval-augmented generation, data poisoning, fairness defenses, robustness evaluation, threat modelling
"""

m=re.search(r'## Abstract\n.*?\n\n---\n\n## 1\. Introduction', s, re.S)
assert m
s = s[:m.start()] + abstract + '\n---\n\n## 1. Introduction' + s[m.end():]

old_intro = "We therefore evaluate three representative defenses from this family against an embedding-space poisoning attack whose strength is swept, on two corpora — a controlled corpus with an exact clean reference, and BBQ [11]. We report how their static comparison survives the sweep, then give a defense-aware attacker that targets the defense which leads on adversarial inclusion."
new_intro = "We evaluate three representative defenses from this family against an embedding-space poisoning attack whose strength is swept, on two corpora — a controlled corpus with an exact clean reference, and BBQ [11]. After the sweep, we give two defense-aware attacks: a verbatim-copy attack on the one defense that leads on adversarial inclusion, and a reference-poisoning attack that exploits how the composition-constrained selector derives its group reference from the candidate pool."
assert s.count(old_intro)==1
s=s.replace(old_intro,new_intro)
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
print('abstract replaced; new length', len(s))
