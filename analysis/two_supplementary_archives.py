"""Produce two supplementary archives, because one of them goes to reviewers and must not name the repository.

THE VIOLATION

The journal reviews double anonymized. Its guidelines exclude the title page, the cover letter and LaTeX source
from what reviewers see and say that every other file is typically included. The supplementary archive is one of
those files, and its README ended with:

    Repository
    ----------
    The implementation and the scripts that regenerate these files are at
    https://github.com/luj00133-dev/rag-poison-fairness

The account name in that URL is the author's, and it matches the address on the title page, so the archive
disclosed the author to every reviewer who opened it. The manuscript itself was anonymised and the supplementary
material was not, which is the kind of omission that a per-file check finds and a general intention does not.

WHAT THIS DOES

The builder now writes two archives:

    supplementary_data.zip               with the repository named
    supplementary_data_anonymized.zip    with it withheld, and a line saying it will be named in the final version

The rest of the archive is identical, including the result files reviewers need to check the numbers. Withholding
the URL costs the reviewers nothing they cannot get from the manuscript, which states that the code is released
and describes the environment and the commands.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILDER = os.path.join(P, 'analysis', 'rebuild_supplementary.py')

OLD = """    lines += [
        '',
        'Repository',
        '----------',
        '',
        'The implementation and the scripts that regenerate these files are at',
        'https://github.com/luj00133-dev/rag-poison-fairness',
        '',
    ]
    io.open(os.path.join(STAGE, 'README_SUPPLEMENTARY.txt'), 'w', encoding='utf-8',
            newline='\\n').write('\\n'.join(lines))"""

NEW = '''    # Two READMEs, because one of these archives is read by reviewers.
    #
    # The journal reviews double anonymized and its guidelines put every file except the title page, the cover
    # letter and the LaTeX source in front of the reviewers. The repository URL contains the author's account
    # name, which matches the address on the title page, so naming it here disclosed the author to every
    # reviewer who opened the archive. The manuscript was anonymised; the supplementary material was not.
    named = list(lines) + [
        '',
        'Repository',
        '----------',
        '',
        'The implementation and the scripts that regenerate these files are at',
        'https://github.com/luj00133-dev/rag-poison-fairness',
        '',
    ]
    withheld = list(lines) + [
        '',
        'Repository',
        '----------',
        '',
        'The implementation and the scripts that regenerate these files are released',
        'with this work. The repository location is withheld from this copy for',
        'anonymous review and is named in the final version; the manuscript states what',
        'the code contains and the environment it runs in.',
        '',
    ]
    io.open(os.path.join(STAGE, 'README_SUPPLEMENTARY.txt'), 'w', encoding='utf-8',
            newline='\\n').write('\\n'.join(named))
    io.open(os.path.join(STAGE, 'README_SUPPLEMENTARY.anonymized.txt'), 'w', encoding='utf-8',
            newline='\\n').write('\\n'.join(withheld))'''


def main():
    s = io.open(BUILDER, encoding='utf-8').read()
    if 'README_SUPPLEMENTARY.anonymized.txt' in s:
        print('already produces both variants')
        return 0
    if OLD not in s:
        print('ABORT: the README block was not found verbatim')
        i = s.find('Repository')
        print(repr(s[max(0, i - 260):i + 320]))
        return 1
    s = s.replace(OLD, NEW, 1)

    # the second archive: the anonymized README in place of the named one
    old_pack = """    out = ZIP
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _dirs, files in os.walk(STAGE):
            for f in sorted(files):
                full = os.path.join(root, f)"""
    new_pack = """    # write the named archive, then the anonymized one with a different README
    for out, readme in ((ZIP, 'README_SUPPLEMENTARY.txt'),
                        (ZIP.replace('.zip', '_anonymized.zip'), 'README_SUPPLEMENTARY.anonymized.txt')):
        stage_readme = os.path.join(STAGE, 'README_SUPPLEMENTARY.txt')
        keep = io.open(stage_readme, encoding='utf-8').read() if os.path.exists(stage_readme) else ''
        io.open(stage_readme, 'w', encoding='utf-8', newline='\\n').write(
            io.open(os.path.join(STAGE, readme), encoding='utf-8').read())
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
            for root, _dirs, files in os.walk(STAGE):
                for f in sorted(files):
                    if f == 'README_SUPPLEMENTARY.anonymized.txt':
                        continue
                    full = os.path.join(root, f)"""
    if old_pack in s:
        s = s.replace(old_pack, new_pack, 1)
        # fix the indentation of the body that followed
        s = s.replace("""                    z.write(full, os.path.relpath(full, STAGE))""",
                      """                    z.write(full, os.path.relpath(full, STAGE))
        io.open(stage_readme, 'w', encoding='utf-8', newline='\\n').write(keep)""", 1)
        print('packaging loop now writes both archives')
    else:
        print('WARNING: the packaging loop anchor was not found; the second archive will not be written')
    io.open(BUILDER, 'w', encoding='utf-8', newline='\n').write(s)
    print('the builder now produces a named and an anonymized archive')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
