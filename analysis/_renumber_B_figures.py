import io
p='analysis/make_B_figures.py'
s=io.open(p,encoding='utf-8').read()
# swap source data names so fig1 = reference poisoning, fig2 = two attacks
s=s.replace('source_data_fig1.csv','__TMP__').replace('source_data_fig2.csv','source_data_fig1.csv').replace('__TMP__','source_data_fig2.csv')
# rename files accordingly: fig1 = reference poisoning, fig2 = attack curves
s=s.replace('fig1_two_defense_aware_attacks','__TMP__').replace('fig2_reference_poisoning','fig1_reference_poisoning').replace('__TMP__','fig2_two_defense_aware_attacks')
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
print('names and source data mapping updated')
