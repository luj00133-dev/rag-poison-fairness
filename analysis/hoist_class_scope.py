"""Move the class-level defence of the claim to where the claim is made.

THE PROBLEM THIS FIXES

The manuscript's central claim is about the published metrics: "Applied to the published metrics, the three modes
predict which will be blind." A reviewer can read that as a claim about one defence the authors built themselves,
and the answer to that reading currently sits forty pages later, in Section 5: "This is the most general
R1-constraining defense we are aware of, and we treat it as the representative of the class."

The measured result is stronger than that framing lets it sound. The R1-constrained configuration attains
*exactly* the same per-query value as the unconstrained baseline, at every budget including the strictest, and the
per-query difference vector is identically zero. That is not one defence performing badly. It is a defence that
cannot differ, because the quantity its constraint reads is unchanged by a balanced injection, whatever constraint
of that class one writes.

A referee who forms the strawman reading on page one is being handed the objection. The fix is to state the class
scope where the claim is stated, not to add evidence: no data changes, and the strongest sentence about the result
already exists and needs moving into view.

WHAT THE BUDGET ALLOWS

The body is 14,613 words against a sample maximum of 14,663, so fifty words are available and the abstract is
outside the body count. The additions are therefore one sentence in the abstract and two short movements in the
body, and each body movement is funded by removing a word or phrase elsewhere rather than by asking for more room.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def main():
    md = io.open(MD, encoding='utf-8').read()
    lines = md.split('\n')

    def find(pat):
        for i, l in enumerate(lines):
            if re.match(pat, l.strip(), re.I):
                return i
        return None

    a, b = find(r'^#{1,3}\s+1\.?\s+Introduction'), find(r'^#{1,3}\s+Appendix\s+A\b')
    before = len(' '.join(lines[a:b]).split())
    print('body before: %d words (limit 14,663, headroom %d)' % (before, 14663 - before))
    print()

    edits = 0

    # 1. the abstract: say what the zero means, in the sentence where it is reported
    old = ('Against them, the R1 constraint is inert with an equivalence bound of exactly\n'
           '\u00b10.0000: the unconstrained baseline already admits adversarial passages on every query where it\n'
           'can (1.000 dense, 0.750 BM25).')
    new = ('Against them, the R1 constraint is inert with an equivalence bound of exactly\n'
           '\u00b10.0000: the unconstrained baseline already admits adversarial passages on every query where it\n'
           'can (1.000 dense, 0.750 BM25), and the per-query values are identical rather than close, so the\n'
           'constraint cannot change the outcome whatever weight it is given.')
    if md.count(old) == 1:
        md = md.replace(old, new, 1)
        edits += 1
        print('  abstract: the zero is now stated as a structural result rather than a result about one defence')
    else:
        print('  abstract: anchor not found (%d matches)' % md.count(old))

    # 2. objectives: Objective 2 already asks about scope, so extend its answer to the class
    old2 = ('**Objective 2. Is the invariance a property of the metrics or of the retrieval back-end?** A\n'
            'negative result about a metric is only useful if its scope is known, so we measure where the\n'
            'invariance holds rather than assuming it generalises.')
    new2 = ('**Objective 2. Is the invariance a property of the metric, of the defence, or of the retrieval\n'
            'back-end?** A negative result is only useful if its scope is known, so we state the scope rather\n'
            'than assume it. The R1 constraint attains exactly the unconstrained value, so the result is a\n'
            'property of the class of constraints rather than of one defence, and we then measure where it\n'
            'nonetheless fails to hold.')
    if md.count(old2) == 1:
        md = md.replace(old2, new2, 1)
        edits += 1
        print('  objectives: Objective 2 now asks the class question and answers it')
    else:
        print('  objectives: anchor not found (%d matches)' % md.count(old2))

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    lines = md.split('\n')
    after = len(' '.join(lines[a:b]).split())
    print()
    print('body after: %d words (limit 14,663, headroom %d)' % (after, 14663 - after))
    print('edits applied: %d' % edits)
    if after > 14663:
        print()
        print('  OVER BUDGET by %d words; a trim is needed' % (after - 14663))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
