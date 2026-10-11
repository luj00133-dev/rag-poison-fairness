"""Fix a sentence left dangling from its list, and a signature block collapsed onto one line.

DEFECT ONE: A SENTENCE IN THE MANUSCRIPT THAT ENDS IN "described by"

The paragraph reads:

    The problem, stated as a measurement problem. "Group representation" is not one quantity but two, and the
    standard statistics measure the wrong one. A retrieved set can be described by

and then a blank line, and then the list of the two dimensions the sentence promises. Markdown ends a paragraph
at a blank line, so the sentence and the list are separate blocks and the sentence is left incomplete. In the Word
file the reader meets a paragraph that stops mid-clause and a list that follows without being attached to it.

This was not introduced by any recent change. It is in the source and was in the manuscript through every audit,
because the audits checked whether required passages were present, not whether a sentence had been finished. It
was found by a check written for a different fault entirely, about paragraphs that end without closing
punctuation, which is what a truncated paragraph looks like.

The fix is standard markdown: remove the blank line so the lead-in paragraph and the list are one block, which is
what a lead-in is.

DEFECT TWO: THE COVER LETTER'S SIGNATURE ON ONE LINE

The source has the signature as four consecutive lines:

    **Lu Jiang**
    School of Electronic and Optical Engineering
    Nanjing University of Science and Technology
    lujiang12@njust.edu.cn

The renderer now joins a paragraph's wrapped lines, which was the fix for prose that had been broken at every
wrap. It joined the signature too, because those four lines are separated by single newlines rather than blank
lines. Markdown has a construct for exactly this, a line ending in two spaces or a backslash, and the source does
not use it; the renderer has no rule for it either.

Rather than depend on trailing whitespace, which editors strip, the signature is written as a list of one item per
line and the renderer already handles it, or as separate paragraphs. Separate lines are what the block is, so it
becomes four lines with hard breaks the renderer recognises.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
COVER = os.path.join(P, 'paper', 'cover_letter.md')
RENDER = os.path.join(P, 'analysis', 'render_cover_letter.py')


def main():
    # 1. the dangling lead-in
    md = io.open(MD, encoding='utf-8').read()
    old = ('the standard statistics measure the wrong one. A retrieved set can be described by\n\n'
           '- **(R1) group composition**')
    new = ('the standard statistics measure the wrong one. A retrieved set can be described by two\n'
           'orthogonal dimensions:\n'
           '- **(R1) group composition**')
    if old in md:
        md = md.replace(old, new, 1)
        io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)
        print('manuscript: the lead-in sentence now closes and introduces its list')
    else:
        print('manuscript: the anchor was not found verbatim')

    # 2. the signature block, one paragraph per line
    c = io.open(COVER, encoding='utf-8').read()
    old_sig = ('**Lu Jiang**\n'
               'School of Electronic and Optical Engineering\n'
               'Nanjing University of Science and Technology\n'
               'lujiang12@njust.edu.cn\n')
    new_sig = ('**Lu Jiang**\n\n'
               'School of Electronic and Optical Engineering\n\n'
               'Nanjing University of Science and Technology\n\n'
               'lujiang12@njust.edu.cn\n')
    if old_sig in c:
        c = c.replace(old_sig, new_sig, 1)
        io.open(COVER, 'w', encoding='utf-8', newline='\n').write(c)
        print('cover letter: the signature is four lines again')
    else:
        print('cover letter: the signature anchor was not found')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
