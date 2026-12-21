import io
p='paper/manuscript_B_TDSC_submission.md'
s=io.open(p,encoding='utf-8').read()
pairs=[('Randomisation','Randomization'),('randomisation','randomization'),('randomised','randomized'),('randomising','randomizing'),('behaviour','behavior'),('characterised','characterized'),('constrained-optimisation','constrained-optimization'),('equalise','equalize'),('optimisation','optimization'),('optimise','optimize'),('optimises','optimizes'),('realisation','realization'),('realised','realized'),('defence','defense')]
for a,b in pairs: s=s.replace(a,b)
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
print('normalised')
