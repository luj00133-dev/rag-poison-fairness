import io
p='analysis/make_B_figures_extra.py'
s=io.open(p,encoding='utf-8').read()
s=s.replace('fig.subplots_adjust(left=0.075, right=0.995, top=0.88, bottom=0.23, wspace=0.33)\n\nax = axes[0]\nax.plot(x, [cov["vanilla"]','fig.subplots_adjust(left=0.095, right=0.995, top=0.89, bottom=0.33, wspace=0.36)\n\nax = axes[0]\nax.plot(x, [cov["vanilla"]')
s=s.replace('ax.annotate("15/48", xy=(1, 15), xytext=(1.25, 4.5), fontsize=6, color=PURPLE)','ax.annotate("15/48", xy=(1, 15), xytext=(1.3, 4.0), fontsize=6, color=PURPLE)')
s=s.replace('ax.set_ylabel("queries with a defined stance_gap (of 48)", fontsize=7)','ax.set_ylabel("queries with defined stance_gap (of 48)", fontsize=6.5)')
s=s.replace('ax.legend(loc="lower left", fontsize=5.6, handlelength=1.6)','ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.30), ncol=2, fontsize=5.4, handlelength=1.5)')
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
print('patched fig1 layout')
