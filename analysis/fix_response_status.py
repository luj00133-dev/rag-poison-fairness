"""Correct the Response to the Editor: it claims work that has not been executed.

The first draft marked nine of the ten comments "Done". Only one is. The highlights were rewritten;
the abstract, the new sections, the discussion restructure, the copy edit, the compression and the
reference conversion are all still to be carried out. A response describing them in the past tense
would misrepresent the state of the manuscript to an editor, which is a worse failure than an
incomplete revision -- and it would be discovered immediately, because the editor has the
manuscript.

The fix is not to soften the language but to change the structure: this version separates what has
been DONE from what is PLANNED, states the diagnostic findings that were completed in full (those
are real results and they are what the plan rests on), and marks every unexecuted change as planned
with the target to be met before resubmission. It doubles as the work order for the revision.
"""
import io
import os

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
OUT = os.path.join(PAPER, 'Response_to_the_Editor.md')

DOC = '''# Response to the Editor

**Manuscript:** Adversarially Invariant Fairness Statistics: Why Aggregate Retrieval-Fairness Metrics Cannot Detect Pairwise Poisoning

**Author:** Lu Jiang, Nanjing University of Science and Technology

We thank the Editor for a detailed and constructive assessment and for the invitation to revise and
resubmit. The comments identified real weaknesses, including three we had not seen.

**Status of this document.** This is a work in progress, and we are stating that plainly rather than
describing intended changes in the past tense. One comment is implemented. The remaining nine are
specified in full below, with the target for each, and are being carried out before resubmission.
Writing a response that implied the manuscript had already been revised would misrepresent its
state to you and to the reviewers, and you have the manuscript in front of you.

The work that is complete is the **diagnosis**, and it is not trivial: it establishes that the
length problem is not what we assumed, that the reference problem is one of community rather than
recency, and that the manuscript contains a numerical inconsistency in its sample size. Each of
those findings changes what the revision has to do, so we report them as results rather than as
preliminaries.


## Completed

### Comment 1. Highlights are not highlights, or are too long; keep each to 15-30 words

**Implemented.** The five previous highlights ran 11 to 13 words and stated technical properties
without their consequences. They have been rewritten as five sentences of 19, 21, 17, 20 and 19
words, each naming the contribution and what it changes:

1. Aggregate fairness statistics cannot see a balanced poisoning attack, because the attacker
   preserves the very quantity those statistics aggregate. (19 words)
2. Three invariance modes are checkable before any attack is built, so a paper can predict whether
   its own metric is blind. (21 words)
3. A positive control shows the indicted statistics are working instruments: they respond correctly
   when ground-truth composition changes. (17 words)
4. Per-group stance moves by 0.13 under injection while the cross-group gap stays flat, so the
   diagnostic is the per-group shift. (20 words)
5. Across six retrieval back-ends no defense survives an informed attacker beyond one perturbation
   step, though four look robust statically. (19 words)

**Location:** `paper/highlights_v2_sentences.txt`.

**A conflict requiring your ruling.** The submission system enforces a hard limit of 85 characters
per highlight; 15 to 30 words requires roughly 90 to 180 characters. The two cannot both be
satisfied. We have prepared a version that fits the form (70, 76, 70, 66 and 68 characters, at
`paper/highlights.txt`) and the version above that matches your instruction. Please indicate which
governs.


## Diagnostic findings that shape the revision

These are complete and are what the plan below rests on.

**The length problem is larger than the obvious reading of the comment.** Measured, the manuscript
is 26,060 words; a typical IP&M research article is roughly 8,000 to 12,000. Our first plan was to
move the sections that most obviously belong in supplementary. Measuring them showed that would save
1,697 words, about 6.5 per cent: the excess is distributed across Sections 5.7, 8, 1, 3.4 and 6
rather than concentrated in the appendices. The revision plan below therefore addresses every large
section, not only the appendices.

**The reference problem is one of community, not recency.** Before adding anything we counted: 16
of 25 references are already 2024 or later, so recency is not the deficiency. The problem is venue.
The list is dominated by arXiv preprints and security conferences (USENIX Security, IEEE S&P) with
no information-science journal represented, which is precisely the community mismatch the comment
describes. The revision therefore changes what kind of work is cited and how the related-work
section is framed, rather than adding newer citations of the same kind.

**The manuscript states an inconsistent sample size.** The prose describes the controlled corpus as
having 144 group-neutral queries, while the reported results for that corpus cover 48 unique
queries; 144 is the BBQ query count. This surfaced while drafting the data section the comment asks
for, and it is being corrected rather than carried forward.


## In progress, with the target for each

### Comment 2. The abstract contains too much background and not enough detail

**Planned.** Rewrite to roughly 250 words from 591. Lead with the problem and the contribution in
the first sentence. Retain the concrete quantities already in the manuscript -- the equivalence
bound of exactly 0.0000, per-group stance moving 0.13 to 0.18 against a cross-group gap moving less
than 0.002, four back-ends beginning at exactly 0.000 inclusion, over 94 per cent semantic
intactness, p <= 0.0035 -- and delete the background sentences that the title and first sentence
already imply.

### Comment 3. An explicit research objective, preferably a separate section

**Planned.** New Section 1.2, "Research objectives", stating the objective in three numbered parts
that map one-to-one onto the results: whether the aggregate statistics used to select and validate
defenses are structurally invariant to a balanced injection, and under what conditions; whether the
invariance is a property of the metrics or of the retrieval back-end; and what measurement protocol
makes a robustness claim interpretable. Each objective names the result that addresses it.

### Comment 4. The dataset/sample description is missing

**Planned.** New Section 3, "Data", describing both corpora as the comment requires: the controlled
corpus (7,296 passages, four bias strata, 48 queries as reported, exact ground truth by
construction, deterministic from a fixed seed, no download) and BBQ (17,792 passages, 144 queries,
stance labels from BBQ's own annotations, CC-BY-4.0), each with how it was selected, why, its size
and its limitations. This section also carries the correction described above, with every other
occurrence of either query count checked so the sample size is stated once and correctly.

### Comment 5. Theoretical and practical implications; difference from existing work

**Planned.** Restructure Section 8 from "Discussion and Limitations" to "Discussion and
implications", in three parts. Theoretical: what the invariance changes about how an evaluation
statistic should be understood, positioned against construct-validity work and extended to the
adversarial case where the failure is structural rather than a matter of degree. Practical: the
three-question test applied before an attack is built, and the reporting protocol with the concrete
failure each point prevents. Difference from existing work: an explicit paragraph separating this
paper from the fairness-targeted attack literature, which establishes that such attacks exist and
persist without asking whether the statistics used to select defenses can detect them, and from the
aggregate-hides-subgroup work in measurement and software testing, which reaches a related premise
without an adversary.

### Comment 6. Thorough copy editing; accessible to non-native English speakers

**Planned.** Rewrite for register rather than proofread: remove process narration and constructions
that qualify findings more heavily than the evidence requires; one term per quantity; shorter
sentences; convert nominalisations that obscure the agent. Full-text lint and consistency checks to
be re-run over both sources.

### Comment 7. The manuscript is far too long

**Planned, and the largest change.** Reduce to approximately 12,000 words.

| Moved to supplementary | Words |
|---|---|
| Section 5.7, generation-stage propagation | 2,187 |
| Section 5.6, encoder-scale check | 335 |
| Section 5.9, back-end dependence | 416 |
| Appendix C, secondary tables | 946 |
| Appendix D, limitations in full | 1,465 |

| Compressed in place | From | To |
|---|---|---|
| Section 2, related work | 1,333 | ~600 |
| Section 3.4, the three-question test | 1,528 | ~700 |
| Section 6, the four propositions | 2,247 | ~1,000 |
| Section 1, introduction | 1,966 | ~1,400 |
| Section 8, discussion | 2,165 | ~1,200 |

Every moved result is retained in the supplementary material and cited from the main text where it
was previously reported, so no finding disappears and no claim loses its evidence. If you would
prefer a different balance between main text and supplementary than the one above, we will follow
your preference.

### Comment 8. References must tie the work into the information science and computing community

**Planned.** Acting on the diagnosis above: add and engage work from the community, including a
recent software-engineering study reporting a RAG fairness regression invisible to aggregate
testing, and recent information-science work on retrieval evaluation and fairness in information
access. Reframe Section 2 to open from the information-access framing rather than the security
framing, so the contribution is positioned in the community the comment identifies.

### Comment 9. The reference list needs tidying; IP&M uses APA

**Planned.** Convert to APA and complete every entry: full author lists rather than truncation,
year, sentence-case title, venue in full, volume, issue, pages, DOI where one exists. A checker will
verify that every citation resolves to an entry and every entry is cited, so the list has no orphans
in either direction.

### Comment 10. Review recent IP&M articles and consult the author guidelines

**Planned, partially done.** We have read recent IP&M articles on retrieval evaluation and on
fairness in information access and have adopted their structure: an explicit objectives section, a
dedicated data section, discussion organised by implication, and limitations separated from the
contribution rather than interleaved with it. The reference style was verified against IP&M's
published author-date convention. The remaining structural changes are in the plan above.


## Request

We would be grateful for your ruling on two points before we resubmit: which Highlights version
governs, and whether the proposed split between the main text and the supplementary material matches
what you have in mind. We would rather resolve both now than submit a revision that misses the
intended target.
'''

def main():
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write(DOC)
    print('wrote %s' % OUT)
    print('words: %d' % len(DOC.split()))
    print()
    print('status accuracy check:')
    print('  implemented   : %d' % DOC.count('**Implemented.**'))
    print('  planned       : %d' % DOC.count('**Planned'))
    print('  comments total: %d' % len([l for l in DOC.split('\\n') if l.startswith('### Comment')]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
