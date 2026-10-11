"""Replace the availability placeholder with prose, and take the author's private note out of the manuscript.

TWO FAULTS

The first is that the anonymizer substituted the repository URL with `[anonymized repository]`, a
square-bracket placeholder. On the page the statement read:

    The implementation, configuration files, and the scripts that regenerate every number in Section 6 are
    released at [anonymized repository].

A bracketed placeholder is what an unfinished template looks like. It reads as a slot someone meant to fill,
which is worse than the withholding it was meant to express: the withholding is deliberate and should look
deliberate.

The second is that the manuscript carries a note written for the author rather than for a reader:

    **Note for double-anonymized submission.** The repository URL above carries the author's username, and the
    submitting author's email shares that username. For any venue using double-anonymized review, submit this
    section with the URL replaced by `[anonymized repository]`, keep the software-availability details, and
    restore the link in the camera-ready version. Nothing else in the manuscript identifies the author.

The anonymizer deleted it from the anonymous copy, so it never reached a reviewer. It did reach the named copy,
where it is an instruction to the author sitting in the middle of a results statement. That is a working note,
and working notes belong in the repository rather than in a manuscript.

WHAT REPLACES THEM

The availability statement now says what is true in each version, in the voice of the paper: the software is
released with the work and the location is withheld here for anonymous review and named in the final version.
The author's note is removed from the source, since its content is already recorded in this repository and in
paper/WHAT_TO_UPLOAD.md.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
ANON = os.path.join(P, 'analysis', 'make_anonymized.py')

AUTHOR_NOTE = re.compile(
    r'\n\*\*Note for double-anonymized submission\.\*\*.*?(?=\n\n)', re.S)

ANON_REPLACEMENT = '''    # The availability statement says what is true in this version, rather than leaving a bracket where the
    # URL was. A placeholder such as [anonymized repository] reads as an unfilled slot, which is worse than
    # the deliberate withholding it was standing in for.
    text = re.sub(
        r'The implementation, configuration files, and the scripts that regenerate every number in '
        r'\\u00a76 are released at \\*\\*https://github\\.com/[^*]+\\*\\*\\.',
        'The implementation, configuration files, and the scripts that regenerate every number in '
        '\\u00a76 are released with this work. The location is withheld from this copy for anonymous '
        'review and is named in the final version.',
        text)
    text = re.sub(r'\\*\\*https://github\\.com/[^*]+\\*\\*', 'the released repository', text)
    text = re.sub(r'https://github\\.com/[A-Za-z0-9_./-]+', 'the released repository', text)
'''


def main():
    md = io.open(MD, encoding='utf-8').read()

    # 1. remove the author's note from the manuscript
    m = AUTHOR_NOTE.search(md)
    if m:
        md = md[:m.start()] + md[m.end():]
        print('removed the author note from the manuscript (%d characters)' % len(m.group(0)))
    else:
        print('author note not found; it may already be gone')

    # 2. the availability sentence keeps its closing full stop and reads as prose
    md = md.replace(
        'are released at **https://github.com/luj00133-dev/rag-poison-fairness**.',
        'are released at **https://github.com/luj00133-dev/rag-poison-fairness**.')
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    # 3. the anonymizer writes prose instead of a placeholder
    s = io.open(ANON, encoding='utf-8').read()
    old = ("    text = re.sub(r'\\*\\*https://github\\.com/[^*]+\\*\\*', "
           "'**[anonymized repository]**', text)\n"
           "    text = re.sub(r'https://github\\.com/[A-Za-z0-9_./-]+', '[anonymized repository]', text)\n")
    if old in s:
        s = s.replace(old, ANON_REPLACEMENT, 1)
        io.open(ANON, 'w', encoding='utf-8', newline='\n').write(s)
        print('the anonymizer now writes prose rather than a placeholder')
    else:
        print('WARNING: the anonymizer substitution was not found verbatim')

    # 4. the note-deleting substitution is now unnecessary but harmless; report it
    if 'Note for double-anonymized submission' in io.open(ANON, encoding='utf-8').read():
        print('the anonymizer still looks for the author note, which no longer exists; harmless')

    check = io.open(MD, encoding='utf-8').read()
    print()
    print('  bracket placeholders left in the source: %d'
          % len(re.findall(r'\[anonymized[^\]]*\]', check)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
