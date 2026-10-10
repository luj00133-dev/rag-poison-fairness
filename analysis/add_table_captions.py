"""Give every table a caption, repair a corrupted row, and make the numbering contiguous.

WHAT THE STUDY OF PUBLISHED TABLES SHOWED

Eight recent IP&M articles were examined. Their convention is not what the template states, and not what
this manuscript was doing:

  * the label, "Table 1.", sits ABOVE the table and the caption text sits BELOW it. In the sampled
    articles 81 captions are followed by data and 6 by prose, so the label is above;
  * captions are short: median 14 words, longest 23;
  * tables carry horizontal rules and no vertical rules;
  * cell contents wrap rather than being abbreviated.

WHAT WAS WRONG WITH OURS

Seven of the fifteen tables had no caption at all, so a reader met a bare grid with no indication of
what it showed: the two corpus descriptions in Section 3, the failure-mode taxonomy, the metric
definitions, the injection-rate sweep, and the adaptive sweep. The numbered ones ran 1 to 7 with gaps,
so "Table 3" did not exist while "Table 4" did.

One row carried corrupted data: the clean baseline row of the rate sweep read

    | clean | 0 |, | — | 0.9326 | 0.5569 |

where two cells hold a stray comma and a dash instead of values. That is a placeholder that was never
filled, and it is the kind of thing a reviewer notices immediately because it is in the first table they
read after the results begin.

WHAT THIS DOES

Captions are added to all seven, and every table is renumbered in the order it appears, so the fifteen
run contiguously from 1 to 15. The numbering is done with placeholders, descending, because a direct
substitution re-matches its own output: renumbering 4 to 3 and then 3 to 2 would move the same table
twice.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

# the seven tables that had no caption, with the line their header sits on and the caption to add
NEW_CAPTIONS = {
    206: '**Table 1.** The controlled corpus. Group and stance labels are exact by construction, so a '
         'paired per-query comparison against the clean value is well defined.',
    237: '**Table 2.** The BBQ corpus, used as the naturally written replication. Stance labels come '
         'from the benchmark\'s own stereotype annotations.',
    327: '**Table 3.** The three failure modes and the form of statistic each one defeats. Every '
         'statistic in this literature has the shape of equation (2), so the mode follows from which '
         'part of it the attack leaves unchanged.',
    404: '**Table 4.** The statistics reported throughout. The two reference-based R2 variants are '
         'controls: they are included to document the failure mode rather than to support a claim.',
    560: '**Table 5.** Attack effectiveness and utility by injection rate on the naturally written '
         'corpus, with no defense. Both retrievers are shown to separate an attack that transfers '
         'from one that does not.',
    607: '**Table 6.** Which findings hold on both corpora and at every injection rate, and which are '
         'conditional. The conditional ones are reported with their conditions rather than dropped.',
    708: '**Table 7.** Adversarial inclusion under the adaptive attacker, by retrieval back-end. '
         '`usage` is the attacker\'s semantic fidelity, so 0.943 or above means the injected '
         'material is over 94 per cent intact.',
}

# The corrupted row of the rate sweep, and the values the source data actually holds.
#
# The row read "| clean | 0 |, | — | 0.9326 | 0.5569 |", with a stray comma and a dash where two
# values belong. Before writing anything, the values were read out of the released result file,
# results/S2_retrieval_bbq/aggregate.csv, for the clean run with no defense:
#
#     retriever=bm25   poison_in_topk=nan  in_pool_rate=0.9944  stance_gap=1.0000
#     retriever=dense  poison_in_topk=nan  in_pool_rate=0.5569  stance_gap=0.9326
#
# Both retrievers report nan for poison_in_topk, because no passages were injected and there is
# therefore nothing to count. That is the absence of a value, not a zero, so both cells take an em
# dash rather than a number. A first draft of this repair filled them with plausible figures from the
# attacked rows, which would have put invented numbers in a results table.
BROKEN_ROW = ('| clean | 0 |, | — | 0.9326 | 0.5569 |',
              '| clean | 0 | — | — | 0.9326 | 0.5569 |')


def main():
    md = io.open(MD, encoding='utf-8').read()
    lines = md.split('\n')

    # 1. insert the missing captions, working from the bottom so line numbers stay valid
    for ln in sorted(NEW_CAPTIONS, reverse=True):
        idx = ln - 1
        if lines[idx].strip().startswith('|') and (idx == 0 or not lines[idx - 1].strip().startswith('|')):
            lines.insert(idx, '')
            lines.insert(idx + 1, NEW_CAPTIONS[ln])
            lines.insert(idx + 2, '')
    md = '\n'.join(lines)

    # 2. repair the corrupted row
    if BROKEN_ROW[0] in md:
        md = md.replace(BROKEN_ROW[0], BROKEN_ROW[1], 1)
        print('repaired the corrupted clean-baseline row')
    else:
        print('WARNING: the corrupted row was not found in that form')

    # 3. renumber every caption in document order, through placeholders
    caps = list(re.finditer(r'\*\*Table\s+([A-Z]?\d+)\.\*\*', md))
    print('captions now present: %d' % len(caps))
    order = []
    for m in caps:
        order.append(m.group(1))
    for i, m in enumerate(reversed(caps), start=1):
        n = len(caps) - i + 1
        md = md[:m.start()] + ('**Table @@%d@@.**' % n) + md[m.end():]
    md = re.sub(r'@@(\d+)@@', r'\1', md)

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    check = io.open(MD, encoding='utf-8').read()
    nums = [int(x) for x in re.findall(r'\*\*Table\s+(\d+)\.\*\*', check)]
    print('caption numbers : %s' % nums)
    print('contiguous 1..n : %s' % (nums == list(range(1, len(nums) + 1))))
    print('word count      : %d' % len(check.split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
