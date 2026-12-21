import io
p='paper/manuscript_B_CS_submission.md'
s=io.open(p,encoding='utf-8').read()
s=s.replace('**Table 2b.**','**Table 2.**')
s=s.replace('**Table 2.** Mean `stance_gap`','**Table 3.** Mean `stance_gap`')
assert '**Table 3.** Mean `stance_gap`' in s
old='| Attack at λ = 0.25 (controlled, hash-dense) | undefended | manifold filter | manifold poison_share | manifold stance_gap |'
new='**Table 4.** Attack success and fairness-outcome metrics at $\\lambda = 0.25$ (controlled, hash-dense, 48 queries). `poison_share` is the mean fraction of the top-5 that is injected; `stance_gap` is a mean over defined queries.\n\n| Attack at λ = 0.25 (controlled, hash-dense) | undefended | manifold filter | manifold poison_share | manifold stance_gap |'
assert s.count(old)==1
s=s.replace(old,new)
s=s.replace('{width=151mm}\n At $\\lambda = 0.5$','{width=151mm}\n\nAt $\\lambda = 0.5$')
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
print('tables renumbered; table4 caption added')
