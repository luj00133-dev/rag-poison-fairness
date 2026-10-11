"""Paraphrase the last standing quotation in Section 2, and keep the attribution exact.

WHAT REMAINS

The section now carries two quotations. One is the term "bias conflict", which is terminology a source coined and
is the case the guidance says quotations are for. The other is a sentence from Kim et al. [7]:

    Kim et al. [7] observe that "naively increasing fairness is not always the optimal solution", a conclusion
    we sharpen by identifying the *specific* reason: the fairness being increased is measured along the wrong
    axis.

WHY THIS ONE CAN BE PARAPHRASED WHERE THE OTHERS COULD NOT BE

The three quotations removed from Section 2.3 were the sources assessing their own fields, and what they said was
the whole point, so paraphrasing meant restating somebody's published conclusion in the paper's own voice. This one
is different in a way that makes the change safe: the sentence already hands the conclusion to Kim et al. and then
claims only the refinement. The attribution does the work, so the exact wording is not carrying any weight, and
the paraphrase states the observation while leaving the credit where it is.

The guidance is explicit that a survey does not allow for detailed quotation and that paraphrasing should
represent the source accurately in the writer's own words. This is the last quotation in the paper that is not a
coined term.

It is also the one place the editor's copy-editing comment bears directly: the sentence is written for a reader
who has to parse a nested quotation inside an argument. Removing the quotation makes the paragraph easier to read
without changing what it says.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

OLD = ('Kim et al. [7] observe that "naively increasing fairness is not always the optimal solution", a '
       'conclusion we sharpen by identifying the *specific* reason: the fairness being increased is '
       'measured along the wrong axis.')

NEW = ('Kim et al. [7] observe that increasing fairness naively is not always the best available choice, '
       'and we sharpen their conclusion by identifying the specific reason: the fairness being increased '
       'is measured along the wrong axis.')


def main():
    md = io.open(MD, encoding='utf-8').read()
    if OLD not in md:
        print('ABORT: the sentence was not found verbatim')
        i = md.find('Kim et al. [7]')
        print(repr(md[max(0, i - 60):i + 260]))
        return 1

    md = md.replace(OLD, NEW, 1)
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)
    print('the last substantive quotation is paraphrased')

    i = md.find('## 2. Related Work')
    j = md.find('## 3. Data')
    qs = re.findall(r'"[^"]{6,}"|“[^”]{6,}”', md[i:j])
    print()
    print('=== quotations remaining in Section 2: %d ===' % len(qs))
    for q in qs:
        print('  (%d chars) %s' % (len(q) - 2, q[:80]))
    print('  (a coined term is the case the guidance permits)')

    lines = md.split('\n')

    def find(pat):
        for k, l in enumerate(lines):
            if re.match(pat, l.strip(), re.I):
                return k
        return None

    a, b = find(r'^#{1,3}\s+1\.?\s+Introduction'), find(r'^#{1,3}\s+Appendix\s+A\b')
    print()
    print('  body: %d words (limit 14,663, headroom %d)'
          % (len(' '.join(lines[a:b]).split()), 14663 - len(' '.join(lines[a:b]).split())))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
