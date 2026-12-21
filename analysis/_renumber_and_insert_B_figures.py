import io
p='paper/manuscript_B_CS_submission.md'
s=io.open(p,encoding='utf-8').read()

# --- renumber existing Fig1 -> Fig2, Fig2 -> Fig3 in text and captions ------
for old,new in [('Figure 1a','@F2a@'),('Figure 1b','@F2b@'),('Figure 2a','@F3a@'),('Figure 2b','@F3b@')]:
    s=s.replace(old,new)
for new,old in [('@F2a@','Figure 2a'),('@F2b@','Figure 2b'),('@F3a@','Figure 3a'),('@F3b@','Figure 3b')]:
    s=s.replace(new,old)
assert '![Figure 1. The selector' in s and '![Figure 2. Two defense-aware' in s
s=s.replace('![Figure 1. The selector','![Figure 2. The selector')
s=s.replace('![Figure 2. Two defense-aware','![Figure 3. Two defense-aware')
s=s.replace('fig1_reference_poisoning.pdf','fig2_reference_poisoning.pdf')
s=s.replace('fig2_two_defense_aware_attacks.pdf','fig3_two_defense_aware_attacks.pdf')
s=s.replace('Source data: source_data_fig1.csv.','Source data: source_data_fig2.csv.')
s=s.replace('Source data: source_data_fig2.csv.](figures_B/fig3_two_defense_aware_attacks.pdf)','Source data: source_data_fig3.csv.](figures_B/fig3_two_defense_aware_attacks.pdf)')

# --- insert Figure 1 (stance-gap coverage) before Finding 2b ----------------
anchor1 = "**Finding 2b (fairness outcome).**"
assert s.count(anchor1)==1
call1 = "Figure 1 plots the coverage of this mean (a) and the mean stance gap on the defined subset (b).\n\n"
fig1 = ("![Figure 1. The stance_gap mean is taken over a shrinking subset (controlled corpus, hash-dense, 48 queries; standard token-aligned sweep). "
        "(a) Queries with a defined stance_gap, which requires both query groups to be present in the retrieved set. "
        "(b) Mean stance_gap on those defined queries. Coverage for repr_conserving falls from 24/48 at λ = 0 to 15/48, 9/48, 3/48 and 0/48 at λ = 0.25, 0.5, 1 and 2. "
        "Source data: source_data_fig1.csv.](figures_B/fig1_stance_gap_coverage.pdf){width=151mm}\n\n")
s=s.replace(anchor1, call1 + fig1 + anchor1,1)

# --- insert Figure 4 (cross-back-end summary) after the §5.5 scope paragraph
anchor4 = "---\n\n## 6. A Reporting Protocol"
assert s.count(anchor4)==1
text4 = ("Figure 4 puts the two defense-aware results in cross-back-end context. "
         "Panel (a) compares the manifold filter's poison@k at λ = 0.25 for the standard token-aligned poison and the verbatim-copy poison on all six back-ends. "
         "Panel (b) compares both-group coverage at λ = 0.25 under the standard all-stratum poison and the same-budget own-stratum ablation on hash-dense, Contriever and SPLADE-distil.\n\n")
fig4 = ("![Figure 4. Cross-back-end evidence at λ = 0.25. "
        "(a) Manifold filter poison@k for the standard token-aligned poison (grey) and the verbatim-copy defense-aware poison (blue) on six back-ends; "
        "the gain exists where the standard attack is not already saturated (hash-dense, Contriever, SPLADE-distil and SPLADE-large). "
        "(b) Both-group coverage of repr_conserving under the standard all-stratum poison (grey) and the same-budget own-stratum ablation (orange) on three back-ends. "
        "The reference-poisoning effect is back-end dependent. Source data: source_data_fig4.csv.](figures_B/fig4_cross_backend_summary.pdf){width=151mm}\n\n")
s=s.replace(anchor4, text4 + fig4 + anchor4,1)

io.open(p,'w',encoding='utf-8',newline='\n').write(s)
print('figures renumbered and inserted')
