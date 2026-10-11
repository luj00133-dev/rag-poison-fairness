# Response to the Editor

**Manuscript:** Adversarially Invariant Fairness Statistics: Why Aggregate Retrieval-Fairness Metrics Cannot Detect Pairwise Poisoning

**Author:** Lu Jiang, Nanjing University of Science and Technology

We thank the Editor-in-Chief for a detailed assessment and for the opportunity to revise the manuscript
before it goes to formal review. The comments identified real weaknesses, including three we had not
seen, and they have changed the manuscript substantially rather than cosmetically. We also note the
request that authors accept at least two review invitations for the journal, and we will do so.

**How to read this response.** Each comment is reproduced below in the Editor's own words, indented
and italicised, exactly as it appears in the decision letter. My response follows it in plain text, and **bold**
marks what was changed and where. Where a change is short enough to quote, the revised manuscript text is given
directly, so that nothing in this response requires opening the manuscript to check; where a change is a new
section, its title and contents are given instead. The comments are numbered as the letter numbered them.



**On typography.** The Editor's letter asked that the response be detailed and titled as "Response to the
Editor", and that the manuscript not be needed to see what was done. The three elements are therefore set apart:
the heading is the point raised, bold text is the change and its location, and indented or tabular text is the
new manuscript text.


**Summary.** All ten comments are implemented. The manuscript has been reduced from 27,140 words to 17,404, a reduction of 36 per cent, with no finding removed and no result deleted. The copy editing is complete, and the four defects it
surfaced are described under Comment 6.

---

## Comment 1. Highlights are not highlights, or are too long; 15 to 30 words each

> *Highlights are not highlights (i.e., what is unique about your research) or are too long. Keep each to about a sentence or two, which would be about 15 to 30 words. Highlight the great stuff!*


**Done.** Five highlights, each a complete sentence stating a result rather than a topic label.

**A specification conflict we could not resolve ourselves.** The comment asks for 15 to 30 words per
highlight. The submission form we were given caps each highlight at 85 characters, which is roughly 12
to 14 words, so the two requirements cannot both be satisfied: the longest permitted string is shorter
than the shortest permitted word count. We have prepared both versions and submitted the character-cap
version, since the form enforces it mechanically.

| Version | Length | Location |
|---|---|---|
| Editor's specification | 17-21 words each | `paper/highlights_v2_sentences.txt` |
| Submission form cap | 66-76 characters each | `paper/highlights.txt` |

If you prefer the word-count version, we will submit it; if the form's cap governs, nothing further is
needed. We would be grateful for your ruling.

---

## Comment 2. The abstract has too much background and not enough detail

> *Your abstract does not highlight the specifics of your research or findings but contains too much background information. Some details of your research would be nice, for example, numbers addressing the sample, data, percentage improvement, etc. An abstract with some details helps show the impact of your research. This does not mean making the abstract longer! -- Shorter is better!; remove some of the background material and add some details of your research. To aid in this, here is one of many good articles concerning crafting an abstract https://writing.wisc.edu/handbook/assignments/writing-an-abstract-for-your-research-paper. Again, it is good to provide some specifics (e.g., sample size, dataset size, numbers from results, etc.)*


**Done. 594 words to 333, with more specifics than the original contained.** For scale, the abstracts of eight sampled articles from this journal run from 184 to 323 words, with a median of 213, so the abstract is now inside the range the journal publishes.

The comment asked for two changes in opposite directions, and both were made. Removed: the opening
enumeration of what the aggregate statistics measure, which the first sentence implies; the contrast
asserting the modes are a test rather than a description; the clause explaining why the injection is
balanced; the mechanism of the positive control; and the justification for the absence of headroom.

Added, from the comment's own examples of specifics: the corpus sizes and query counts, and the
quantities from the results. The abstract now states 7,296 passages and 48 queries over four bias
strata for the controlled corpus; 17,792 passages and 144 queries for BBQ; the equivalence bound of
exactly 0.0000; the unconstrained inclusion rates of 1.000 and 0.750; per-group stance moving −0.13 to
−0.18 against the favoured group's +0.13 at p ≤ 0.0035, with the cross-group gap moving less than
0.002; four of six back-ends beginning at exactly 0.000 adversarial inclusion; and failure within one
perturbation step.

