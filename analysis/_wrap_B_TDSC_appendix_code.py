import io
p='paper/manuscript_B_TDSC_submission.md'
s=io.open(p,encoding='utf-8').read()
blocks=[]

old1='''```bash
# controlled corpus, all defenses, adaptive sweep (~25 s, CPU)
python -m src.run_experiment --config configs/default.json

# natural corpus (BBQ) replication (~165 s, CPU)
python -m src.run_experiment --config configs/bbq.json

# adaptive results are written to results/<tag>/adaptive.csv
```'''
new1='''```bash
# controlled corpus, adaptive sweep (~25 s, CPU)
python -m src.run_experiment \\
    --config configs/default.json

# natural corpus (BBQ), replication (~165 s, CPU)
python -m src.run_experiment \\
    --config configs/bbq.json

# adaptive results: results/<tag>/adaptive.csv
```'''
old2='''```bash
python analysis/defense_aware_attack.py                 # hash-dense -> results/defense_aware
python analysis/defense_aware_attack.py --config configs/contriever_ad.json \\
    --std-adaptive results/contriever_ad/adaptive.csv \\
    --out results/defense_aware_contriever --label "controlled corpus, Contriever, k=5"
```'''
new2='''```bash
# hash-dense -> results/defense_aware
python analysis/defense_aware_attack.py

python analysis/defense_aware_attack.py \\
    --config configs/contriever_ad.json \\
    --std-adaptive results/contriever_ad/adaptive.csv \\
    --out results/defense_aware_contriever \\
    --label "controlled corpus, Contriever, k=5"
```'''
old3='''```bash
export HF_ENDPOINT=https://hf-mirror.com   # where huggingface.co is unreachable
python -m src.run_experiment --config configs/default.json --out results/repro_check
python -m src.run_experiment --config configs/align_gte_ad.json
python -m src.run_experiment --config configs/align_e5.json
python -m src.run_experiment --config configs/contriever_ad.json
python -m src.run_experiment --config configs/align_splade.json
python -m src.run_experiment --config configs/align_splade_large.json
```'''
new3='''```bash
export HF_ENDPOINT=https://hf-mirror.com
# where huggingface.co is unreachable

python -m src.run_experiment \\
    --config configs/default.json \\
    --out results/repro_check
python -m src.run_experiment \\
    --config configs/align_gte_ad.json
python -m src.run_experiment \\
    --config configs/align_e5.json
python -m src.run_experiment \\
    --config configs/contriever_ad.json
python -m src.run_experiment \\
    --config configs/align_splade.json
python -m src.run_experiment \\
    --config configs/align_splade_large.json
```'''
for old,new in [(old1,new1),(old2,new2),(old3,new3)]:
    assert s.count(old)==1,(s.count(old),old[:50])
    s=s.replace(old,new)
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
for i,l in enumerate(s.splitlines(),1):
    if l.strip() and not l.startswith('|') and len(l)>90: print('long',i,len(l),l[:100])
print('code blocks wrapped')
