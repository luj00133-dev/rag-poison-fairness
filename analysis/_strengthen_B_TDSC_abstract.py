import io
p='paper/manuscript_B_TDSC_submission.md'
s=io.open(p,encoding='utf-8').read()
a=s.index('## Abstract'); b=s.index('**Index Terms**')
old=s[a:b]
# insert one sentence into the existing abstract without rewriting the rest
needle="the standard attack requires 2, and the gain replicates on several retrieval back-ends."
assert old.count(needle)==1
new=old.replace(needle, needle+" The same construction also raises inclusion on the other two defenses.")
s=s[:a]+new+s[b:]
needle2="The gain replicates on Contriever and both SPLADE sizes; GTE-base and E5-base-v2 are already saturated; on BBQ the attack beats the standard sweep but not the undefended baseline (§5.5)."
assert s.count(needle2)==1
s=s.replace(needle2, needle2+" The same verbatim copy also raises `poison@k` on multi-query consistency (0.958 → 1.000) and on `repr_conserving` (0.875 → 0.938) at λ = 0.25.")
needle3=r"it is not uniformly a gain in the stance-gap metric (0.583 against 1.000 at $\lambda = 0.25$, reversed at $\lambda = 0.5$)."
assert s.count(needle3)==1
s=s.replace(needle3, needle3+r" Beyond the filter, the same construction raises `poison@k` from 0.958 to 1.000 on multi-query consistency and from 0.875 to 0.938 on `repr_conserving` at $\lambda = 0.25$.")
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
a=s.index('## Abstract'); b=s.index('**Index Terms**')
print('abstract words',len(s[a:b].split()))
