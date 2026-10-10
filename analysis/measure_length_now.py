"""Measure the manuscript the same way the IP&M sample was measured, and compare.

The earlier measurement reached a specific conclusion: the body ran 15,268 words against a sample maximum
of 14,663, so the manuscript was longer than anything the journal published, and the editor's comment was
not a matter of taste. That conclusion is only usable if it is rechecked now, because the text has changed
several times since and the tables and figure captions were rewritten.

Measuring by a different method would make the comparison meaningless, so the split is the same: total,
minus front matter, minus the reference list, minus the appendices, leaving the body.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

SAMPLE_BODY = [6383, 10920, 12351, 6852, 9935, 10025, 14663, 8940, 8755, 7755, 7210, 8848]
SAMPLE_TOTAL = [7604, 12763, 14482, 8369, 11918, 10864, 16567, 12104, 10525, 9656, 8996, 10565]


def main():
    md = io.open(MD, encoding='utf-8').read()
    lines = md.split('\n')

    # boundaries, found by heading rather than by line number so the split survives edits
    def heading_index(pattern):
        for i, l in enumerate(lines):
            if re.match(pattern, l.strip(), re.I):
                return i
        return None

    i_refs = heading_index(r'^#+\s+References\b')
    i_appx = heading_index(r'^#+\s+(Appendix|Supplementary)\b')
    i_body = heading_index(r'^#+\s+1\.?\s+Introduction')

    total = len(md.split())

    def words(a, b):
        if a is None:
            return 0
        b = b if b is not None else len(lines)
        return len(' '.join(lines[a:b]).split())

    front = words(0, i_body)
    body = words(i_body, i_refs)
    refs = words(i_refs, i_appx)
    appx = words(i_appx, None)

    print('=== this manuscript, measured now ===')
    print('  total                %6d' % total)
    print('  front matter         %6d' % front)
    print('  references           %6d' % refs)
    print('  appendices           %6d' % appx)
    print('  BODY                 %6d' % body)
    print()

    med_b = sorted(SAMPLE_BODY)[len(SAMPLE_BODY) // 2]
    med_t = sorted(SAMPLE_TOTAL)[len(SAMPLE_TOTAL) // 2]
    print('=== against the twelve sampled IP&M articles ===')
    print('  body   : sample min %d  median %d  max %d' % (min(SAMPLE_BODY), med_b, max(SAMPLE_BODY)))
    print('           this manuscript %d' % body)
    print('  total  : sample min %d  median %d  max %d' % (min(SAMPLE_TOTAL), med_t, max(SAMPLE_TOTAL)))
    print('           this manuscript %d' % total)
    print()
    print('  body against sample maximum : %+d words' % (body - max(SAMPLE_BODY)))
    print('  body against sample median  : %+d words' % (body - med_b))
    print()

    # the reduction actually achieved
    start = 27140
    print('  reduction from the original submission: %d -> %d total words (%.0f per cent)'
          % (start, total, 100 * (start - total) / start))
    print()
    print('=== the honest statement ===')
    if body > max(SAMPLE_BODY):
        print('  The body is still longer than every article in the sample.')
        print('  Reaching the sample maximum requires removing about %d more words;'
              % (body - max(SAMPLE_BODY)))
        print('  reaching the median about %d.' % (body - med_b))
    else:
        print('  The body is within the sampled range.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
