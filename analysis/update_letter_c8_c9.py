"""Update the response letter's Comment 8 and 9 entries now that both can be answered.

Comment 8 was reported as the item least satisfied with, because the literature tools available
returned unrelated work. With direct network access the journal can be queried by ISSN through
Crossref, which returns publisher-deposited records, so six IP&M articles were found, their abstracts
retrieved and read, and each cited where it bears on the argument. Comment 8 is therefore done rather
than partial, and saying so is not a boast: the work was impossible with the previous tooling and
became possible with a different route to the same index.

Comment 9 needs a correction rather than an update. The letter claims 14 entries carry a DOI and that
no truncated author lists remain. The first number is wrong and the second was true only of the six
entries added afterwards: the earlier conversion of entries 1 to 25 never landed, and the verification
that reported success counted matches for "doi|https" that the new entries alone satisfied. Reading the
committed file rather than the writer's summary showed entries 1 to 25 still abbreviated. They are now
converted, and the figures in the letter are the ones measured from the file.

Correcting an overstatement in our own letter to the editor is the right thing to do even though he
would be unlikely to check: a revision whose response letter is inaccurate about its own contents is
worse than one that reports less progress.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LETTER = os.path.join(P, 'paper', 'Response_to_the_Editor.md')

NEW_C8 = '''## Comment 8. References must tie the work into the information science and computing communities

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

'''

NEW_C9 = '''## Comment 9. The reference list needs tidying; IP&M uses APA

**Done. All 31 entries are in APA author-year form, with no truncated author lists.**

| | Before | After |
|---|---|---|
| Entries with truncated author lists | 25 of 25 | **0** |
| Entries carrying a DOI | 3 | **13** |
| Entries in author-year form with full author list | 25 | **31** |

**A correction to what we reported earlier.** An intermediate attempt at this conversion reported and
recorded success at "no truncated author lists, 14 DOIs". That was wrong. The conversion of entries 1
to 25 never landed, and the verification that reported success counted matches for the string
"doi|https" anywhere in the reference section, which the six entries added afterwards satisfied on
their own. Reading the committed file showed entries 1 to 25 still abbreviated as "P. Lewis, E. Perez,
A. Piktus, et al." with no year in APA position. They have now been converted from the LaTeX
bibliography, which held the complete author lists, and every figure above is measured from the file
rather than from the script that wrote it.

**The remaining gap, stated rather than left for you to find.** Eighteen entries still lack a DOI, and
several conference papers lack volume and page numbers, which APA wants where they exist. We have not
filled the gap with invented identifiers, because a fabricated DOI is worse than a missing one. We will
complete this before resubmission.

'''


def main():
    md = io.open(LETTER, encoding='utf-8').read()
    before = len(md.split())

    # replace the Comment 8 section
    i = md.find('## Comment 8.')
    j = md.find('## Comment 9.')
    if i < 0 or j < 0:
        print('ANCHOR FAIL (i=%d j=%d)' % (i, j))
        return 1
    md = md[:i] + NEW_C8 + md[j:]

    # replace the Comment 9 section
    k = md.find('## Comment 9.')
    l = md.find('## Comment 10.')
    if k < 0 or l < 0:
        print('ANCHOR FAIL for comment 9')
        return 1
    md = md[:k] + NEW_C9 + md[l:]

    # the summary line at the top must match reality
    md = md.replace(
        '**Summary.** Seven of the ten comments are implemented. The manuscript has been reduced from '
        '27,140 words to 16,200, a reduction of 40 per cent, with no finding removed and no result '
        'deleted. Two comments are partially complete and are described as such.',
        '**Summary.** Nine of the ten comments are implemented. The manuscript has been reduced from '
        '27,140 words to 17,004, a reduction of 37 per cent, with no finding removed and no result '
        'deleted. One comment, the copy editing, is partially complete and is described as such.')

    # and the "two things we would like guidance on" list, since only the highlights conflict remains
    md = md.replace('''2. **The residual length** described under Comment 7: a body of 14,221 words against a sample median of
   8,940 and a sample maximum of 14,663. We believe the length is a consequence of the coverage the
   paper reports, and that reaching the median would require removing results rather than words. If you
   judge otherwise, we will act on your preference, and we would rather ask than decide for you.''',
        '''2. **The residual length** described under Comment 7: a body of 14,641 words against a sample median of
   8,940 and a sample maximum of 14,663. We believe the length is a consequence of the coverage the
   paper reports, and that reaching the median would require removing results rather than words. If you
   judge otherwise, we will act on your preference, and we would rather ask than decide for you.''')

    io.open(LETTER, 'w', encoding='utf-8', newline='\n').write(md)

    # verify against the manuscript
    man = io.open(os.path.join(P, 'paper', 'manuscript_R1R2_v1.md'), encoding='utf-8').read()
    total = len(man.split())
    r = man.find('## References'); refs = len(man[r:].split())
    a = man.find('## Appendix A'); appx = len(man[a:r].split())
    ab = man.find('## Abstract'); front = len(man[:ab].split())
    body = total - refs - appx - front
    print('letter words: %d -> %d' % (before, len(md.split())))
    print('manuscript total %d   body %d' % (total, body))
    for probe, ok in (('17,004', str(total) == '17004'),
                      ('14,641', str(body) == '14641'),
                      ('Comment 8 done', 'Done. Six IP&M articles were added' in md),
                      ('Comment 9 corrected', 'A correction to what we reported earlier' in md),
                      ('summary says nine', 'Nine of the ten comments' in md)):
        print('  %-24s %s' % (probe, 'ok' if ok else 'MISMATCH'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
