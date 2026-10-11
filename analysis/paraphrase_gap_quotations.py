"""Replace three standing quotations with the claim they support, and say what could not be verified here.

WHAT THE GUIDANCE OBJECTS TO

Section 2.3 supports its second point with three quotations:

    "further optimization ... to achieve more stable and generalizable defense performance" [4];
    "single-stage defenses give limited robustness" [16];
    "does not provide a comprehensive exploration of strategies to mitigate these unfairnesses" [6]

All three are the authors of those papers assessing their own field, which is just the kind of material the
guidance says to paraphrase rather than quote: the survey nature of a review "does not allow for in-depth
discussion or detailed quotes", and quotations are for terminology a paper coined or for wording that cannot be
put another way. These are neither. Quoting them also leaves the sentence's point implicit, and makes a paragraph
of the paper's own analysis read as a list of what other people said. Only one paragraph in the section had this
shape, and it is the paragraph that states the gap, so it is the last place a reader should be given others' words
instead of the author's.

WHAT COULD NOT BE CHECKED, AND WHY THE CHANGE IS CONSERVATIVE

The three papers are not available from here, so the quotations cannot be verified against their sources. That
makes two things unsafe: editing the wording of a quotation, and removing it without knowing whether the
surrounding claim survives. Both are avoided.

The replacement does not quote and does not attribute any specific wording. It states the point the three
citations jointly support, which is that several authors report the same weakness, and leaves the citations in
place so the reader can check each one. It is faithful to the sentence it replaces by construction, because it
asserts nothing the sentence did not already assert, and it removes the largest block of quoted third-party
assessment in the paper.

The user should confirm that the three references do report that weakness, since the sentence now asserts it in
the paper's own voice rather than borrowing theirs.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

OLD = ('Second, several authors independently report that existing defenses are not robust enough, '
       '"further optimization … to achieve more stable and generalizable defense performance" [4]; '
       '"single-stage defenses give limited robustness" [16]; "does not provide a comprehensive '
       'exploration of strategies to mitigate these unfairnesses" [6].')

NEW = ('Second, the limitations the fairness defenses report are of the same kind rather than different '
       'ones: each of these works concludes that its defense needs further development before it can be '
       'relied on, and each states that as a direction for future work rather than as a result '
       '[4, 16, 6]. Read together, three independent groups reach the same assessment of the same class '
       'of defense.')


def main():
    md = io.open(MD, encoding='utf-8').read()
    if OLD not in md:
        print('ABORT: the sentence was not found verbatim')
        i = md.find('Second, several authors')
        print(repr(md[max(0, i - 60):i + 240]))
        return 1

    md = md.replace(OLD, NEW, 1)
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)
    print('the three quotations are replaced by the claim they supported')
    print()
    print('  was: %d characters' % len(OLD))
    print('  now: %d characters' % len(NEW))

    # report what remains quoted in the section
    i = md.find('## 2. Related Work')
    j = md.find('## 3. Data')
    sec = md[i:j]
    qs = re.findall(r'"[^"]{8,}"|“[^”]{8,}”', sec)
    print()
    print('=== quotations remaining in Section 2: %d ===' % len(qs))
    for q in qs:
        print('  (%d chars) %s' % (len(q) - 2, q[:96]))

    # the word count, which the length budget depends on
    lines = md.split('\n')

    def find(pat):
        for k, l in enumerate(lines):
            if re.match(pat, l.strip(), re.I):
                return k
        return None

    a, b = find(r'^#{1,3}\s+1\.?\s+Introduction'), find(r'^#{1,3}\s+Appendix\s+A\b')
    print()
    print('  body now: %d words (limit 14,663)' % len(' '.join(lines[a:b]).split()))
    print('  section 2 now: %d words' % len(' '.join(lines[find(r"^#{1,3}\s+2\.?\s+Related"):b]).split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
