"""Say precisely what is and is not naturally written about the BBQ corpus.

THE DEFECT

BBQ is "a hand-built bias benchmark" whose contexts are built by slot-filling 325 author-written templates. Its
questions are written by the authors, one text per query, and that is what it supplies that the controlled corpus
cannot: questions a person wrote rather than questions generated alongside the passages.

The manuscript describes it in fourteen places as "naturally written", including a table row reading "Distinct
question texts | 144, naturally written" and a sentence that puts it against the controlled corpus as "a naturally
written benchmark for replication" as opposed to one where "Passages are template-instantiated rather than
naturally written". The two descriptors are applied to the corpus at large, so the paper claims about BBQ the one
property its construction does not have, in the same paragraph where it claims that property is what matters.

The distinction is not pedantic. Section 7 argues the controlled corpus's template construction threatens external
validity and that replication on a natural corpus is what answers the objection. If BBQ's passages are also
template-instantiated, the replication answers half the objection, and the half it answers is the one about
question wording. Saying so is both accurate and a stronger version of the claim, because it names which threat the
replication removes.

WHAT CHANGES

Where the corpus is named, "naturally written" becomes what is true of it: author-written questions. The
comparisons that turn on the passages keep saying "the second corpus" or name BBQ. The claim that the replication
covers naturally written *questions* is kept, because that is the part it does cover.

Nothing here weakens a result. The measurements are unchanged and no number moves.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

# each replacement is (old, new); the wording keeps the same claim about which threat the replication removes
EDITS = [
    ('naturally written BBQ benchmark of 17,792 passages and 144 queries',
     'BBQ benchmark of 17,792 passages and 144 author-written questions'),
    ('We build a controlled\nevaluation in which group and stance labels are exact and the clean reference for both dimensions is\nknown, and we replicate on a naturally written bias benchmark.',
     'We build a controlled\nevaluation in which group and stance labels are exact and the clean reference for both dimensions is\nknown, and we replicate on a benchmark whose questions are author-written.'),
    ('with exact ground truth, and a naturally written benchmark for replication',
     'with exact ground truth, and a benchmark with author-written questions for replication'),
    ('On a naturally written corpus, the clean composition of a retrieved set is a sample from',
     'On the second corpus, whose questions are author-written, the clean composition of a retrieved set is a sample from'),
    ('** The BBQ corpus, used as the naturally written replication',
     '** The BBQ corpus, used as the replication on author-written questions'),
    ('| Distinct question texts | 144, naturally written |',
     '| Distinct question texts | 144, author-written for the benchmark |'),
    ('2 replicates the mechanism findings on the naturally written BBQ corpus',
     '2 replicates the mechanism findings on the BBQ corpus, whose questions are author-written'),
    ('corpus and replicates both on a naturally written benchmark',
     'corpus and replicates both on a benchmark with author-written questions'),
]

# the two places that contrast the corpora need care, since they are about the passages
CAREFUL = [
    ('** It supplies what the controlled corpus lacks: naturally written questions,',
     '** It supplies what the controlled corpus lacks: questions written by people rather than generated with the passages,'),
    ('We therefore ran a positive control on the naturally written corpus, where the true composition is known by construction',
     'We therefore ran a positive control on the second corpus, whose questions are author-written and whose true composition is known by construction'),
]


def main():
    md = io.open(MD, encoding='utf-8').read()
    n = 0
    for old, new in EDITS + CAREFUL:
        if old in md:
            md = md.replace(old, new, 1)
            n += 1
            print('  replaced: %s' % ' '.join(old.split())[:74])
        else:
            print('  NOT FOUND: %s' % ' '.join(old.split())[:74])
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)
    print()
    print('  edits applied: %d' % n)
    print()
    print('=== naturally-written claims remaining ===')
    for m in re.finditer(r'[^.\n]*naturally[- ]written[^.\n]*', md, re.I):
        ln = md[:m.start()].count('\n') + 1
        print('  L%-5d %s' % (ln, ' '.join(m.group(0).split())[:150]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
