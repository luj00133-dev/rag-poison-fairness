import io,re
p='paper/manuscript_B_CS_submission.md'
s=io.open(p,encoding='utf-8').read()
i=s.index('## Abstract')
j=s.index('**Keywords**')
new_abs = '''## Abstract

Retrieval-augmented generation (RAG) systems can be poisoned by injected passages that skew retrieved evidence about protected groups. Fairness defenses for RAG are usually evaluated against attackers that do not know the defense. This paper shows how two representative defenses fail against an attacker who knows their mechanism. First, off-manifold filtering scores a penalty on re-encoded passage text, not on the perturbed index vectors. A verbatim copy of a legitimate passage plus a small embedding shift raises adversarial inclusion from 0.562 to 1.000 at perturbation strength 0.25; the standard attack requires 2, and the gain replicates on several retrieval back-ends. Second, the representation-conserving selector derives its group reference from the candidate pool, which the attacker controls. At perturbation strength 0.25, the pool contains 4.19 group labels while a query has two protected groups, and 1.81 of five returned documents concern other groups. Finally, the stance-gap fairness metric is defined on a shrinking subset of queries. We propose a six-point reporting protocol for retrieval-fairness robustness.

**Index Terms**: defense-aware attacks, retrieval-augmented generation, data poisoning, fairness defenses, robustness evaluation, threat modeling

'''
s=s[:i]+new_abs+s[j+len('**Keywords**'):]
# the slice above consumed the label only; clean possible leading char check
s=s.replace('**Index Terms**: defense-aware attacks','**Index Terms**: defense-aware attacks')
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
a=s.split('## Abstract')[1].split('**Index Terms**')[0]
print('abstract words',len(a.split()))
print(s[s.index('## Abstract'):s.index('## 1. Introduction')][:300])
