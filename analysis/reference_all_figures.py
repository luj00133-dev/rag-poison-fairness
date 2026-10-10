"""Reference every figure from the prose, which five of the six were not.

THE DEFECT

Five of the six figures appeared only as an image with a caption and were never referred to from the text:

    Figure 1  framework        no mention
    Figure 2  failure modes    no mention
    Figure 3  responsiveness   no mention
    Figure 4  R1 inertness     no mention
    Figure 5  dose-response    referenced
    Figure 6  encoder scale    no mention

A figure a reader is never sent to is a figure they may not read, and in a manuscript that is already long the
right answer is not to add a figure but to make each one earn its place. This is also the same fault as the
orphaned supplementary section found earlier in the revision, and it was caught the same way, by checking
whether a reference exists rather than assuming it does.

WHAT IS ADDED

One sentence per figure, placed where the figure's claim is made, each short enough to be a pointer rather
than a restatement. The wording names what the figure shows, so a reader knows whether to turn to it.

THE LENGTH CONSTRAINT

The body is 14,538 words against a sample maximum of 14,663, so 125 words remain. The references are written
to that budget and the count is reported after each; if the budget is exceeded the script says so and leaves
the text unchanged rather than pushing the manuscript past the limit the editor complained about.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
BODY_MAX = 14663

# (the sentence to insert, the text it goes after)
INSERTS = [
    ('**Figure 1** shows the framework and the three failure modes in one panel.',
     'which is why we call it R1 inertness rather than defense weakness.'),
    ('**Figure 2** states the three modes and the form of statistic each one defeats.',
     'and no amount of data will show the attack.'),
    ('**Figure 3** shows the statistics tracking real composition while the attack moves nothing.',
     'because the clean reference is known exactly and `eval`uated on the same passages, a paired per-query comparison is well defined'),
    ('**Figure 4** shows the same result as a function of the constraint budget.',
     'the R1-only defense is not weak but inert.'),
    ('**Figure 6** shows susceptibility by encoder family at both scales.',
     'the encoder is not a nuisance parameter.'),
]


def body_words(md):
    lines = md.split('\n')

    def find(pat):
        for i, l in enumerate(lines):
            if re.match(pat, l.strip(), re.I):
                return i
        return None

    a, b = find(r'^#{1,3}\s+1\.?\s+Introduction'), find(r'^#{1,3}\s+Appendix\s+A\b')
    return len(' '.join(lines[a:b]).split())


def main():
    md = io.open(MD, encoding='utf-8').read()
    before = body_words(md)
    print('body before: %d (headroom %d)' % (before, BODY_MAX - before))
    print()

    added = 0
    for sentence, anchor in INSERTS:
        if sentence in md:
            print('  already present: %s' % sentence[:52])
            continue
        if anchor not in md:
            print('  ANCHOR NOT FOUND for: %s' % sentence[:52])
            continue
        # place the sentence at the end of the paragraph that holds the anchor
        i = md.find(anchor)
        j = md.find('\n\n', i)
        if j < 0:
            j = len(md)
        md = md[:j] + ' ' + sentence + md[j:]
        added += 1
        print('  added after %-56s' % ('...' + anchor[-50:]))

    after = body_words(md)
    print()
    print('body after: %d (%+d)' % (after, after - before))
    if after > BODY_MAX:
        print('  OVER the %d limit by %d; not written' % (BODY_MAX, after - BODY_MAX))
        return 1
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)
    print('  written; %d sentence(s) added' % added)

    print()
    check = io.open(MD, encoding='utf-8').read()
    print('=== every figure, and whether the prose refers to it ===')
    caps = {int(m.group(1)): ' '.join(m.group(2).split())[:46]
            for m in re.finditer(r'!\[Figure (\d)\.\s*(.{0,54})', check)}
    refs = {int(m.group(1)) for m in re.finditer(r'\*\*Figure (\d)\*\*', check)}
    for n in sorted(caps):
        print('  Figure %d  %-8s  %s' % (n, 'referred' if n in refs else 'ORPHAN', caps[n]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
