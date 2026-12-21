import io
p='analysis/make_B_figures_extra.py'
s=io.open(p,encoding='utf-8').read()
s=s.replace('ax.set_ylabel("queries with defined stance_gap (of 48)", fontsize=6.5)','ax.set_ylabel("queries with a defined gap (of 48)", fontsize=6.3)')
s=s.replace('ax.set_ylabel("mean stance_gap on defined queries", fontsize=7)','ax.set_ylabel("mean stance_gap on those queries", fontsize=6.3)')
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
