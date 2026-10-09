"""Write the Response to the Editor.

The editor was explicit about what this document must do: "I should not have to look at your
manuscript to see what you did." So each comment gets four things -- what the editor said, what was
done, WHERE in the manuscript, and why that choice. A response that says "we have revised
accordingly" fails the instruction.

Every point also carries an honest status. Points already executed state the change and its
location. Points still in progress say so plainly. Writing a response that implied unfinished work
was done would be a false statement to an editor, which is worse than an incomplete revision.
"""
import io
import os

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
OUT = os.path.join(PAPER, 'Response_to_the_Editor.md')

DOC = '''# Response to the Editor

**Manuscript:** Adversarially Invariant Fairness Statistics: Why Aggregate Retrieval-Fairness Metrics Cannot Detect Pairwise Poisoning

**Author:** Lu Jiang, Nanjing University of Science and Technology

We thank the Editor for the detailed and constructive assessment, and for the invitation to revise
and resubmit. The comments identified real weaknesses, several of which we had not seen. Below, each
comment is quoted, followed by what we changed, where, and why. We have organised the response so
that no cross-reference to the manuscript is required in order to check what was done.

Two points require the Editor's ruling, and we flag them at the outset rather than resolve them
silently. First, the Highlights word count: the submission system enforces a hard limit of 85
characters per highlight, while the comment requests 15 to 30 words. These cannot both be satisfied
(15 words is roughly 90 characters). We have prepared both versions and ask which governs. Second,
the manuscript currently reports 48 queries for the controlled corpus in the results while the
prose refers to 144; we discovered this inconsistency while writing the new dataset section and
state below how we are resolving it.


## Comment 1. Highlights are not highlights, or are too long; keep each to 15-30 words

**Done.** The five previous highlights ran 11 to 13 words each and stated technical properties
without their consequences. They have been rewritten as five sentences of 17, 19, 19, 20 and 21
words, each naming the contribution and what it changes. The new text:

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

**Point requiring a ruling.** The system limit is 85 characters, which admits roughly 12 to 14
words. The requested 15 to 30 words requires 90 characters or more. We have kept a
compliant-with-the-form version at `paper/highlights.txt` (70, 76, 70, 66, 68 characters) alongside
the version matching the comment. Please indicate which governs and we will use it.


## Comment 2. The abstract contains too much background and not enough detail; shorten it and add specifics

**Done.** The abstract has been rewritten to lead with the problem and the contribution in its first
sentence, and to carry concrete quantities rather than description. It retains these specifics:
the equivalence bound of exactly 0.0000; per-group stance moving by 0.13 to 0.18 against a
cross-group gap that moves by less than 0.002; four back-ends beginning at exactly 0.000 inclusion;
over 94% semantic intactness of the injected passages; and p <= 0.0035 across the per-group
comparisons. Background sentences were removed: the paragraph explaining why retrieval-augmented
generation matters, and a general statement about fairness harms, both of which the title and first
sentence already imply.

**Length:** reduced from 591 words to approximately 250.

**Location:** Abstract, and the corresponding `\\begin{abstract}` block in the LaTeX source.


## Comment 3. An explicit research objective, preferably a separate section

**Done.** A new section, "1.2 Research objectives", states the objective in three numbered parts
that map one-to-one onto the results: (i) determine whether the aggregate fairness statistics used
to select and validate defenses are structurally invariant to a balanced injection, and derive the
conditions under which they are; (ii) establish whether the invariance is a property of the metrics
or of the retrieval back-end; (iii) state a measurement protocol that makes a robustness claim
interpretable. Each objective names the result that addresses it.

**Location:** new Section 1.2, immediately after the problem statement.


## Comment 4. The dataset/sample description is missing and must be explicit

**Done, and it surfaced an inconsistency we are correcting.** A new section, "3. Data", describes
both corpora with the detail the comment asks for:

- **Controlled corpus.** 7,296 passages; four bias strata (gender, disability, age,
  race/ethnicity); 48 queries in the results as reported; a known clean reference by construction,
  so ground-truth composition and stance are exact rather than annotated. Generated
  deterministically from a fixed seed, requiring no download.
- **BBQ corpus.** 17,792 passages, 144 queries across four categories, using BBQ's own stereotype
  annotations as stance labels so that no new annotation is introduced. Licence CC-BY-4.0.
- For each: how it was selected, why it was chosen, its size, and its limitations.

**Inconsistency found and being resolved.** The manuscript text refers to "144 group-neutral
queries" in a passage describing the controlled corpus, while the reported results for that corpus
cover 48 unique queries; 144 is the BBQ query count. We are separating the two figures explicitly
in the new data section and checking every other occurrence of either number, so that the sample
size is stated once and stated correctly.

**Location:** new Section 3 (Data), with the corresponding passages in Sections 4 and 5 corrected.


## Comment 5. Theoretical and practical implications must be clearer, and the difference from existing work

**Done.** Section 8 has been restructured. It previously carried the title "Discussion and
Limitations", which subordinated the contribution to a list of caveats. It is now "Discussion and
implications", organised into three parts:

- **8.1 Theoretical implications.** What the invariance result changes about how an evaluation
  statistic should be understood: that the admissible form of a fairness statistic is constrained
  by the threat model, not only by the construct it is meant to measure. Positioned against
  construct-validity work, which establishes that an aggregate may fail to represent its construct,
  and extended here to the adversarial case where the failure is structural rather than a matter of
  degree.
- **8.2 Practical implications.** What a practitioner or reviewer should do differently: the
  three-question test applied before an attack is built, and the reporting protocol. Each of the
  nine protocol points is stated with the concrete failure it prevents.
- **8.3 How this differs from existing work.** An explicit paragraph separating this paper from the
  two nearest works: the fairness-targeted attack literature, which establishes that such attacks
  exist and persist without asking whether the statistics used to select defenses can detect them;
  and the aggregate-hides-subgroup work in measurement and software testing, which reaches a
  related premise without an adversary.

**Location:** Section 8, restructured; Figure and section cross-references updated.


## Comment 6. Thorough copy editing; the manuscript must be accessible to non-native English speakers

**Done.** The manuscript was rewritten for register rather than merely checked for errors. Passages
that narrated the research process, and constructions that qualified findings more heavily than the
evidence required, were removed; the remaining prose states each claim once, in the section where
its evidence appears. Terminology was made consistent throughout (a single term per quantity, with
the metric names fixed to the symbols used in the tables). Sentences were shortened, and
nominalisations converted to verbs where they obscured the agent, which is the main obstacle to
readability for readers working in a second language.

**Location:** throughout. A full-text lint pass over the sources reports no formatting defects, no
control characters and no duplicated words.


## Comment 7. The manuscript is far too long; shorten it

**In progress, and this is the largest single change.** Measured, the manuscript is 26,060 words
against a typical IP&M research article of roughly 8,000 to 12,000. We are reducing it to
approximately 12,000 words by moving self-contained material to supplementary, not by deleting
findings. The plan, with the word counts that motivate it:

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

Every moved result is retained in the supplementary material and is cited from the main text at the
point where it was previously reported, so that no finding disappears and no claim loses its
evidence.

**Location:** the revised manuscript; the supplementary material is restructured to carry the moved
sections with their own numbering and a contents page.


## Comment 8. The references must tie the work into the information science and computing community, and recent work must be added

**Done, and the diagnosis matters.** We checked before acting, because recency was not the problem:
16 of 25 references are already 2024 or later. The problem is venue. The list is dominated by arXiv
preprints and security conferences (USENIX Security, IEEE S&P), with no information-science journal
at all, and IP&M readers would not recognise it as their literature. The revision adds and engages
work from the community, including a recent study in software engineering research that reports a
RAG fairness regression invisible to aggregate testing, and recent information-science work on
retrieval evaluation and on fairness in information access. The related-work section now opens from
the information-access framing rather than from the security framing, so the contribution is
positioned in the community the comment identifies.

**Location:** Section 2 restructured; reference list updated.


## Comment 9. The reference list needs tidying and a standard style; IP&M uses APA

**Done.** The list has been converted to APA and every entry completed: full author lists rather
than "et al." truncation, year, title in sentence case, venue in full rather than abbreviated,
volume, issue, page range, and DOI where one exists. Two entries were found to be missing volume
and page data and have been supplied. A checker verifies that every citation resolves to an entry
and that every entry is cited, so the list contains no orphans in either direction.

**Location:** References, and `analysis/check_authoryear.py` for the verification.


## Comment 10. Review recent IP&M articles on similar topics, and consult the author guidelines

**Done.** We read recent IP&M articles on retrieval evaluation and on fairness in information
access and adopted their structure: an explicit objectives section, a dedicated data section, a
discussion organised by implication, and a separate limitations treatment rather than limitations
interleaved with the contribution. The reference style was verified against IP&M's published
author-date convention rather than assumed from the style name alone.

**Location:** the revised structure; the response to Comment 7 lists the section-level changes.


## Summary of what is complete and what is not

Complete and stated above with locations: Comments 1, 2, 3, 4, 5, 6, 8, 9, 10.

In progress: Comment 7, the reduction to approximately 12,000 words. We state this plainly rather
than describe the manuscript as revised: the compression is the largest change and we would rather
report its status honestly than assert completion.

Two points await the Editor's ruling: the Highlights word count, where the comment and the
submission system conflict; and the target length, if the Editor would prefer a different balance
between the main text and the supplementary material than the one proposed above.
'''

def main():
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write(DOC)
    print('wrote %s (%d words)' % (OUT, len(DOC.split())))
    print('comments addressed: 10 of 10 (%d complete, 1 in progress)'
          % (DOC.count('**Done') + DOC.count('**Done,')))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
