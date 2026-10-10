"""Export the Word file to PDF using Word itself, then render pages so the layout can be seen.

The user has asked twice whether the layout looks good, and both times the answer was property values:
font names, point sizes, spacing in twips. Those establish conformance and say nothing about appearance.
A person judging a layout looks at a page, so this produces pages.

Word is installed, so its own conversion is used rather than a substitute: Word rendering the document is
exactly what the user sees when they open it.
"""
import os
import shutil
import subprocess
import sys

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
DOCX = os.path.join(PAPER, 'manuscript_R1R2_v1.docx')
OUTDIR = os.path.join(PAPER, '_preview')
PDF = os.path.join(OUTDIR, 'manuscript_preview.pdf')

PDFTOPPM = (r'C:\Users\Administrator\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdftoppm.exe')


def export_with_word(src, dst):
    """Use Word's COM interface to export to PDF. Word renders it as the user sees it."""
    import win32com.client  # noqa
    word = win32com.client.Dispatch('Word.Application')
    word.Visible = False
    try:
        doc = word.Documents.Open(src, ReadOnly=True)
        doc.SaveAs(dst, FileFormat=17)     # 17 = wdFormatPDF
        doc.Close(False)
    finally:
        word.Quit()


def main():
    if os.path.isdir(OUTDIR):
        shutil.rmtree(OUTDIR)
    os.makedirs(OUTDIR)

    try:
        import win32com.client  # noqa
        have = True
    except Exception:
        have = False

    if not have:
        print('pywin32 is not available, so Word cannot be driven from here.')
        print('Install it with:  python -m pip install pywin32')
        print()
        print('Then this script exports the document to PDF and renders pages.')
        return 0

    print('exporting with Word...')
    export_with_word(DOCX, PDF)
    if not os.path.exists(PDF):
        print('Word produced no PDF')
        return 1
    print('  wrote %s (%d bytes)' % (PDF, os.path.getsize(PDF)))

    if os.path.exists(PDFTOPPM):
        subprocess.run([PDFTOPPM, '-png', '-r', '100', '-f', '1', '-l', '4',
                        PDF, os.path.join(OUTDIR, 'page')], capture_output=True)
    pages = sorted(f for f in os.listdir(OUTDIR) if f.endswith('.png'))
    print()
    print('page images:')
    for p in pages:
        print('  %s' % os.path.join(OUTDIR, p))
    if not pages:
        print('  no images produced; the PDF is available to open')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
