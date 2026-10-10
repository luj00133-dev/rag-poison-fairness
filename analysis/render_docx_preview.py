"""Render the Word file to page images, so its appearance can be looked at rather than described.

The user has said twice that the layout does not look good, and I have twice answered with property
values: font names, point sizes, spacing in twips. Those establish conformance to the template and say
nothing about whether the page looks right, which is what was asked. A person judging a layout looks at
a page.

Word is not scriptable here, so the file is converted with LibreOffice if it is present, and otherwise
the check reports what would be needed. Any pages produced are listed so they can be viewed directly.
"""
import io
import os
import shutil
import subprocess

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
DOCX = os.path.join(PAPER, 'manuscript_R1R2_v1.docx')
OUTDIR = os.path.join(P, 'paper', '_docx_preview')

CANDIDATES = [
    r'C:\Program Files\LibreOffice\program\soffice.exe',
    r'C:\Program Files (x86)\LibreOffice\program\soffice.exe',
    'soffice',
    'libreoffice',
]


def find_soffice():
    for c in CANDIDATES:
        if os.path.isabs(c):
            if os.path.exists(c):
                return c
        else:
            w = shutil.which(c)
            if w:
                return w
    return None


def main():
    print('=== converting the Word file to PDF, to look at the pages ===')
    so = find_soffice()
    if not so:
        print('  LibreOffice not found, so the pages cannot be rendered here.')
        print('  Candidates tried:')
        for c in CANDIDATES:
            print('    %s' % c)
        print()
        print('  Alternatives that would also work, and need no new software:')
        print('    - open the file in Word and look at it, which is what the user has been doing')
        print('    - install LibreOffice, after which this check renders page images automatically')
        return 0

    print('  using %s' % so)
    if os.path.isdir(OUTDIR):
        shutil.rmtree(OUTDIR)
    os.makedirs(OUTDIR)
    proc = subprocess.run([so, '--headless', '--convert-to', 'pdf', '--outdir', OUTDIR, DOCX],
                          capture_output=True, text=True, encoding='utf-8', errors='replace',
                          timeout=300)
    pdf = os.path.join(OUTDIR, 'manuscript_R1R2_v1.pdf')
    if not os.path.exists(pdf):
        print('  conversion produced no PDF: %s' % (proc.stderr or proc.stdout)[:300])
        return 1
    print('  wrote %s (%d bytes)' % (pdf, os.path.getsize(pdf)))

    # render the first few pages as images
    pdftoppm = None
    for c in (r'C:\Users\Administrator\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdftoppm.exe',
              'pdftoppm'):
        if os.path.isabs(c) and os.path.exists(c):
            pdftoppm = c
            break
        w = shutil.which(c)
        if w:
            pdftoppm = w
            break
    if not pdftoppm:
        print('  pdftoppm not found; the PDF is still available to open directly')
        return 0

    subprocess.run([pdftoppm, '-png', '-r', '110', '-f', '1', '-l', '3',
                    pdf, os.path.join(OUTDIR, 'page')], capture_output=True)
    pages = sorted(f for f in os.listdir(OUTDIR) if f.endswith('.png'))
    print()
    print('=== page images for inspection ===')
    for p in pages:
        print('  %s  (%d bytes)' % (os.path.join(OUTDIR, p),
                                    os.path.getsize(os.path.join(OUTDIR, p))))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
