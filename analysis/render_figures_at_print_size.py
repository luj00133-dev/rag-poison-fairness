"""Render each figure at the size it actually prints, so it can be judged as a reader sees it.

WHY THE SOURCE FILES ARE NOT THE RIGHT THING TO LOOK AT

The PNGs are rendered at 600 dpi for sharpness, so opening one shows a large image with comfortable text. On the
page it is 151 mm wide with a fixed aspect ratio, which may be a third of that, and text that looked large becomes
the size the reader meets. Judging a figure from its source file therefore overstates the text every time.

Each figure is resampled to 151 mm at 300 dpi, which is what a page shows, and written out for inspection. The
scale factor is printed so it is clear how much the figure is reduced.
"""
import io
import os
import re
import zipfile

from PIL import Image

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
DOCX = os.path.join(PAPER, 'manuscript_anonymized.docx')
OUTDIR = os.path.join(PAPER, '_figcheck')

PRINT_MM = 151.0
DPI = 300

# the order the figures appear in the document
ORDER = ['Figure 1', 'Figure 2', 'Figure 3', 'Figure 4', 'Figure 5', 'Figure 6']


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    for f in os.listdir(OUTDIR):
        os.remove(os.path.join(OUTDIR, f))

    printed_px = int(PRINT_MM / 25.4 * DPI)
    print('each figure resampled to %d px wide, which is %.0f mm at %d dpi'
          % (printed_px, PRINT_MM, DPI))
    print()

    # the images in the order the document places them
    import docx
    d = docx.Document(DOCX)
    order = []
    with zipfile.ZipFile(DOCX) as z:
        names = sorted(n for n in z.namelist() if n.startswith('word/media/'))
        blobs = [z.read(n) for n in names]

    # python-docx gives the shapes in document order; the relationship ids map to media in the same order
    for i, (shape, blob) in enumerate(zip(d.inline_shapes, blobs), 1):
        im = Image.open(io.BytesIO(blob))
        h = int(printed_px * im.height / im.width)
        small = im.convert('RGB').resize((printed_px, h), Image.LANCZOS)
        out = os.path.join(OUTDIR, 'fig%d_as_printed.png' % i)
        small.save(out)
        print('  Figure %d  source %dx%d  ->  printed %dx%d px  reduction %.2fx  %s'
              % (i, im.width, im.height, printed_px, h, im.width / printed_px, os.path.basename(out)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
