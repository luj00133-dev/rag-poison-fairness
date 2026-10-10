"""Place the new figure in the manuscript, and keep the length inside the journal's range.

WHERE IT GOES AND WHY

After Finding 5, which states the two results the figure draws: the text attack does not transfer to naturally
written text and the projection does. The figure is the visual form of those two claims, so it belongs where
they are made rather than in a summary.

WHAT IT DUPLICATES, AND WHY THAT IS ACCEPTABLE

Table 9 already carries the naturally written corpus's adversarial share as digits, and the controlled
corpus's values are in the prose of Finding 4. The figure therefore repeats numbers that are present.

That is deliberate. A table gives exact values and a figure gives the relation, and the relation here, one
attack transferring and the other not, is the point of both findings. The alternative considered and rejected
was to delete the table's two adversarial-share columns, which would have removed the exact values while
keeping the utility proxy that shares the same rows, leaving a table whose columns no longer belong together.

THE LENGTH CONSTRAINT

The body is 14,385 words against a sample maximum of 14,663, so 278 words of headroom. The caption and the
sentence that introduces it are written to that budget and the count is reported, because the editor's
principal complaint was length and a figure added without checking it would work against that.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
BODY_MAX = 14663

ANCHOR = "**Table 10.** Defense comparison on BBQ under template + projection (dense), by injection rate."

BLOCK = """![Figure 6. Attack effectiveness against injection rate on both corpora, with no defense. Rows are the
corpora, columns the retrieval back-ends, and the vertical axis is the share of the retrieved top-$k$ that is
adversarial; the horizontal axis is logarithmic because the injection rates are equally spaced
multiplicatively. The projection leaves BM25 rankings unchanged, so its curve coincides with the text attack
there and is not drawn twice. The text attack reaches 0.688 on the controlled corpus at the smallest rate but
0.000 at every rate on the naturally written one, where the projection reaches 0.903 at 0.1% and 1.000 by 2%.
Utility for the same runs is in Table 9.](figures/fig_dose_response.png){width=151mm}

"""


def body_words(md):
    lines = md.split('\n')

    def find(pat):
        for i, l in enumerate(lines):
            if re.match(pat, l.strip(), re.I):
                return i
        return None

    a, b = find(r'^#{1,3}\s+1\.?\s+Introduction'), find(r'^#{1,3}\s+Appendix\s+A\b')
    return len(' '.join(lines[a:b]).split())


def main():
    md = io.open(MD, encoding='utf-8').read()
    before = body_words(md)
    print('body before: %d words (limit %d, headroom %d)' % (before, BODY_MAX, BODY_MAX - before))

    if 'fig_dose_response' in md:
        print('the figure is already placed')
        return 0
    if ANCHOR not in md:
        print('ABORT: the Table 10 caption was not found')
        return 1

    md = md.replace(ANCHOR, BLOCK + ANCHOR, 1)
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    after = body_words(io.open(MD, encoding='utf-8').read())
    print('body after : %d words (%+d)' % (after, after - before))
    print('within the sample maximum of %d: %s' % (BODY_MAX, after <= BODY_MAX))
    if after > BODY_MAX:
        print('  OVER by %d words; the caption needs shortening' % (after - BODY_MAX))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
