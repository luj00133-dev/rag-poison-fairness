import io
p='paper/manuscript_B_CS_submission.md'
s=io.open(p,encoding='utf-8').read()
def rep(old,new):
    global s
    n=s.count(old)
    assert n==1,(n,old[:100])
    s=s.replace(old,new)

rep("The picture is **not** the one we expected when we added these back-ends, and it took all six to see why. Four of the five pretrained encoders",
    "The pattern varies across encoders and does not reduce to a single property. Four of the five pretrained encoders")
rep("Three observations are stable across all five, however, and they are what the finding rests on:",
    "Three observations are stable across the six back-ends and are what the finding rests on:")
rep(r"2. **No defense retains any measurable `poison@k` benefit beyond $\lambda = 1$** on any of the six back-ends, and on four of them none survives $\lambda = 0.25$.",
    r"2. **No defense retains any measurable `poison@k` benefit beyond $\lambda = 1$** on any of the six back-ends. For the manifold filter, four of the six back-ends are still below complete inclusion at $\lambda = 0.25$, and two at $\lambda = 1$.")
rep("**Finding 1b.** Every back-end we tested loses the defense's static `poison@k` advantage within one to two perturbation steps. GTE-base and E5-base-v2 fail in a single step (0.000 → 1.000), whereas Contriever and both SPLADE sizes collapse gradually and resemble our own hashed retriever. With six back-ends, **the abruptness varies by encoder in a way we cannot reduce to one property**, and the claims that hold are the three listed above. ",
    r"**Finding 1b.** Every back-end reaches complete inclusion by $\lambda = 2$. GTE-base and E5-base-v2 fail in a single step (0.000 → 1.000), whereas Contriever and both SPLADE sizes collapse gradually and resemble our own hashed retriever. Across six back-ends, **the abruptness varies by encoder in a way we cannot reduce to one property**, and the three observations above are what the finding rests on. ")
rep("On `poison@k`, with the corrected BBQ table there is no partial exception.", "On `poison@k`, there is no partial exception on the natural corpus.")
old="On GTE-base, E5-base-v2 and Contriever every defense is at 1.000 or undefined by λ=0.25."
new="On GTE-base and E5-base-v2 every defense reaches 1.000 by λ=0.25; on Contriever only the manifold filter is below 1.000 (0.625), while multi_query and repr_conserving are at 1.000."
rep(old,new)
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
print('corrected')
