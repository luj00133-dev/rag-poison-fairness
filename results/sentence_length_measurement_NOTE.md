Sentence-length measurement: three tools, three answers, and what that means for the copy edit

WHY THIS NOTE EXISTS

The copy edit for editor comment 6 rests on a measurement: how many sentences are too long for readers
working in a second language. Three extractors were written for it and they disagree, so the numbers
already reported are unreliable and are retracted here rather than left standing.

WHAT THE THREE REPORTED

    tool                         sentences   mean   over 50   over 70
    find_long_sentences.py             538   27.4        37         7
    after the first edit pass          549   26.8        32         6
    extract_long_sentences.py          457   32.2        72        28

The first two are comparable to each other, since the second reused the first's method. The third
differs by a factor of two on the "over 70" count, which cannot be a real change in the manuscript:
the text did not change between runs.

WHY THEY DISAGREE

Both methods join wrapped markdown lines back into sentences, and both decide where a sentence ends by
looking for terminal punctuation. That fails in two opposite directions:

  * the first method closed a sentence only when a physical LINE ended in punctuation, so a paragraph
    whose sentences share a line counted as one unit. It reports paragraphs as sentences, which
    inflates the count of long ones.
  * the third method splits at any boundary followed by a capital, which correctly separates sentences
    but also separates numbered and bulleted list items, because "1. Does the injection balance ..."
    begins with a capital after a full stop. It reports list items as sentences, which inflates the
    count of short ones and merges runs of items into long ones.

So the first over-counts long sentences by treating paragraphs as sentences, and the third over-counts
by treating list runs as sentences. Neither is a usable figure, and the truth is between them.

WHAT IS SAFE TO SAY

Only this: the manuscript contains sentences long enough to burden a reader working in a second
language, and there are enough of them to be worth fixing. The specific counts are not reliable and
should not be quoted to the editor.

WHAT WAS ACTUALLY ACCOMPLISHED, AND IS NOT AFFECTED

Six sentences were rewritten in the previous pass. That work stands on its own: the sentences are
shorter and clearer than they were, and one of the six was a genuine defect rather than a style
matter, a numeric renumbering that had collapsed three distinct section references onto one number and
left two of three clauses wrong.

THE HONEST ASSESSMENT OF THIS SUB-TASK

Measuring sentence length in this manuscript requires a parser that understands markdown paragraph
structure, list syntax and mathematical notation. Three attempts is evidence that building one here is
a task in itself, and the effort spent on it has exceeded the effort spent on the prose it was meant
to guide. The copy edit is better served by reading the manuscript and rewriting what reads badly than
by another attempt at counting. If a number is wanted for the response letter, the defensible move is
to state what was improved qualitatively, or to measure with a tool designed for the purpose rather
than a regular expression over wrapped text.
