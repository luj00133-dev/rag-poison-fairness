"""Confirm the figure defect and find exactly how the previous build avoided it.

The diagnosis so far: the document embeds five images, and all five are PDFs. Word cannot render a PDF
as a picture, so the frames are empty. The previous build worked, and the likely reason is that it
resolved each figure include to a PNG twin before adding it.

Two things are checked here rather than assumed:

  * what the previous build contained, from the commit that predates the renderer switch, so the
    difference is established from an artefact rather than from reading code;
  * whether a PNG twin exists for every figure the manuscript includes, since that determines whether
    the fix is a one-line change or requires new files.
"""
import io
import os
import re
import subprocess
import zipfile

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
FIGDIR = os.path.join(PAPER, 'figures')
DOCX = os.path.join(PAPER, 'manuscript_R1R2_v1.docx')
TMP = os.path.join(os.environ['TEMP'], 'prev_docx.docx')


def media_of(path):
    with zipfile.ZipFile(path) as z:
        return [(n, z.getinfo(n).file_size) for n in z.namelist()
                if n.startswith('word/media/')]


def main():
    # the build from before the renderer switch
    r = subprocess.run(['git', 'show', 'b3bef2e:paper/manuscript_R1R2_v1.docx'],
                       capture_output=True, cwd=P)
    print('git show returned %d bytes' % len(r.stdout))
    if r.stdout:
        io.open(TMP, 'wb').write(r.stdout)
        prev = media_of(TMP)
        print()
        print('=== the previous build\'s embedded media ===')
        for n, s in prev:
            print('  %-40s %9d B  %s' % (n, s, os.path.splitext(n)[1]))
        exts = sorted({os.path.splitext(n)[1] for n, _ in prev})
        print('  formats: %s' % exts)

    cur = media_of(DOCX)
    print()
    print('=== the current build\'s embedded media ===')
    for n, s in cur:
        print('  %-40s %9d B  %s' % (n, s, os.path.splitext(n)[1]))
    print('  formats: %s' % sorted({os.path.splitext(n)[1] for n, _ in cur}))

    print()
    print('=== does a PNG twin exist for every figure the manuscript includes? ===')
    md = io.open(os.path.join(PAPER, 'manuscript_R1R2_v1.md'), encoding='utf-8').read()
    incl = sorted(set(re.findall(r'\(figures/([A-Za-z0-9_.\-]+)\)', md)))
    allfiles = set(os.listdir(FIGDIR))
    ok = True
    for f in incl:
        base = os.path.splitext(f)[0]
        twin = base + '.png'
        present = twin in allfiles
        if not present:
            ok = False
        print('  %-32s -> %-32s %s' % (f, twin, 'present' if present else 'MISSING'))
    print()
    print('  a png twin exists for every figure: %s' % ok)
    print('  so the fix is %s'
          % ('to convert the includes before rendering' if ok else 'to generate the missing files'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
