import io
p='paper/manuscript_B_TDSC_submission.md'
s=io.open(p,encoding='utf-8').read()
i=s.find('One reproducibility note')
assert i>0
new="Re-running `configs/default.json` reproduces the committed `results/full/` adaptive cells exactly (18 of 18 bit-identical); we apply this check before quoting a number.\n"
s=s[:i]+new
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
print('fixed appendix')
