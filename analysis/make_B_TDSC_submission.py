import io, re

src = 'paper/manuscript_B_adaptive_v1.md'
dst = 'paper/manuscript_B_TDSC_submission.md'
s = io.open(src, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (n, old[:80])
    s = s.replace(old, new)

# 1. remove the internal working-revision banner
s = re.sub(r'> \*\*Working revision, 2026-12-21\.\*\*.*?not a\n> submitted manuscript\.\n\n', '', s, flags=re.S)
assert 'Working revision' not in s

# 2. no "withdrawn" language in the abstract bullet
rep("5. **The manifold filter's penalty is not the attacker's constraint in the committed runs.** It is computed by re-encoding the retrieved text, so the embedding perturbation does not change it (penalty 10.67 at every $\\lambda$; had it been computed on the perturbed index vectors it would be 11.34 at $\\lambda = 0.25$, 17.10 at $\\lambda = 1$, 28.46 at $\\lambda = 2$). The $\\lambda$ curve rises because similarity grows past a fixed penalty. The earlier claim that the penalty function was an attack surface is withdrawn: it was not tested by these runs.",
    "5. **The manifold filter's penalty reads re-encoded text, not the perturbed index.** It is computed by re-encoding the retrieved text, so the embedding perturbation does not change it (penalty 10.67 at every $\\lambda$; on the perturbed index vectors it would be 11.34 at $\\lambda = 0.25$, 17.10 at $\\lambda = 1$, 28.46 at $\\lambda = 2$). The $\\lambda$ curve rises because similarity grows past a fixed penalty.")

# 3. §4: remove draft-history sentence
rep("Whether it does has to be established for the actual mechanism. The earlier draft asserted the stronger claim that a fixed-distribution defence is \"defeated in expectation by construction\" and wrote $0.729 \\to 1.000$ as its empirical confirmation; that claim is withdrawn. What the sweep shows is that the multi-query consistency mechanism used here does not stop this particular attacker.",
    "Whether it does has to be established for the actual mechanism. The measurement below shows that the multi-query consistency mechanism used here does not stop this attacker.")

# 4. §5.2: remove correction paragraph
s = re.sub(r'\*Correction\.\* The no-defense baseline is 0\.625.*?the factor is\.\n\n', '', s, flags=re.S)
assert '*Correction.*' not in s

# 5. §5.3 opening & consequences
rep("Off-manifold filtering's static `poison@k` advantage is real: it reduces `poison@k` from 0.625 to 0.250 at $\\lambda = 0$ on the controlled corpus. We initially read its collapse as an attacker trading perturbation strength against the defense's penalty. The committed implementation does not do that.",
    "Off-manifold filtering's static `poison@k` advantage is real: it reduces `poison@k` from 0.625 to 0.250 at $\\lambda = 0$ on the controlled corpus. What explains its collapse is not a trade-off against the penalty: the penalty does not depend on the perturbation at all.")
rep("Two consequences follow. First, the earlier \"the penalty function is an attack surface\" claim and the statement that publishing the scoring function hands the attacker a differentiable objective are withdrawn: they are not tested by these runs. Second, the filter's static advantage comes from the poison text rather than from the perturbation: the token-aligned poison lies far off the text manifold (penalty 10.67), and §5.5 shows that removing that text signature removes the advantage. A defence that scores the indexed vectors is a different object and remains untested here.",
    "Two consequences follow. First, the filter's static advantage comes from the poison text rather than from the perturbation: the token-aligned poison lies far off the text manifold (penalty 10.67), and §5.5 shows that removing that text signature removes the advantage. Second, a defence that scores the indexed vectors is a different object; its behaviour under this attack is not tested here.")

# 6. §5.4b last sentence
rep(" The earlier claim that `repr_conserving` \"retains a measurable fairness benefit\" is withdrawn.", "")

# 7. conclusion: remove withdrawal sentence
rep(" We withdrew two earlier claims: that a public penalty function acts as the attacker's constraint (the committed filter scores re-encoded text, not the perturbed index vectors), and that fixed-distribution randomisation is defeated by construction.", "")

# 8. appendix: replace reproducibility-note paragraph
s = re.sub(r'One reproducibility note, because it affected an earlier version of this paper.*?before quoting a number\.\n', 'Re-running `configs/default.json` reproduces the committed `results/full/` adaptive cells exactly (18 of 18 bit-identical); we apply this check before quoting a number.\n', s, flags=re.S)

# 9. subsection numbering
s = s.replace('5.2b', '5.2.1').replace('5.4b', '5.4.1').replace('5.4c', '5.4.2')

# 10. target venue line is not part of a submission
s = s.replace("**Target venue**: IEEE Transactions on Dependable and Secure Computing (TDSC), primary; IEEE Transactions on Information Forensics and Security (TIFS), alternative.\n", "")

assert 'Working revision' not in s and 'withdraw' not in s and 'Correction.' not in s
io.open(dst, 'w', encoding='utf-8', newline='\n').write(s)
print('wrote', dst, len(s), 'chars')
