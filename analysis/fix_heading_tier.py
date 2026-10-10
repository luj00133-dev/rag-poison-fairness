"""Remove the last fourth-tier heading, and make the pointer it introduced name its target.

TWO THINGS WRONG WITH THE BLOCK, FOUND BY CHECKING THE TEMPLATE

The IP&M template allows no more than three tiers of section headings. The manuscript had exactly one
fourth-tier heading, `#### 6.4.1 The evaluation protocol these results imply`, inside Section 6.4.

Reading the block showed why it should not be a heading at all. It is three sentences of pointer, not a
section: it says the protocol is stated "as a requirement" and that this is where the robustness-claim
conditions are given. But the protocol itself is Section 9.5, which carries all nine points, and this
block had been reduced to a summary when the propositions moved to Supplementary S20. A subsection
heading over three sentences of pointer is what breaks the three-tier rule, and converting it to a
bold lead-in removes the violation without losing the signposting.

The pointer is also made explicit. It referred to the protocol without naming where it is, in a
revision where the protocol moved twice.

Also checked and left alone: Section 7 and Section 8 are both one-paragraph pointers with no
subsections, so they are within the three-tier limit and need no change.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

OLD_HEADING = '#### 6.4.1 The evaluation protocol these results imply'

NEW = ('**The evaluation protocol these results imply.** Findings 12 and 13 are not sensitive to our '
       'particular attack. They follow from the attacker being informed, which is the standard against '
       'which robustness claims are judged in the adversarial literature [23, 24]. We therefore state '
       'the protocol as a requirement rather than a suggestion, and it is the second half of the '
       'measurement contribution this paper makes: §4.4 gives the conditions under which a *statistic* '
       'is blind, and **Section 9.5** gives the conditions under which a *robustness claim* is '
       'interpretable. Supplementary S20 derives why randomisation bounds variance rather than the '
       'expectation, and why a computable penalty is a constraint on the attacker rather than a '
       'barrier.')


def main():
    md = io.open(MD, encoding='utf-8').read()

    m = re.search(re.escape(OLD_HEADING) + r'\s*\n\s*\n(.+?)(?=\n## )', md, re.S)
    if not m:
        print('ABORT: the block was not found in the expected form')
        return 1
    old_block = m.group(0)
    md = md[:m.start()] + NEW + '\n\n' + md[m.end():]

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    check = io.open(MD, encoding='utf-8').read()
    print('block replaced: %d chars -> %d chars' % (len(old_block), len(NEW)))
    print()
    print('--- verified by reading the file ---')
    print('  fourth-tier headings remaining : %d'
          % len(re.findall(r'^#### ', check, re.M)))
    print('  third-tier headings            : %d'
          % len(re.findall(r'^### ', check, re.M)))
    print('  second-tier headings           : %d'
          % len(re.findall(r'^## ', check, re.M)))
    print('  pointer names Section 9.5      : %s' % ('**Section 9.5**' in check))
    print('  Supplementary S20 still cited  : %d' % check.count('Supplementary S20'))
    print('  words                          : %d' % len(check.split()))
    print()
    print('--- the replacement, as written ---')
    print(NEW[:260] + '...')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