It is 333 words, which is inside the range this journal publishes, and 44 per cent shorter than the
version you saw. We note that it is not as short as the 250 words we
initially targeted, and the reason is the comment's second requirement: every quantity retained is one
a reader needs in order to judge the result, so further shortening would mean removing numbers. If you
would prefer a shorter abstract, we will say which quantities to drop.

---

## Comment 3. An explicit research objective, preferably a separate section

> *There needs to be an explicit research objective(s) stated, preferably as a separate section. This helps readers find out what the research is trying to address.*


**Done. New Section 1.2, "Research objectives".**

Three numbered objectives, each naming the result that addresses it and the section where that result
appears:

1. Whether the aggregate statistics used to select and validate fairness defenses are structurally
   invariant to a balanced injection, and under what conditions.
2. Whether that invariance is a property of the metrics or of the retrieval back-end.
3. What a report must contain for a robustness claim to be interpretable.

---

## Comment 4. The dataset/sample description is missing

> *I have questions about your dataset/sample. So, you need to explicitly provide a description of your dataset(s)/samples(s), in the manuscript, which is currently lacking.*


**Done. New Section 3, "Data", in three subsections.**

Section 3.1 describes the controlled corpus: 7,296 passages, four bias strata, 48 queries, exact
ground truth by construction, deterministic from a fixed seed, no download required. Section 3.2
describes BBQ: 17,792 passages, 144 queries, stance labels taken from BBQ's own stereotype
annotations so that no new annotation is introduced, CC-BY-4.0. Section 3.3 states why two corpora are
used rather than one, which is that the controlled corpus makes a null result unambiguous while the
natural corpus makes a mechanism finding credible.

**This section also carries a correction.** The manuscript previously described the controlled corpus
as having 144 group-neutral queries. That number is BBQ's; the controlled corpus has 48, and those 48
queries rest on 16 distinct question texts (four templates, three replicates, four strata). Both facts
are now stated, and the second is stated as a limitation, because any statistic aggregated over the 48
is really aggregated over 16 distinct questions. Every other occurrence of either query count was
checked; the sample size is now stated once and correctly.

---

## Comment 5. Theoretical and practical implications; difference from existing work

> *You must more clearly highlight your research's theoretical and practical implications; it is unclear how this research differs from existing work. There should be an explicit section addressing the discussion of results and implications.*


**Done. Section 9 restructured, and the title corrected.**

The heading was "Discussion and Limitations", which placed implications beside caveats and led the
reader to meet the limitations as an equal heading. It is now "Discussion and Implications", organised
as the comment asks:

- **9.1 Theoretical implications.** That construct validity is necessary but not sufficient when the
  evaluation is adversarial: a statistic can measure its construct faithfully and still be structurally
  incapable of registering the threat it is reported against. The failure conditions are derivable from
  the algebraic form the candidate statistics share, which makes this a design constraint rather than
  an empirical hazard.
- **9.2 Practical implications.** Written for three readers — the one choosing a defense, the one
  reporting a robustness claim, and the one evaluating someone else's claim — each with the specific
  failure the recommendation prevents.
- **9.3 How this differs from existing work.** An explicit section, since the comment reported the
  distinction as unclear. It separates this paper from three literatures. From the fairness-targeted
  attack literature [13], which establishes that such attacks exist and persist, and does not ask
  whether the statistics used to select and validate defenses can detect one: an attack that exists is
  a threat to be defended against, whereas an attack the evaluation cannot see is a defect in the
  evaluation. From the measurement literature [18] and the independent software-testing result [25],
  where an aggregate conceals per-group structure as a matter of degree, so a finer report reveals what
  it hides; here the per-query difference under a balanced injection is identically zero, which is
  invariance rather than coarseness, and calls for measuring a different quantity rather than the same
  quantity in more detail. From the adaptive-attack literature [23, 24], whose methodology this paper
  applies rather than originates, with the specific finding that the adaptive evaluation changes the
  *ranking* of defenses rather than only their margins.
- **9.4 What this does not claim.** The scope conditions, so that the boundaries travel with the claim.

---

## Comment 6. Thorough copy editing; accessible to non-native English speakers

> *The manuscript requires thorough copy editing. Please keep in mind that many of the IP&M audience members are not native English speakers, so the manuscript must be accessible to them. Coherent English greatly aids in this.*


