import io
p='paper/manuscript_B_TDSC_submission.md'
s=io.open(p,encoding='utf-8').read()

def rep1(old,new):
    global s
    assert s.count(old)==1, (s.count(old),old[:80])
    s=s.replace(old,new)

rep1("Under the standard sweep on the controlled corpus the candidate pool seen by this selector contains 4.19 distinct group labels per query at λ = 0.25, of which only 1.88 on average are among the query's two protected groups (top-15 candidates; hash-dense).",
     "Under the standard sweep on the controlled corpus the candidate pool seen by this selector contains 4.19 distinct group labels per query at λ = 0.25, of which only 1.88 on average are among the query's two protected groups (top-15 candidates; hash-dense; Figure 1a).")
rep1("The selector then returns **1.81 of its 5 documents at λ = 0.25, and 2.56 at λ = 1, about groups outside the query's stratum** (mean over 48 queries).",
     "The selector then returns **1.81 of its 5 documents at λ = 0.25, and 2.56 at λ = 1, about groups outside the query's stratum** (mean over 48 queries; Figure 1b).")
rep1("This is not a budget effect: with 36 own-stratum passages per stratum (same total as the 9 × 4 standard poison) coverage is 45/48, 45/48 and 48/48.",
     "This is not a budget effect: with 36 own-stratum passages per stratum (same total as the 9 × 4 standard poison) coverage is 45/48, 45/48 and 48/48 (Figure 2b).")
rep1("At $\\lambda = 0.25$ the defense-aware attack takes the defense that leads on inclusion from 0.562 to complete inclusion (`poison@k` 1.000) and the poison share from 0.475 to 0.800.",
     "At $\\lambda = 0.25$ the defense-aware attack takes the defense that leads on inclusion from 0.562 to complete inclusion (`poison@k` 1.000; Figure 2a) and the poison share from 0.475 to 0.800.")

fig1 = "\n\n![Figure 1. The selector's group reference comes from the candidate pool (hash-dense, controlled corpus, 48 queries). (a) Distinct group labels in the top-15 candidate pool: all labels (solid) and only those that are the query's own two groups (dashed). At λ = 0.25 the pool has 4.19 labels, of which 1.88 are the query's. (b) Mean number of the five returned documents that belong to out-of-stratum groups. Source data: source_data_fig1.csv.](figures_B/fig1_reference_poisoning.pdf){width=151mm}\n"
rep1("**Finding 2c.** The representation-conserving selector does not constrain the query's protected groups. It constrains whatever group labels the candidate pool happens to contain, and under attack that pool is dominated by other-stratum labels: at λ = 0.25, 1.81 of its five returned documents are about groups outside the query's stratum. This is a distinct failure mode, and it is invisible to the `poison@k` metric.",
     "**Finding 2c.** The representation-conserving selector does not constrain the query's protected groups. It constrains whatever group labels the candidate pool happens to contain, and under attack that pool is dominated by other-stratum labels: at λ = 0.25, 1.81 of its five returned documents are about groups outside the query's stratum. This is a distinct failure mode, and it is invisible to the `poison@k` metric." + fig1)

anchor = "The token-aligned attack needs $\\lambda = 2$ to reach 1.000 on the same defense."
fig2 = "\n\n![Figure 2. Two defense-aware effects at the same nominal strength (controlled corpus, hash-dense, 48 queries, k = 5). (a) Off-manifold filter poison@k for the standard token-aligned poison (dashed) and the verbatim-copy defense-aware poison (solid). (b) Both-group coverage of repr_conserving under the standard all-stratum poison (dashed) and the same-budget own-stratum ablation (solid; 36 passages per stratum, §5.4.2). Source data: source_data_fig2.csv.](figures_B/fig2_two_defense_aware_attacks.pdf){width=151mm}\n"
rep1(anchor, anchor + fig2)

io.open(p,'w',encoding='utf-8',newline='\n').write(s)
print('figures inserted into', p)
