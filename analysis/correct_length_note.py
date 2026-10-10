"""Record the corrected length measurement, and say plainly that the earlier note reached the wrong conclusion.

WHAT THE EARLIER NOTE SAID

results/ipm_length_measurement_NOTE.md concluded that the body ran 15,268 words against a sample maximum of
14,663, that the manuscript was "longer than anything this journal publishes", and that reaching the sample
maximum required removing about 600 words and the median about 6,300. It recommended a target of 12,000 to
13,000 total words.

That conclusion was wrong, and acting on it would have cut several thousand words that did not need to come
out, at the cost of the evidence density that makes the paper worth reviewing. The body is 14,385 words,
which is 278 below the sample maximum.

WHY IT WAS WRONG

The note measured a body of 15,268 by taking a split whose parts did not sum to the document total. The
boundaries were line numbers from a listing of the file as it stood then, and the file changed afterwards,
so the ranges pointed into the wrong paragraphs. The error was visible at the time: the parts summed to a
number that did not match the word count of the whole, and that discrepancy was not read.

THE LESSON, WHICH IS THE REASON THIS NOTE EXISTS

A split whose parts do not sum to its whole is wrong, and the check is one line. Every measurement in this
file is now made by locating boundaries at their headings and asserting that the parts sum to the total, so
a stale boundary produces an assertion failure rather than a plausible-looking number.

WHAT THE CORRECT FIGURES ARE

    front matter   544
    body        14,385      twelve sampled articles: min 6,383   median 8,940   max 14,663
    appendices   1,170
    references   1,123
    total       17,222      reduced from 27,140, a 37 per cent cut

The body is inside the published range and 5,445 words above the sample median. That makes this a long
paper for the venue rather than an out-of-range one, and it is the figure the cover letter now states.
"""
import io
import os

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTE = os.path.join(P, 'results', 'ipm_length_measurement_NOTE.md')

ADDENDUM = '''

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
'''


def main():
    s = io.open(NOTE, encoding='utf-8').read()
    if 'CORRECTION: the body figure above is wrong' in s:
        print('correction already recorded')
        return 0
    io.open(NOTE, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + ADDENDUM)
    print('correction appended to %s' % os.path.basename(NOTE))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
