import io, re
p='paper/manuscript_R1R2_v1.md'
s=io.open(p,encoding='utf-8').read()
i=s.index('![Figure 5.')
j=s.index('{width=151mm}', i)+len('{width=151mm}')
block=s[i:j]
assert '\n' in block
joined=' '.join(x.strip() for x in block.split('\n'))
s=s[:i]+joined+s[j:]
io.open(p,'w',encoding='utf-8').write(s)
print('joined figure 5 caption:', len(block), '->', len(joined), 'chars')
