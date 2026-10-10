"""Build contact sheets of every page, so the whole manuscript can be looked at rather than sampled.

The user's point was correct: I can look, and looking is my job rather than something to hand back. The
previous rounds inspected three or four pages chosen for a specific suspicion, which is how a defect on
page 31 stays invisible while pages 1 and 21 are checked repeatedly.

A contact sheet puts six pages on one image at readable size, so forty-four pages become eight images and
nothing is skipped. Anything that looks wrong on a sheet is then rendered at full size.
"""
import os

from PIL import Image, ImageDraw

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREVIEW = os.path.join(P, 'paper', '_preview')
OUT = os.path.join(PREVIEW, 'sheets')
COLS, ROWS = 3, 2
SCALE = 0.62


def main():
    os.makedirs(OUT, exist_ok=True)
    pages = sorted(f for f in os.listdir(PREVIEW)
                   if f.startswith('p-') and f.endswith('.png'))
    print('pages: %d' % len(pages))
    if not pages:
        return 1

    per = COLS * ROWS
    for s in range(0, len(pages), per):
        chunk = pages[s:s + per]
        ims = []
        for f in chunk:
            im = Image.open(os.path.join(PREVIEW, f)).convert('RGB')
            im = im.resize((int(im.width * SCALE), int(im.height * SCALE)), Image.LANCZOS)
            ims.append((f, im))
        w = max(i.width for _, i in ims)
        h = max(i.height for _, i in ims)
        pad, label = 6, 18
        sheet = Image.new('RGB', (COLS * (w + pad) + pad, ROWS * (h + pad + label) + pad),
                          (235, 235, 235))
        d = ImageDraw.Draw(sheet)
        for k, (f, im) in enumerate(ims):
            r, c = divmod(k, COLS)
            x = pad + c * (w + pad)
            y = pad + r * (h + pad + label)
            d.text((x + 2, y + 3), f.replace('p-', 'page ').replace('.png', ''), fill=(0, 0, 0))
            sheet.paste(im, (x, y + label))
        name = 'sheet-%02d.png' % (s // per + 1)
        sheet.save(os.path.join(OUT, name))
        print('  %s  pages %s' % (name, [f.replace('p-', '').replace('.png', '') for f, _ in ims]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
