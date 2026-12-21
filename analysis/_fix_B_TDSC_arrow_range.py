import io
p='paper/manuscript_B_TDSC_submission.md'
s=io.open(p,encoding='utf-8').read()
old="helps only at λ ≥ 1 (21→24, 6→18, 0→15)."
new="helps only at λ ≥ 1: coverage rises from 21 to 24 at λ=1, 6 to 18 at λ=2, and 0 to 15 at λ=4."
assert s.count(old)==1
s=s.replace(old,new)
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
print('patched arrow range prose')
