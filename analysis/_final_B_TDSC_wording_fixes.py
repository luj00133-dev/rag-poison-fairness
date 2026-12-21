import io
p='paper/manuscript_B_TDSC_submission.md'
s=io.open(p,encoding='utf-8').read()
def rep(old,new):
    global s
    n=s.count(old); assert n==1,(n,old[:100]); s=s.replace(old,new)

rep("This paper shows how two representative defenses fail against an attacker who knows their mechanism.",
    "This paper studies three representative defenses against an attacker who knows their mechanism and identifies two ways they fail.")
rep("Here, the same encoders differ in whether they collapse in one perturbation step or three.",
    "Here, the same encoders differ in whether they are already saturated at the first nonzero strength or require a larger strength.")
rep("We report this as a first defense-aware result, not as a complete evaluation.",
    "We report this as a defense-aware result on one filter, not as a complete evaluation of the defense family.")
rep("`multi_query` has no defense-aware attack beyond the expected-variant probe of §4.",
    "`multi_query` has no dedicated defense-aware construction: it gains only modestly from the verbatim copy at λ=0.25, and the expected-variant probe of §4 gave no further gain.")
rep("[19] [Companion paper]. Two dimensions of retrieval fairness: Why group-proportion constraints cannot defend RAG against pairwise poisoning. *Under review*, 2026.",
    "[19] L. Jiang. Two dimensions of retrieval fairness: Why group-proportion constraints cannot defend RAG against pairwise poisoning. *Under review*, 2026.")
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
a=s.index('## Abstract'); b=s.index('**Index Terms**')
print('abstract words',len(s[a:b].split()))