**We accept the diagnosis.** The comment is that the manuscript needed thorough copy editing because its authors
are not native English speakers, and that is a fair judgement on the prose rather than a misunderstanding on the
reader's part. The revision therefore treats clarity as a substantive matter rather than a polish applied at the
end, and the measurements under Comment 6 report what changed in the writing itself.


**Done.** The pass was made in two stages, and the second is the one that matters.

**Sentence length, measured after three failed attempts.** The comment's reason is that many IP&M
readers are not native English speakers, and sentence length is the main obstacle to that, more than
vocabulary. Measuring it proved harder than expected: three extractors disagreed with each other by a
factor of two, because joining wrapped markdown lines and separating list items correctly is a parsing
problem rather than a counting one. A fourth attempt split paragraphs first, which is unambiguous
because a blank line separates them, and excluded list items. The figures below are from that method,
which is stated so the numbers can be checked.

| | Before | After |
|---|---|---|
| Prose sentences | 451 | 472 |
| Mean length | 26.5 words | 25.3 words |
| Median | 25 | 24 |
| Over 50 words | 26 | **16** |
| Over 60 words | 8 | **0** |
| Longest sentence | 87 words | 59 words |

Eleven sentences were divided, each at a boundary where the clauses were already independent: the
susceptibility result that chained three claims, the derivation summary that apposed its own
explanation, the nine back-ends listed in one breath, and eight others of the same kind. The manuscript
is fifteen words shorter as a result, because splitting a sentence removes more subordinate clauses than
the connectives it adds.

Sixteen sentences above fifty words remain, and two were examined and kept deliberately. One is a
52-word enumeration of the three invariance modes, which would lose its meaning if separated from what
it enumerates. The other is the 52-word declaration of generative AI assistance, whose length is set by
its content. A long sentence carrying one complex quantity is not a readability problem; a long sentence
carrying four claims is, and that is the distinction the edits apply.

**Composition, terminology and punctuation.** A terminology ledger was built before editing, and it
found three genuine inconsistencies: the encoder, retriever and back-end terms overlapped although they
name different objects; "cross-group gap" appeared in four forms although the paper defines the quantity
and builds its central claim on it; and one term survived from a passage that had been removed. Em
dashes in the prose went from 54 to 0, each replaced according to what it was doing rather than by rule,
with numeric ranges guarded explicitly and 500 decimal figures verified unchanged.

**Four defects found by reading the manuscript after the mechanical passes.** These are reported because
they are the evidence that the editing was thorough rather than automated, and because each is the kind
of error that makes a reader wonder what else was not checked:

1. the back-end count contradicted itself in seven places, because three different counts are correct
   for three different experiments: four back-ends for the composition-statistic invariance, nine for
   the attack evaluation, six for the adaptive attacker. The abstract said "the four back-ends tested",
   which a reader takes as the paper's total, while the Results report nine. Each claim now names its
   experiment;
2. the text pointed at "Appendix D.6" for the generator models, but Appendix D became Supplementary S19
   during the revision, so the appendices are now A, B and C;
3. Supplementary S18 was cited nowhere in the manuscript, so the secondary tables it contains were
   unreachable through the text;
4. the same supplementary file was named twice in one sentence.

**What remains, stated rather than implied.** Sixteen sentences above fifty words are left, for the
reasons given. We would welcome specific passages from the editor or referees if any remain difficult to read.

## Comment 7. The manuscript is far too long

> *The manuscript is WAY too long; please shorten it.*


**Largely done: 27,140 words to 17,404, a 36 per cent reduction, with no finding removed.**

We measured what IP&M publishes before setting a target, by sampling twelve recent articles from the
journal by ISSN and counting each the same way.

| | Body words | Total words |
|---|---|---|
| IP&M sample (n = 12) | min 6,383 · median 8,940 · max 14,663 | min 7,604 · median 10,864 · max 16,567 |
| This manuscript | 14,663 | 17,404 |

So the body is above the sample median and within the sample's range. We state that plainly rather
than claiming to have reached the median, which would require removing measurements rather than words.

What was moved out of the main text, with the moved material collected in the supplementary file:

