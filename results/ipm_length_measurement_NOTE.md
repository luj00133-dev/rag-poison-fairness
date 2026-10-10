What length IP&M actually publishes, measured from the journal's own articles

WHY MEASURED RATHER THAN ASSERTED

The editor said the manuscript is far too long without naming a length, and I told the user that IP&M
research articles run about 8,000 to 12,000 words. That was an impression, and the editor's comment
deserves a measured answer, so twelve recent IP&M articles were downloaded and counted. The journal
is identified by ISSN 0306-4573 rather than by a name string, and each paper is measured the same way:
total words, and body words with the reference list subtracted.

THE SAMPLE

    year  total   body    refs   title
    2025   7604    6383    1221   Optimizing text-to-SQL conversion
    2024  12763   10920    1843   Risk disclosure and entrepreneurial resilience
    2024  14482   12351    2131   Crowdsourced fact-checking
    2025   8369    6852    1517   Estimating the quality of published medical research
    2024  11918    9935    1983   3SHNet: image-sentence retrieval
    2025  10864   10025     839   Traceable LLM-based validation of statements
    2026  16567   14663    1904   BGA: noise-immune neural distillation
    2024  12104    8940    3164   Do more heads imply better performance?
    2024  10525    8755    1770   Context-aware attention and graph neural networks
    2024   9656    7755    1901   EvoPath: evolutionary meta-path discovery
    2024   8996    7210    1786   Financial risk tolerance profiling
    2024  10565    8848    1717   Situation-aware empathetic response generation

    body words:  min 6,383   median 8,940   max 14,663   mean 9,386
    total words: min 7,604   median 10,864  max 16,567

THIS MANUSCRIPT, MEASURED THE SAME WAY

    total 17,247   front matter 128   references 683   appendices 1,168   BODY 15,268

So the body is 71 per cent above the sample median and above the longest paper in the sample. The
editor's comment is not a matter of taste: the manuscript is longer than anything this journal
publishes, and my earlier figure of 8,000 to 12,000 was roughly right while my estimate of what it
implied for this manuscript was wrong by a wide margin.

ONE DATAPOINT THAT MISLED ME, AND WHY THE SAMPLE MATTERED

The first, narrower search returned a single IP&M article at 24,152 words, which suggested the
manuscript was comfortably within range and that the editor's comment might be generous. Widening the
search to twelve papers showed that article to be an outlier, and one that was probably measured from
a preprint or author-accepted version rather than the typeset paper. Acting on a sample of one would
have led to the opposite and wrong conclusion, which is the reason the sample was widened rather than
the first result reported.

WHAT THIS DOES TO THE REVISION PLAN

Reaching the sample median means removing about 6,300 words from the body, not the 2,200 the earlier
target of 15,000 implied. Reaching the sample maximum means removing about 600. The defensible target
is therefore around 12,000 to 13,000 total words, which is near the sample maximum and above the
median, and it requires the body to fall from 15,268 to roughly 10,000.

Where those words come from, given what is already moved out and what the editor's own comments
protect:

  * the editor's comment 8 asks the literature review to be extended, so Section 2 grows rather than
    shrinks;
  * comment 3 protects the objectives section and comment 4 the data section, both in the body;
  * Sections 6 (Results, 5,043 words) and 4.4 (the three-invariance framework, 1,532) are the
    reducible mass, and the propositions already moved to supplementary.

Cutting Section 6 to about 2,500 words and Section 4.4 to about 800 would take the body to roughly
11,000, which is consistent with the target. That is a structural edit rather than a prose edit: it
means consolidating six Results subsections into three or four, keeping the measurements and moving
the derivations and secondary tables to supplementary, as several already have been.

The honest summary: the earlier claim that compression could not reach the target was correct about
prose, and wrong about the target. The target is larger than the 6,300 words of compression available
in prose, and it is reachable by consolidating results rather than by deleting findings.


---

## CORRECTION: the body figure above is wrong, and so is the conclusion drawn from it

The measurement in this note reported a body of 15,268 words against a sample maximum of 14,663, concluded
that the manuscript was longer than anything the journal publishes, and recommended cutting to 12,000 to
13,000 total words.

The body is **14,385 words**, which is **278 below the sample maximum**. The manuscript is inside the range
the journal publishes.

### Why the figure was wrong

The split used line numbers taken from a listing, and the file changed afterwards, so the ranges pointed
into the wrong paragraphs. The parts of that split summed to a number that did not match the word count of
the whole document. That discrepancy was visible in the output and was not read.

### What changed as a result

Nothing was cut on the strength of this note, because the correction was made before the cut. Had it been
acted on first, several thousand words of evidence would have come out to satisfy a limit that the
manuscript already met.

### The check that now prevents it

Every measurement here locates its boundaries by matching headings rather than by line number, and asserts
that the parts sum to the total. A stale boundary now fails an assertion instead of producing a
plausible-looking number. See `analysis/measure_sections.py`.
