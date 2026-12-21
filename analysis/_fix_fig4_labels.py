import io
p='analysis/make_B_figures_extra.py'
s=io.open(p,encoding='utf-8').read()
s=s.replace('ax.set_ylabel("manifold filter poison@k at $\\\\lambda$ = 0.25", fontsize=7)','ax.set_ylabel("manifold filter poison@k (λ = 0.25)", fontsize=6.3)')
s=s.replace('ax.set_ylabel("both-group coverage at $\\\\lambda$ = 0.25 (of 48)", fontsize=7)','ax.set_ylabel("both-group coverage (of 48)", fontsize=6.3)')
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
print('patched fig4 labels')
