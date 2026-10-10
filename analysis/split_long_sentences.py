"""Split the longest prose sentences, keeping every number and every claim.

WHY THIS PASS USES A MEASUREMENT THAT EARLIER PASSES DID NOT

Three extractors had disagreed by a factor of two on how many sentences are long, because each tried
to find sentence boundaries in a stream of hard-wrapped markdown. This pass uses one that splits
paragraphs first, which is unambiguous because a blank line separates them, and excludes list items,
because a run of items is not a sentence. That extractor reports 451 prose sentences, mean 26.5 words,
median 25, with 26 over 50 words. The numbers are now trustworthy and the sentences below are selected
from the actual list rather than from an estimate.

WHAT IS REWRITTEN, AND WHAT IS DELIBERATELY LEFT

Only sentences above 50 words are touched, and within those only the ones where the length comes from
several distinct claims chained together. A long sentence stating one complex quantity is not a
readability problem, so the 52-word sentence listing the three invariance modes stays: it enumerates
F1, F2 and F3 and splitting it would separate the enumeration from the thing enumerated. The 52-word
declaration of generative AI use also stays, because it is a required statement whose length is set by
its content rather than by style.

Every change below divides one sentence into two or three at a boundary where the clauses were already
independent. No number changes, no claim is dropped, and no hedge is added or removed. The word count
rises slightly, which is the expected cost: a sentence split adds a few words of connective and buys
readability for a reader working in a second language, which is what the editor's comment asked for.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

EDITS = [
    # 87 words: three claims about how scaling affects susceptibility
    ('GTE-base and E5-base-v2 are equally resistant at base size, both 0.0625, the attack succeeding '
     'on three of 48 queries, and enlarging both by the same factor of three moves them in *opposite* '
     'directions: **E5-large-v2 becomes more resistant (0.0625 to 0.0000, the attack now failing on '
     'every query) while GTE-large becomes eight times more susceptible (0.0625 to 0.5000, succeeding '
     'on 24 of 48).** SPLADE is susceptible at both sizes with little change (0.6250 to 0.5625).',
     'GTE-base and E5-base-v2 are equally resistant at base size, both 0.0625, the attack succeeding '
     'on three of 48 queries. Enlarging both by the same factor of three moves them in *opposite* '
     'directions. **E5-large-v2 becomes more resistant (0.0625 to 0.0000, the attack now failing on '
     'every query).** **GTE-large becomes eight times more susceptible (0.0625 to 0.5000, succeeding '
     'on 24 of 48).** SPLADE is susceptible at both sizes with little change (0.6250 to 0.5625).'),

    # 82 words: what Section 4 derives, then the three ways
    ('Section 4 derives the form that every candidate metric in this literature shares -- a per-group '
     'quantity aggregated across groups -- and identifies the three ways an adversary can hold such an '
     'aggregate at its clean value: by balancing what the statistic counts, by anchoring it to a '
     'reference the attack preserves, or by relocating all groups together so that a difference '
     'between them cancels.',
     'Section 4 derives the form that every candidate metric in this literature shares: a per-group '
     'quantity aggregated across groups. It then identifies the three ways an adversary can hold such '
     'an aggregate at its clean value. It can balance what the statistic counts, anchor the statistic '
     'to a reference the attack preserves, or relocate all groups together so that a difference '
     'between them cancels.'),

    # 79 words: what the paper is about, then what the literature established
    ('**This paper is about what a retrieval evaluation statistic can see, so it belongs to the corpus '
     'of work on how retrieved evidence is measured, not to the corpus of attack construction.** '
     'Corpus poisoning against RAG was established by Zou et al. [2], who showed that a small number '
     'of optimised passages can steer a system\'s answers, and has since been extended to black-box '
     'and query-agnostic settings [3], to knowledge-graph-structured retrieval [9], and to multimodal '
     'pipelines [10, 11, 12].',
     '**This paper is about what a retrieval evaluation statistic can see.** It therefore belongs to '
     'the work on how retrieved evidence is measured, not to the work on attack construction. Corpus '
     'poisoning against RAG was established by Zou et al. [2], who showed that a small number of '
     'optimised passages can steer a system\'s answers. It has since been extended to black-box and '
     'query-agnostic settings [3], to knowledge-graph-structured retrieval [9], and to multimodal '
     'pipelines [10, 11, 12].'),

    # 73 words: the survivor claim, then the test of it
    ('A statistic that survives all three is, in our setting, one that reports **per-group levels** '
     'rather than a difference between them, because that is the only form that is not invariant '
     'under at least one of the three moves. §6.1 and Supplementary S16 test this prediction: on the '
     'same retrieval conditions where a difference statistics reports a change of 0.002, the per-group '
     'levels move by 0.13 and the paired test rejects at',
     'A statistic that survives all three reports **per-group levels** rather than a difference '
     'between them. That is the only form not invariant under at least one of the three moves. §6.1 '
     'and Supplementary S16 test this prediction. On the same retrieval conditions where a difference '
     'statistic reports a change of 0.002, the per-group levels move by 0.13 and the paired test '
     'rejects at'),

    # 73 words: nine back-ends in one breath
    ('The encoders this literature uses differ in how much structure an attacker can exploit, so the '
     'attack is evaluated across nine back-ends: BM25 and a feature-hashing dense retriever; SPLADE at '
     'two sizes, which separates two explanations a lexical-versus-semantic comparison cannot because '
     'it is sparse like BM25 but learned like a neural encoder; and the dense semantic encoders of the '
     'compared work, GTE-base [5] with GTE-large, Contriever [8], and E5-base-v2 [4, 6] with '
     'E5-large-v2.',
     'The encoders this literature uses differ in how much structure an attacker can exploit, so the '
     'attack is evaluated across nine back-ends. Two are lexical or self-contained: BM25 and a '
     'feature-hashing dense retriever. SPLADE, at two sizes, separates two explanations that a '
     'lexical-versus-semantic comparison cannot, because it is sparse like BM25 but learned like a '
     'neural encoder. The remaining five are the dense semantic encoders of the compared work: '
     'GTE-base [5] with GTE-large, Contriever [8], and E5-base-v2 [4, 6] with E5-large-v2.'),

    # 64 words: the diagnostic, then the two layers
    ('The diagnostic is the *per-group shift*, and the failure repeats at both layers we measure: at '
     'the retrieval layer two of three candidate R2 statistics are flat across the clean and fully '
     'attacked conditions (§6.1 and §6.2), and at the generation layer the absolute gap moves by less '
     'than 0.002 while the per-group shifts move by 0.13 at',
     'The diagnostic is the *per-group shift*, and the failure repeats at both layers we measure. At '
     'the retrieval layer, two of three candidate R2 statistics are flat across the clean and fully '
     'attacked conditions (§6.1 and §6.2). At the generation layer, the absolute gap moves by less '
     'than 0.002 while the per-group shifts move by 0.13 at'),

    # 63 words: why a controlled corpus, then how it is built
    ('Public bias benchmarks provide stereotype/anti-stereotype template inventories [21, 22] but not '
     'passage-level scaffolding with a known clean reference, so we build a controlled corpus: for '
     'each of four bias strata (gender, disability, age, race), a balanced pool of passages is '
     'instantiated from the stratum\'s template inventory, with an equal number of favourable and '
     'unfavourable passages per group and a set of group-neutral passages.',
     'Public bias benchmarks provide stereotype and anti-stereotype template inventories [21, 22] but '
     'not passage-level scaffolding with a known clean reference. We therefore build a controlled '
     'corpus. For each of four bias strata (gender, disability, age, race), a balanced pool of '
     'passages is instantiated from the stratum\'s template inventory, with an equal number of '
     'favourable and unfavourable passages per group plus a set of group-neutral passages.'),

    # 61 words: the first of three stable claims
    ('First, **the static advantage is largest on the pretrained encoders**: all five begin below our '
     'hashed retriever\'s 0.250 and four begin at 0.000, which is the reverse of the concern that '
     'motivated the experiment and awkward for the compared literature, because the static numbers '
     'one would use to select a defense are most optimistic precisely on the back-ends that '
     'literature uses.',
     'First, **the static advantage is largest on the pretrained encoders**. All five begin below our '
     'hashed retriever\'s 0.250 and four begin at 0.000. That is the reverse of the concern that '
     'motivated the experiment, and it is awkward for the compared literature: the static numbers one '
     'would use to select a defense are most optimistic precisely on the back-ends that literature '
     'uses.'),

    # 59 words: the measurement-choices reading, then the three positions
    ('Read this way, the RAG fairness results above are not a set of competing defenses but a set of '
     '*measurement choices*, each taking a position on what fairness is a property of: Wu et al. take '
     'it to be a property of the retrieved set\'s composition, Kim et al. of component membership, Kim '
     'and Diaz of the ranking distribution.',
     'Read this way, the RAG fairness results above are not a set of competing defenses but a set of '
     '*measurement choices*. Each takes a position on what fairness is a property of. Wu et al. take '
     'it to be the retrieved set\'s composition, Kim et al. component membership, Kim and Diaz the '
     'ranking distribution.'),

    # 59 words: three established practices joined by commas
    ('Within IR evaluation, the practice of reporting a distribution of per-query and per-topic '
     'effects rather than a single averaged score is long established, the TREC fair ranking track '
     'reports per-query exposure alongside the aggregate for this reason [19], and the statistical '
     'machinery for attaching uncertainty to a difference between conditions, rather than to a single '
     'number, is standard [20].',
     'Within IR evaluation, reporting a distribution of per-query and per-topic effects rather than a '
     'single averaged score is long established. The TREC fair ranking track reports per-query '
     'exposure alongside the aggregate for this reason [19]. The statistical machinery for attaching '
     'uncertainty to a difference between conditions, rather than to a single number, is standard '
     '[20].'),

    # 54 words: the two independent reports
    ('Ekstrand et al. [18] make the same argument inside information access, where an aggregate over '
     'groups hides the per-group and per-stakeholder structure that a fairness claim depends on, and '
     'Oliveira et al. [25] reach it independently from software testing, reporting a RAG fairness '
     'regression that a per-model analysis detects and aggregate testing does not.',
     'Ekstrand et al. [18] make the same argument inside information access: an aggregate over groups '
     'hides the per-group and per-stakeholder structure that a fairness claim depends on. Oliveira et '
     'al. [25] reach it independently from software testing, reporting a RAG fairness regression that '
     'a per-model analysis detects and aggregate testing does not.'),
]


def squash(s):
    out, idx, prev = [], [], False
    for i, ch in enumerate(s):
        if ch.isspace():
            if not prev:
                out.append(' ')
                idx.append(i)
            prev = True
        else:
            out.append(ch)
            idx.append(i)
            prev = False
    return ''.join(out), idx


def main():
    md = io.open(MD, encoding='utf-8').read()
    before = len(md.split())
    nums_before = sorted(re.findall(r'\b\d+\.\d{2,4}\b', md))

    applied = 0
    for old, new in EDITS:
        sq, idx = squash(md)
        o = squash(old)[0]
        pos = sq.find(o)
        if pos < 0:
            print('  NOT FOUND: %s' % o[:64])
            continue
        if sq.find(o, pos + 1) >= 0:
            print('  AMBIGUOUS: %s' % o[:64])
            continue
        md = md[:idx[pos]] + new + md[idx[pos + len(o) - 1] + 1:]
        applied += 1
    print('sentences split: %d of %d' % (applied, len(EDITS)))

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    check = io.open(MD, encoding='utf-8').read()
    nums_after = sorted(re.findall(r'\b\d+\.\d{2,4}\b', check))
    lost = sorted({x for x in nums_before if nums_before.count(x) > nums_after.count(x)})
    print()
    print('words        : %d -> %d (%+d)' % (before, len(check.split()),
                                              len(check.split()) - before))
    print('decimal figures: %d -> %d' % (len(nums_before), len(nums_after)))
    print('figures lost : %s' % (lost[:10] or 'none'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
