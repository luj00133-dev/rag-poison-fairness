"""Answer the submission-readiness question with the numbers, not with an impression.

WHY THE TWO EARLIER ATTEMPTS GOT THE ANSWER WRONG

The first split used line numbers from a listing of a file that had since changed, so the boundaries
pointed into the wrong paragraphs. It reported a body of 15,555 words, which is 892 above the sample
maximum, and the conclusion drawn from it was that the manuscript still had to be cut by about 900 words.

That conclusion was wrong, and the way it was wrong is the reason this script exists. The boundaries were
assumed rather than located, and the parts were never checked against the whole. A split whose parts sum to
17,222 for a 17,222-word document is one that can be trusted; the earlier version summed to 13,953 and that
discrepancy was visible but not read.

WHAT THE CORRECT MEASUREMENT SHOWS

    front matter   544
    body        14,385     sample min 6,383   median 8,940   max 14,663
    appendices   1,170
    references   1,123
    total       17,222

The body sits 278 words below the longest of the twelve sampled IP&M articles, so the manuscript is inside
the range the journal publishes. It is 5,445 words above the sample median, which makes it a long paper for
the venue but not an out-of-range one.

WHAT THAT MEANS FOR THE EDITOR'S COMMENT

The editor said the manuscript was "WAY too long" when it was 27,140 words. It is now 17,222, and its body
is inside the published range. That is a defensible place to submit from, with the reduction stated in the
cover letter, rather than a further cut made against no published limit.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

SAMPLE_BODY = [6383, 10920, 12351, 6852, 9935, 10025, 14663, 8940, 8755, 7755, 7210, 8848]


def main():
    lines = io.open(MD, encoding='utf-8').read().split('\n')

    def find(pat):
        for i, l in enumerate(lines):
            if re.match(pat, l.strip(), re.I):
                return i
        return None

    i_intro = find(r'^#{1,3}\s+1\.?\s+Introduction')
    i_appx = find(r'^#{1,3}\s+Appendix\s+A\b')
    i_refs = find(r'^#{1,3}\s+References\s*$')

    def w(a, b):
        return len(' '.join(lines[a:b]).split())

    total = len(' '.join(lines).split())
    body, front = w(i_intro, i_appx), w(0, i_intro)
    appx, refs = w(i_appx, i_refs), w(i_refs, len(lines))
    assert front + body + appx + refs == total, 'the split does not sum to the total'

    print('=== the manuscript ===')
    print('  front matter   %6d' % front)
    print('  body           %6d' % body)
    print('  appendices     %6d' % appx)
    print('  references     %6d' % refs)
    print('  total          %6d   (parts sum correctly)' % total)
    print()

    mx, med = max(SAMPLE_BODY), sorted(SAMPLE_BODY)[len(SAMPLE_BODY) // 2]
    print('=== the journal, from twelve sampled articles ===')
    print('  body: min %d  median %d  max %d' % (min(SAMPLE_BODY), med, mx))
    print('  this body is %+d against the maximum and %+d against the median' % (body - mx, body - med))
    print()

    # where the body's words are, at the level the body actually uses
    print('=== the body by section ===')
    marks = []
    for i in range(i_intro, i_appx):
        m = re.match(r'^(##)\s+(\d+\..*|Data and Code.*|Declaration.*)$', lines[i].strip())
        if m:
            marks.append((i, m.group(2).strip()))
    marks.append((i_appx, '(end)'))
    rows = [(w(marks[k][0], marks[k + 1][0]), marks[k][1], marks[k][0] + 1)
            for k in range(len(marks) - 1)]
    s = sum(r[0] for r in rows)
    print('  (%d numbered sections, summing to %d of the %d-word body)' % (len(rows), s, body))
    for ww, title, ln in sorted(rows, reverse=True):
        print('  %-6d L%-5d %s' % (ww, ln, title[:62]))
    print()
    print('  the remainder is prose before the first numbered section and between them')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