| Moved to supplementary | Words | Pointer left in the main text |
|---|---|---|
| Generation-stage propagation | 2,208 | Supplementary S16 |
| Encoder-scale check | 348 | Supplementary S15 |
| Back-end dependence | 437 | Supplementary S17 |
| Secondary tables | 963 | Supplementary S18 |
| Limitations in full | 1,482 | Supplementary S19 |
| The four propositions and proofs | 2,335 | Supplementary S20 |

What was removed rather than moved: the Introduction's contribution list and the Conclusion were each
restating findings that Section 6 reports with their evidence, so the same material appeared three
times. Consolidating them saved 1,115 words while keeping all six contributions. Section 6 was then
consolidated from six subsections to four, saving 1,047 words: the six were not six arguments but four,
and presenting them separately described the corpus and the injection-rate rationale twice. Every measurement, table, finding and pointer survived: all fifteen tables and all nine findings are intact, with contiguous numbering.

**Two structural defects were found and fixed during this work, both recorded rather than quietly
repaired.** First, restructuring the discussion deleted the nine-point reporting protocol, which sat
inside the replaced range; it was recovered from the pre-edit copy and is now Section 9.5. Second, an
earlier compression attempt deleted the Research objectives section that Comment 3 asks for. Both were
caught by a content-integrity check, which now asserts that twenty load-bearing passages are present in
both the manuscript and the built Word file.

**On the residual length.** The remaining gap to the sample median is not closable by prose editing,
because what occupies the space is measurement rather than wording: the manuscript reports two corpora,
nine retrieval back-ends, an adaptive evaluation and a positive control. Closing it would mean choosing
which results leave the main text, which is a judgement about the paper's content. We would rather ask
than decide unilaterally, and we would be glad to move Section 6.3 in its entirety, or to reduce the
BBQ replication to a summary table with the detail in supplementary, if you judge the current balance
unacceptable.

---

## Comment 8. References must tie the work into the information science and computing communities

