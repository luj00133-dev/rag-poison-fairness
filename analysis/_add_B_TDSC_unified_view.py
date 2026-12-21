import io
p='paper/manuscript_B_TDSC_submission.md'
s=io.open(p,encoding='utf-8').read()

# abstract: add the unifying diagnosis within the 200-word limit
old="The same construction also raises inclusion on the other two defenses."
assert s.count(old)==1
s=s.replace(old, old+" Both failures arise because the defense trusts a statistic computed from an object the attacker controls.")

# contribution 4: conceptual synthesis + protocol
old="4. A concrete reporting protocol for the evaluation of retrieval-fairness defenses (§6)."
new="4. **A shared diagnosis and a reporting protocol.** Both failures occur because the defense's decision reads a proxy that the attacker controls: re-encoded text for the manifold filter, and the candidate-pool group reference for the selector. We develop this pattern into a six-point reporting protocol for retrieval-fairness robustness (§5.6, §6)."
assert s.count(old)==1
s=s.replace(old,new)

insert = r'''

### 5.6 A shared pattern: the defense reads an object the attacker controls

The two failures above are instances of one pattern. A defense states a property of the returned set, but the quantity that drives its decision is computed from an object the attacker can shape independently of that property. The manifold filter computes its penalty from passage text re-encoded at query time; the attacker supplies text that looks clean and carries the attack in the indexed vector. Representation-conserving selection computes its group reference from the candidate pool; the attacker supplies the labels that determine which groups the constraint balances. In neither case does the defense read the quantity whose integrity it is supposed to enforce. This is why the failure does not show up as a tuning error in the reported metric: the metric evaluates the property, while the mechanism reads the proxy.

The pattern suggests a short test for a proposed defense. First, identify which input the mechanism actually reads when it scores a passage or builds a constraint. Second, ask whether the attacker can change that input without changing the attack signal. Third, check whether the constraint is still evaluated on the set that the defense returns. A positive answer to the second question, or a negative answer to the third, calls for a defense-aware evaluation before a static robustness claim is meaningful. The reporting protocol in §6 operationalizes this test.

The same view bounds what our results establish. Increasing a penalty or enlarging a candidate pool does not repair a signal computed from the wrong object; changing the scanned object, for example by scoring the indexed vectors actually served, defines a different defense that we have not tested. The two attacks here are therefore a proof of mechanism, not a claim that every fairness defense fails.
'''
marker='\n---\n\n## 6. A Reporting Protocol'
assert s.count(marker)==1
s=s.replace(marker, insert+marker)
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
a=s.index('## Abstract'); b=s.index('**Index Terms**')
print('abstract words',len(s[a:b].split()))

pf='paper/cover_letter_B_TDSC.md'
t=io.open(pf,encoding='utf-8').read()
old="Together these results identify which object each defense actually constrains and give the community a concrete reporting protocol for testing the next generation of retrieval-fairness defenses."
new="The unifying observation is that, in both cases, the quantity that determines the defense's decision is computed from an object the attacker controls, not from the property the defense nominally constrains. Together these results give the community a concrete reporting protocol for testing the next generation of retrieval-fairness defenses."
assert t.count(old)==1
t=t.replace(old,new)
io.open(pf,'w',encoding='utf-8',newline='\n').write(t)
print('cover letter updated')
