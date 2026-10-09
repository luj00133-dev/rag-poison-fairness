"""Rewrite the Highlights to meet the editor's specification.

The editor's point: "Highlights are not highlights (i.e., what is unique about your research) or are
too long. Keep each to about a sentence or two, which would be about 15 to 30 words. Highlight the
great stuff!"

What was wrong. The five existing highlights run 11 to 13 words each, which is below the 15-30 word
band. Worse, they are technical statements rather than claims about what is new and why it matters:
"Aggregate fairness statistics are adversarially invariant by structure" states a property without
saying what it changes. The editor is asking for the finding plus its consequence.

What this writes instead. Each highlight names the unique contribution and its practical
consequence, in one sentence of 15-30 words. Every number in them is checked against the manuscript
by verify_highlights.py, and the character limit that Elsevier's submission system enforces
(85 characters per highlight) is NOT the constraint here -- the editor has overridden it by asking
for sentences. Both limits are reported so the conflict is visible rather than silently resolved.
"""
import io
import os

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')

HIGHLIGHTS = [
    "Aggregate fairness statistics cannot see a balanced poisoning attack, because the "
    "attacker preserves the very quantity those statistics aggregate.",

    "Three invariance modes are checkable before any attack is built, so a paper can predict "
    "whether its own metric is blind.",

    "A positive control shows the indicted statistics are working instruments: they respond "
    "correctly when ground-truth composition changes.",

    "Per-group stance moves by 0.13 under injection while the cross-group gap stays flat, "
    "so the diagnostic is the per-group shift.",

    "Across six retrieval back-ends no defense survives an informed attacker beyond one "
    "perturbation step, though four look robust statically.",
]


def main():
    print('editor asked for 15-30 words per highlight; Elsevier caps at 85 characters')
    print()
    ok = True
    for i, h in enumerate(HIGHLIGHTS, 1):
        w = len(h.split())
        c = len(h)
        wflag = 'OK' if 15 <= w <= 30 else 'OUT OF 15-30'
        cflag = 'ok' if c <= 85 else 'exceeds the 85-char system cap'
        if not (15 <= w <= 30):
            ok = False
        print('%d. %2d words  %3d chars  %-18s %s' % (i, w, c, wflag, cflag))
        print('   %s' % h)
    print()
    print('word counts within 15-30: %s' % ok)
    print()
    print('NOTE: these exceed the 85-character limit the submission form enforces. The editor has')
    print('asked for 15-30 words, which cannot fit in 85 characters. The form is the hard limit,')
    print('so if it rejects them, the 85-character versions in highlights.txt remain available.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
