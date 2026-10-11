"""Show exactly how the abstract on the web page differs from the one in the uploaded manuscript.

WHY A WORD-LEVEL DIFF RATHER THAN A DESCRIPTION

The question is whether the abstract a reader sees on a web page is the abstract in the file that was uploaded.
"Close" is not an answer, because an abstract is the one part of a paper that is quoted, indexed and compared
verbatim, and a version that differs in a number or a protocol count is a different claim.

The paste is compared against the abstract as the submitted file holds it, so the output is evidence rather than
an opinion. No wording is evaluated here; the differences are listed.
"""
import difflib
import io
import os
import re
import sys

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

# the abstract as it appears on the page, pasted by the user
PAGE = """Fairness defenses for retrieval-augmented generation are selected, tuned and validated by aggregate
statistics of the retrieved set: the share of passages about each protected group, the deviation of a group's
stance from a corpus reference, or the exposure of items across requests. Because a defense is only as sensitive
as the statistic that selects it, an adversary who can make that statistic invariant defeats the defense selection
without touching the defense. We show that this is not a weakness of any particular metric but a structural
property of the class, and that it is checkable before any attack is built. Every statistic in this literature has
the form of a per-group quantity aggregated across groups, and an adversary can preserve that aggregate in exactly
three ways: by balancing the quantity it counts (F1), by anchoring it to a reference the attack leaves intact (F2),
or by moving all groups together so that a difference between them cancels (F3). The three modes are a falsifiable
test rather than a description: applied to the published metrics they predict which will be blind, and the
predictions hold.

The attack that realises them is pairwise poisoning, which injects matched passages drawn from the legitimate
template inventory - one favourable to a group, one unfavourable to another - so that the injection is balanced
across groups by construction and the stance of the evidence is skewed instead. We formalise representation as two
orthogonal dimensions, (R1) group composition and (R2) within-group stance, and measure both on a controlled corpus
and on a naturally written bias benchmark. A positive control in which the ground truth changes by a known amount
while corpus size is held fixed establishes that the indicted statistics are working instruments: they respond
monotonically and in the correct direction. Against those same instruments, the R1 constraint is inert with an
equivalence bound of exactly +-0.0000 - every constrained configuration reproduces the unconstrained inclusion rate
per query, because the unconstrained baseline already admits adversarial passages on every query where it can
(1.000 dense, 0.750 BM25), leaving no headroom for a reduction to appear. The signal lives in the per-group shifts
rather than in the gap between groups: injection moves the suppressed group's stance by -0.13 to -0.18 and the
favoured group's by +0.13, consistently across four generators spanning three model families at p <= 0.0035, while
the absolute cross-group gap moves by less than 0.002. A defense-aware attacker then inverts the static ranking of
defenses across six retrieval back-ends: the strongest defense's static advantage is largest on the pretrained
encoders the compared literature uses - four begin at exactly 0.000 inclusion - and no defense retains measurable
benefit beyond one perturbation step on any of them, while the injected passages stay over 94% semantically intact.

The consequence is a reporting requirement rather than another defense. We give a six-point protocol under which a
robustness claim is interpretable: per-group shifts rather than cross-group differences, adversarial inclusion as a
function of attacker strength rather than at a single operating point, the encoder reported as a factor,
equivalence bounds for null claims, and the threat model stated explicitly. The study covers binary group partitions
at the retrieval and generation layers across two corpora, and the invariance is conditional on the back-end: 8.1
states the retrievers and threat models in which the composition statistic stays flat, which is what a reader needs
in order to know whether a null aggregate is informative in their own setting."""


def words(text):
    text = re.sub(r'\$[^$]*\$', ' ', text)
    text = text.replace('\u2212', '-').replace('\u00b1', '+-').replace('\u2014', '-').replace('\u2013', '-')
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9.,%'()\-]*", text)


def main():
    md = io.open(MD, encoding='utf-8').read()
    a = md.find('## Abstract')
    b = md.find('**Keywords')
    mine = md[a + len('## Abstract'):b]

    w_page, w_mine = words(PAGE), words(mine)
    print('=== size ===')
    print('  the page   : %d words' % len(w_page))
    print('  the file   : %d words' % len(w_mine))
    ratio = difflib.SequenceMatcher(None, w_mine, w_page).ratio()
    print('  similarity : %.1f per cent of the wording is shared' % (100 * ratio))
    print()

    print('=== what the page says that the file does not ===')
    sm = difflib.SequenceMatcher(None, w_mine, w_page)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ('replace', 'delete'):
            page = ' '.join(w_page[j1:j2])[:150]
            file_ = ' '.join(w_mine[i1:i2])[:150]
            print('  page : %s' % (page if page else '(nothing)'))
            print('  file : %s' % (file_ if file_ else '(nothing)'))
            print()

    print('=== facts that differ, as a checklist ===')
    checks = [
        ('protocol count', 'six-point', 'nine-point'),
        ('BBQ description', 'naturally written bias benchmark', 'author-written questions'),
        ('section reference', '8.1', 'Supplementary S17'),
        ('corpus sizes given', 'no', '7,296 passages and 48 queries'),
        ('per-query identity stated', 'no', 'identical rather than close'),
        ('generation-layer numbers', '-0.13 to -0.18 and +0.13 at p <= 0.0035',
         '-0.13 to -0.18 and +0.13 at p <= 0.0035'),
        ('power statement', 'no', 'batch average, power depends on independent strata'),
    ]
    for label, page_v, file_v in checks:
        same = page_v == file_v
        print('  %-28s page: %-46s file: %-46s %s'
              % (label, page_v[:46], file_v[:46], 'same' if same else 'DIFFERENT'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
