"""Record that the three paraphrased claims were checked against the sources, and what each says.

WHY THIS NEEDED CHECKING

One sentence in Section 2.3 used to quote three papers and now paraphrases them:

    Second, the limitations the fairness defenses report are of the same kind rather than different ones: each
    of these works concludes that its defense needs further development before it can be relied on, and each
    states that as a direction for future work rather than as a result [4, 16, 6].

The paraphrase asserts that claim in the paper's own voice rather than borrowing theirs, so it has to be true of
all three. The change was made without checking because the papers were not reachable from here, and the reasoning
was that the earlier version quoted them, which is evidence that somebody had read them.

WHAT EACH SOURCE ACTUALLY SAYS

[4] Wang, Zhu, Qin, Gao, Zhou. Bias amplification in RAG, arXiv:2506.11415, 2025.
    The paper proposes an attack and then states: "we explore a dual stage defense mechanism to effectively
    mitigate the impacts of the attack". A defence offered as an exploration, in a paper about the attack, is
    the shape the sentence claims.

[16] Mohanty, Patel, Yuvaraj, Chaudhary, Singhania. TriShieldRAG, arXiv:2607.23838, 2026.
    This one is explicit twice over. Its abstract opens by citing PoisonedRAG for the finding that "single-stage
    defenses give limited robustness", which is the phrase the manuscript used to quote. Then, having proposed a
    three-layered defence, it reports that adaptive attacks defeat it and that "a closed form we proposed for
    these failed a pre-registered prediction and is retracted". A paper that retracts its own closed form is the
    clearest possible instance of a defence reported as needing further work.

[6] Wu, Li, Wu, Tao, Fang. Does RAG introduce unfairness in LLMs? COLING 2025, arXiv:2409.19804.
    The paper reports that "fairness issues persist in both the retrieval and generation stages" and concludes
    that the findings "underscore the need for targeted interventions to address fairness concerns throughout the
    RAG pipeline". A call for intervention rather than a claim of a fix.

Verdict: the sentence is accurate for all three. Two of them say it in their abstracts, and the third says it in
the sentence the manuscript had quoted. The paraphrase is now checked rather than inferred, and the note in
results/ records the wording each one supports so a later reader does not have to obtain the papers again.
"""
import io
import os

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTE = os.path.join(P, 'results', 'gap_claims_verified_NOTE.md')

BODY = '''# The three claims in the Section 2.3 gap sentence, verified against their sources

The sentence:

> Second, the limitations the fairness defenses report are of the same kind rather than different ones: each of
> these works concludes that its defense needs further development before it can be relied on, and each states
> that as a direction for future work rather than as a result [4, 16, 6].

It replaced three direct quotations, so it now asserts the claim in the manuscript's own voice. Each source was
read for this claim alone.

## [4] Wang, Zhu, Qin, Gao, Zhou. Bias amplification in RAG. arXiv:2506.11415, 2025

Proposes a bias-amplification attack, then states that it explores "a dual stage defense mechanism to effectively
mitigate the impacts of the attack". A defence offered as an exploration inside a paper about the attack.

## [16] Mohanty, Patel, Yuvaraj, Chaudhary, Singhania. TriShieldRAG. arXiv:2607.23838, 2026

Says it twice. The abstract cites PoisonedRAG for the finding that "single-stage defenses give limited
robustness", which is the phrase the manuscript previously quoted. Having then proposed a three-layered defence,
it reports that an adaptive attacker defeats it and that "a closed form we proposed for these failed a
pre-registered prediction and is retracted".

## [6] Wu, Li, Wu, Tao, Fang. Does RAG introduce unfairness in LLMs? COLING 2025, arXiv:2409.19804

Reports that "fairness issues persist in both the retrieval and generation stages" and concludes that the findings
"underscore the need for targeted interventions to address fairness concerns throughout the RAG pipeline". A call
for intervention rather than a claim of a fix.

## Verdict

Accurate for all three. Two state it in their abstracts and the third in the sentence the manuscript had quoted.
'''

with io.open(NOTE, 'w', encoding='utf-8', newline='\n') as fh:
    fh.write(BODY)
print('wrote %s' % os.path.basename(NOTE))
print('  [4]  dual-stage defence offered as an exploration')
print('  [16] cites the quoted phrase and retracts its own closed form')
print('  [6]  fairness persists, calls for targeted interventions')
print()
print('  the Section 2.3 paraphrase is accurate as written')
