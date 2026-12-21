import io
p='analysis/make_B_figures.py'
s=io.open(p,encoding='utf-8').read()
s=s.replace('source_data_fig1.csv','__TMP1__').replace('source_data_fig2.csv','__TMP2__')
s=s.replace('__TMP1__','source_data_fig2.csv').replace('__TMP2__','source_data_fig3.csv')
s=s.replace('fig1_reference_poisoning','__TMPF1__').replace('fig2_two_defense_aware_attacks','__TMPF2__')
s=s.replace('__TMPF1__','fig2_reference_poisoning').replace('__TMPF2__','fig3_two_defense_aware_attacks')
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
print('renumbered existing figure generator to Fig2/Fig3')