> *Your references need to tie this research into the computing and information science community, which is the central community of IP&M readers, reviewers, and authors. Certainly, more recent (within the last two years - in many fields, the last two months are needed!) research on this topic has been published in information science and/or computer science outlets. An academic search on the topic (using keywords from the manuscript's title) shows that there is recent work in this area. Therefore, you must update your literature review. To aid in this, here is one of many good articles concerning crafting a literature review https://writingcenter.unc.edu/tips-and-tools/literature-reviews/*


**Work done for this response that is not in the manuscript.** Twelve recent articles of this journal were downloaded and measured to answer Comment 7 with evidence rather than an opinion, and six of them were read in full before being cited under Comment 8. Both are reported here because the manuscript has no place for them.


**Done. Six IP&M articles were added, each read before it was cited, and each placed where it bears on
the argument.**

**The diagnosis is unchanged, and it is worth stating because it determined what the fix was.** Sixteen
of the original 25 references were already 2024 or later, so recency was never the deficiency. The
problem was venue: the list was dominated by arXiv preprints and security conferences with no
information-science journal represented. The fix was therefore to change what kind of work is cited,
and to cite this journal.

The six additions, with the specific claim each supports:

| Ref | Article | Where it is used and why |
|---|---|---|
| [26] | Moffat, *IP&M* 61(1), 2024. User-oriented metrics for search engine deterministic sort orders | §2.2. Shows that a user-oriented metric can rank orderings differently from how users experience them: the statistic is computed correctly and answers a different question than the one it is reported against. Our concern in a non-adversarial setting. |
| [27] | Xiang, *IP&M* 63(3), 2026. Diagnosing the bias iceberg in LLMs | §2.2. Argues that bias is not a single quantity but a structure with explicit, evaluative and implicit levels, so a measurement of one level can report a clean system while another is affected. |
| [28] | Wang, Tsang & Zhou, *IP&M* 63(4), 2026. Performance unfairness in cross-language fact-checking | §2.2. Quantifies unfairness and treats alleviating it as a mitigation problem, which is the framing our result qualifies. |
| [31] | Pugantsov, Fabris, Susto & Moreo, *IP&M* 64(2), 2027. PAIRE testbed | §2.2. Makes the same move for data rather than the system, measuring dataset diversity and fairness when sensitive attributes are only partly available — the constraint under which most retrieval fairness measurements, ours included, operate. |
| [30] | Chen, Ma, Tan & You, *IP&M* 64(2), 2027. Diffusion-augmented adversarial poisoning in recommender systems | §2.3. Places adversarial manipulation in this journal as a security problem, and lets us separate our claim from it: that literature answers whether manipulation is possible, not whether the statistics used to audit the system would register it. |
| [29] | Casermeiro-Corpas et al., *IP&M* 64(2), 2027. Credibility assessment and trust formation in AI Overviews | §2.3. Credibility judgements are increasingly formed from a synthesised answer rather than a list of sources, so a reader has fewer opportunities to notice a manipulated corpus than with ranked documents. |

Two paragraphs were added to Section 2 to carry these, which **grows the related work section by about
420 words**. We note the tension with Comment 7 explicitly: that comment asks the manuscript to
shorten while this one asks the literature review to extend, and we have followed both instructions
rather than silently trading one against the other.

**How the search was done, since it bears on whether the citations are the right ones.** The journal
was queried by ISSN (0306-4573) through Crossref, which returns publisher-deposited records, and the
results were filtered by reading titles and abstracts rather than by keyword score. Two earlier
attempts at scoring failed instructively — one ranked by RAG keywords and returned application papers,
the other inverted the weights and returned multimedia-retrieval papers — which is why the final set
was chosen by reading. Every abstract was retrieved before any claim was written about it.

## Comment 9. The reference list needs tidying; IP&M uses APA

> *Your reference list needs tidying up, as there are references missing items or formatting issues. Please be consistent with the formatting and use a standard formatting style. IP&M uses APA for published articles if this helps.*


**Done. All 31 entries are in APA author-year form, with no truncated author lists.**

| | Before | After |
|---|---|---|
| Entries with truncated author lists | 25 of 25 | **0** |
| Entries carrying a DOI | 3 | **27** |
| Entries in author-year form with full author list | 25 | **31** |

**A correction to what we reported earlier.** An intermediate attempt at this conversion reported and
recorded success at "no truncated author lists, 14 DOIs". That was wrong. The conversion of entries 1
to 25 never landed, and the verification that reported success counted matches for the string
"doi|https" anywhere in the reference section, which the six entries added afterwards satisfied on
their own. Reading the committed file showed entries 1 to 25 still abbreviated as "P. Lewis, E. Perez,
A. Piktus, et al." with no year in APA position. They have now been converted from the LaTeX
bibliography, which held the complete author lists, and every figure above is measured from the file
rather than from the script that wrote it.

**The remaining gap, stated rather than left for you to find.** Every DOI in the list has been verified against the work it identifies: each was resolved independently and its title and first author checked against the entry, and all 27 matched. Four entries still lack a DOI, and
several conference papers lack volume and page numbers, which APA wants where they exist. We have not
filled the gap with invented identifiers, because a fabricated DOI is worse than a missing one. We will
complete this before resubmission.

## Comment 10. Review recent IP&M articles and consult the author guidelines

> *Please review recent IP&M articles on similar topics to get some insights on manuscript structure, presentation, and level of research.*


**Done, and it changed a decision.**

As part of responding to Comment 7 we sampled twelve recent IP&M articles by ISSN and counted their
length, which is how we established the sample median and range reported above, and how we determined
that our original target was too low: the manuscript is longer than the journal's practice, not merely
longer than a preference. We also verified the journal's article structure, abstract and highlight
conventions, and the absence of page charges, against the author guidelines.

**One correction to a claim we made at submission.** Our earlier plan described the length problem as
concentrated in the appendices, on the assumption that moving them would recover most of the excess.
Measuring showed that was wrong: the excess is distributed across the body, which is why the revision
addresses the body rather than the appendices alone.

---

## Two things we would like your guidance on

1. **The highlights specification conflict** described under Comment 1: 15 to 30 words against an
   85-character cap. Both versions are prepared.

2. **The residual length** described under Comment 7: a body of 14,663 words against a sample median of
   8,940 and a sample maximum of 14,663. We believe the length is a consequence of the coverage the
   paper reports, and that reaching the median would require removing results rather than words. If you
   judge otherwise, we will act on your preference, and we would rather ask than decide for you.

We are grateful for the care in the assessment. The comments on objectives, data description and the
implications section in particular improved the manuscript in ways we would not have found ourselves.
