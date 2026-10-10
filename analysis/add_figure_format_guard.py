"""Add a permanent guard so a Word build with non-displayable figures fails instead of shipping.

WHAT HAPPENED

The Word renderer was switched from the project's own converter to pandoc in order to fix the
mathematics, which it did. The old converter resolved each figure include to its PNG twin before adding
it; pandoc embeds whatever file it is given, and the manuscript includes PDFs. The result embedded five
PDFs, which Word cannot render as pictures, so every figure frame was empty.

Nothing caught it. The build reported five figures, because five drawable objects were present; the
figure count was right and the content was unusable. Equation count, table count, passage checks and
lint all passed. The defect was invisible until the user opened the file, which is exactly the outcome
the checks exist to prevent.

THE GUARD

The build now asserts that every embedded image part is a format Word can display, and refuses to
report success otherwise. Formats that Word renders are PNG, JPEG, GIF, BMP and TIFF; PDF and SVG are
not among them, and SVG is excluded even though recent Word versions handle it because the .docx
container does not carry it the way Word expects.

The assertion is added to the builder rather than kept as a separate script, so it cannot be forgotten:
a build that produces undisplayable figures exits non-zero.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILDER = os.path.join(P, 'paper', 'build_manuscript_docx.py')

OLD = """    print('  required passages missing: %s' % (missing or 'none'))

    # a formula must not appear as source text anywhere
    leaked = re.findall(r'\\\\[a-zA-Z]{2,}\\{', c['text'])
    print('  LaTeX markup in text      : %d' % len(leaked))

    shutil.rmtree(STAGE)
    ok = (not missing) and c['dollars'] == 0 and c['omml'] > 0 and c['figures'] == 5 \\
        and c['tables'] == 15"""

NEW = '''    print('  required passages missing: %s' % (missing or 'none'))

    # a formula must not appear as source text anywhere
    leaked = re.findall(r'\\\\[a-zA-Z]{2,}\\{', c['text'])
    print('  LaTeX markup in text      : %d' % len(leaked))

    # THE FIGURE FORMAT CHECK. A build that embeds a PDF reports the right figure count and produces
    # empty frames, because Word cannot render a PDF as a picture. That is how this defect reached a
    # user once already, so the build now refuses to pass unless every embedded part is a format Word
    # displays.
    with zipfile.ZipFile(OUT) as z:
        media = [n for n in z.namelist() if n.startswith('word/media/')]
    formats = sorted({os.path.splitext(m)[1].lower() for m in media})
    displayable = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tif', '.tiff'}
    bad_formats = sorted(set(formats) - displayable)
    print('  embedded image formats    : %s' % (formats or 'none'))
    print('  parts Word cannot display : %s' % (bad_formats or 'none'))

    shutil.rmtree(STAGE)
    ok = (not missing) and c['dollars'] == 0 and c['omml'] > 0 and c['figures'] == 5 \\
        and c['tables'] == 15 and not bad_formats and bool(media)'''


def main():
    s = io.open(BUILDER, encoding='utf-8').read()
    if 'THE FIGURE FORMAT CHECK' in s:
        print('the guard is already present')
        return 0
    if s.count(OLD) != 1:
        print('ANCHOR FAIL: found %d occurrences' % s.count(OLD))
        print('the tail of the file reads:')
        print(s[-900:])
        return 1
    s = s.replace(OLD, NEW, 1)
    io.open(BUILDER, 'w', encoding='utf-8', newline='\n').write(s)
    print('guard added to the builder')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
