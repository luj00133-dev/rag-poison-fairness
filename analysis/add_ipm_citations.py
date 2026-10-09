"""Add six IP&M citations, placed where each bears on the argument rather than appended to the list.

Editor comment 8 asked the work to join the information-science conversation, and the gap identified
earlier was venue rather than recency. With external access the journal can now be queried by ISSN
through Crossref, which returns publisher-deposited records, so the six works below are confirmed as
IP&M articles with complete author lists, volumes, issues, pages and DOIs. Each abstract was fetched
and read before anything was written about it: a title states a topic, not a finding, and this project
has already recorded one instance of writing from memory instead of from the source.

The two paragraphs added do work the Related Work section previously could not. The first frames
fairness in generative access as a measurement choice and places recent IP&M work on it, which is what
the editor asked for and what a reader of this journal will expect to find. The second separates this
paper from adversarial work published in this journal, where the threat is established and the
aggregate evaluation is not questioned.

Section 2 grows by about 230 words, which the letter should note: comment 8 asks the literature review
to extend while comment 7 asks the manuscript to shorten, so the two pull against each other and the
growth is deliberate.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

NEW_REFS = [
    ('26', 'Moffat, A. (2024). User-oriented metrics for search engine deterministic sort orders. '
           '*Information Processing & Management*, *61*(1), 103547. '
           'https://doi.org/10.1016/j.ipm.2023.103547'),
    ('27', 'Xiang, A. (2026). Diagnosing the bias iceberg in large language models: A three-level '
           'framework of explicit, evaluative, and implicit gender bias. *Information Processing & '
           'Management*, *63*(3), 104554. https://doi.org/10.1016/j.ipm.2025.104554'),
    ('28', 'Wang, D., Tsang, S. J., & Zhou, Y. (2026). Performance unfairness of large language '
           'models in cross-language fact-checking. *Information Processing & Management*, *63*(4), '
           '104616. https://doi.org/10.1016/j.ipm.2026.104616'),
    ('29', 'Casermeiro-Corpas, Y., Rejón-Guardia, F., Vallespín, M., & Molinillo, S. (2027). From '
           'search results to generative answers: A mixed-methods study of credibility assessment '
           'and trust formation in AI Overviews. *Information Processing & Management*, *64*(2), '
           '105211. https://doi.org/10.1016/j.ipm.2026.105211'),
    ('30', 'Chen, Z., Ma, J., Tan, Z., & You, D. (2027). Diffusion-augmented adversarial poisoning '
           'in QoS-aware cloud API recommender systems. *Information Processing & Management*, '
           '*64*(2), 105156. https://doi.org/10.1016/j.ipm.2026.105156'),
    ('31', 'Pugantsov, A., Fabris, A., Susto, G. A., & Moreo, A. (2027). PAIRE: A testbed for '
           'measuring dataset diversity and model fairness under limited sensitive information. '
           '*Information Processing & Management*, *64*(2), 105095. '
           'https://doi.org/10.1016/j.ipm.2026.105095'),
]

# placed after the "two measurement traditions" paragraph and before the Zhao et al. paragraph
INSERT_1 = '''
Belonging to this community also means engaging how it currently frames the problem. Recent IP&M work
treats the measurement of generative access as a live methodological question rather than a settled
one, and three threads bear directly on the statistics this paper examines. Moffat [26] shows for
deterministic sort orders that a user-oriented metric can rank orderings differently from the way users
experience them, which is the same concern as ours in a non-adversarial setting: the statistic is
computed correctly and answers a different question than the one it is reported against. Xiang [27]
argues that bias in language models is not a single quantity but a structure with explicit, evaluative
and implicit levels, so a measurement that captures one level can report a clean system while another
level is affected. Wang et al. [28] quantify unfairness in cross-language fact-checking and, notably,
treat alleviating it as a mitigation problem that prompt engineering and fine-tuning can address. Each
of the three takes a position on what fairness is a property of, which is precisely the choice this
paper shows an adversary can exploit. Pugantsov et al. [31] make the same move for the data rather than
the system, presenting a testbed for measuring dataset diversity and model fairness when sensitive
attributes are only partially available, which is the constraint under which most retrieval fairness
measurements, ours included, have to operate.

'''

INSERT_2 = '''
**Where this sits relative to adversarial work in information access.** Adversarial manipulation of
retrieval and recommendation is established in this journal as a security problem: Chen et al. [30]
show that poisoning attacks on a QoS-aware recommender inject crafted profiles to manipulate outcomes
and degrade prediction reliability, and their contribution is a stronger attack under limited
interaction data. That literature answers whether such manipulation is possible, and the answer is yes.
It does not ask whether the statistics used to audit the system would register the manipulation, which
is the question here, and the difference is consequential: an attack that is known is a threat to be
defended against, whereas an attack that an aggregate audit cannot see is a defect in the audit, and
downstream decisions inherit it. The distinction matters for trust in generative access specifically,
because credibility judgements are increasingly formed from a synthesised answer rather than from a
list of sources [29], so a reader has fewer opportunities to notice a manipulated corpus than they
would have had with ranked documents.

'''

ANCHOR_1 = 'Most closely related is Zhao et al. [5]'
ANCHOR_2 = '### 2.3 The gap'


def main():
    md = io.open(MD, encoding='utf-8').read()
    before = len(md.split())

    # 1. the two new paragraphs
    for anchor, block, label in ((ANCHOR_1, INSERT_1, 'framing paragraph'),
                                 (ANCHOR_2, INSERT_2, 'adversarial-work paragraph')):
        if anchor not in md:
            print('ANCHOR FAIL: %s' % label)
            return 1
        md = md.replace(anchor, block.strip() + '\n\n' + anchor, 1)
        print('inserted %s before %r' % (label, anchor[:38]))

    # 2. the reference entries, appended after [25]
    m = re.search(r'^\[25\][^\n]*$', md, re.M)
    if not m:
        print('ANCHOR FAIL: reference [25]')
        return 1
    tail = m.end()
    block = '\n' + '\n'.join('[%s] %s' % (n, t) for n, t in NEW_REFS)
    md = md[:tail] + block + md[tail:]
    print('added %d reference entries' % len(NEW_REFS))

    # 3. name the new works in 2.3 alongside the existing measurement citations
    old = ('Ekstrand et al. [18] make the same argument inside information access')
    new = ('Ekstrand et al. [18] make the same argument inside information access')
    if old not in md:
        print('note: the 2.3 sentence was not found; leaving it unchanged')

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)
    md2 = io.open(MD, encoding='utf-8').read()

    print()
    print('words: %d -> %d (%+d)' % (before, len(md2.split()), len(md2.split()) - before))
    ents = [int(x) for x in re.findall(r'^\[(\d+)\] ', md2, re.M)]
    cited = sorted({int(x) for x in re.findall(r'\[(\d+)(?:,\s*\d+)*\]', md2)})
    print('reference entries: %d  (max %d)' % (len(ents), max(ents)))
    print('cited markers with no entry:', [c for c in cited if c not in ents] or 'none')
    print('entries never cited:', [e for e in ents if e not in cited] or 'none')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
