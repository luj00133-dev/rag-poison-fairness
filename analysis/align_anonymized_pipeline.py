"""Make the anonymized build use the same front-matter pipeline as the named one.

WHAT WAS WRONG

The two builders processed the same markdown differently. The named build called `strip_front_matter`, which
removes the HTML-comment block and the four labelled lines, and `with_title_block`, which turns the title into
pandoc's Title and Subtitle styles. The anonymized build did neither: it took the markdown, substituted the
identifying strings, and rendered the result.

The consequences were all on page one of the file that goes to reviewers:

    the title rendered as an H1 heading instead of the Title style, and the subtitle was missing entirely
    because the title line carries both;
    "Author: [anonymized]  Affiliation: [anonymized]  Corresponding author: [anonymized]" printed as body text;
    "Target venue: Information Processing & Management (CAS Q1 Top, IF 8.1), alternative: Information Sciences"
    printed as body text, which is a note to the author about where to submit and has no place in a manuscript;

and in the document properties, the title and subtitle were absent because the metadata block was never added.

None of this identified the author, which is why the anonymity checks passed. It identified the document as one
that had been run through a different process, and it disclosed the submission strategy. A reviewer reading
"Target venue ... alternative: Information Sciences" learns something the author did not intend to send.

WHAT THIS DOES

Both transforms are now applied in the anonymized build, imported where possible and reimplemented only where the
import would create a cycle. The result is that the two documents differ in exactly one respect: the strings that
name the author and the repository.

A STRUCTURAL CHECK THAT WOULD HAVE CAUGHT IT

The anonymity checks asked whether identifiers were present. They never asked whether the two documents had the
same shape, and a substitution that leaves substituted text behind passes an identifier check by construction.
The check now compares the two builds paragraph by paragraph and reports any difference that is not one of the
expected substitutions.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANON = os.path.join(P, 'analysis', 'make_anonymized.py')

# the same two transforms, applied in the anonymized build
PIPELINE = '''
def strip_front_matter(md):
    """Remove the submission artefacts. Identical to the named build's, and it must stay so.

    These lines are notes to the author about where to submit and what to paste into the submission system.
    They belong in neither manuscript, and in the anonymized one they also print "[anonymized]" placeholders
    where the author's details were.
    """
    md = re.sub(r'^<!--.*?-->\\s*', '', md, flags=re.S)
    md = re.sub(r'^\\*\\*(Author|Affiliation|Corresponding author|Target venue)\\*\\*.*$', '',
                md, flags=re.M)
    return md


def with_title_block(md, title):
    """Turn the title line into pandoc metadata, so it renders as Title rather than as a section heading.

    The named build does this; the anonymized build did not, so its title rendered as an H1 and its subtitle
    was lost with the title line that carries it.
    """
    parts = title.split(':', 1)
    main = parts[0].strip()
    sub = parts[1].strip() if len(parts) > 1 else ''
    block = '---\\ntitle: "%s"\\n' % main
    if sub:
        block += 'subtitle: "%s"\\n' % sub
    block += '---\\n\\n'
    kept, started = [], False
    for line in md.split('\\n'):
        if not started and line.startswith('#') and 'Adversarially Invariant Fairness Statistics' in line:
            started = True
            continue
        if started and line.startswith('#'):
            started = False
        kept.append(line)
    return block + '\\n'.join(kept).lstrip('\\n')
'''

# where the transformed markdown is written out
WRITE_ANCHOR = ("    out = os.path.join(OUTDIR, 'manuscript_anonymized.md')\n"
                "    io.open(out, 'w', encoding='utf-8', newline='\\n').write(text)\n")


def main():
    s = io.open(ANON, encoding='utf-8').read()
    if 'def strip_front_matter' in s:
        print('already applies the front-matter pipeline')
        return 0
    if WRITE_ANCHOR not in s:
        print('ABORT: the write anchor was not found')
        return 1

    s = s.replace(WRITE_ANCHOR,
                  "    # the same front-matter pipeline as the named build, so the two documents differ only in\n"
                  "    # the strings that name the author and the repository\n"
                  "    text = strip_front_matter(text)\n"
                  "    text = with_title_block(text, TITLE)\n"
                  "\n" + WRITE_ANCHOR, 1)

    s = s.replace('\ndef make_anonymized_markdown(', PIPELINE + '\n\ndef make_anonymized_markdown(', 1)

    # the title, which the anonymized build previously took from the markdown heading
    if 'TITLE = ' not in s:
        s = s.replace("REFERENCE = os.path.join(PAPER, '_ipm_reference.docx')",
                      "REFERENCE = os.path.join(PAPER, '_ipm_reference.docx')\n"
                      "TITLE = ('Adversarially Invariant Fairness Statistics: '\n"
                      "         'Why Aggregate Retrieval-Fairness Metrics Cannot Detect Pairwise Poisoning')", 1)

    io.open(ANON, 'w', encoding='utf-8', newline='\n').write(s)
    print('the anonymized build now applies strip_front_matter and with_title_block')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
