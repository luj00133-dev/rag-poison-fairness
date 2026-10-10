"""Diagnose why the figures do not display in the Word file.

The Word build was switched from the project's own renderer to pandoc to fix the mathematics, which
worked: 142 equations and no literal markup. But a renderer swap can break something else, and figures
are the most likely casualty because they depend on how the converter resolves a relative image path
and whether it embeds the bytes or links to them.

This checks the document the user actually has, at the byte level: whether image parts exist inside the
.docx container, how large they are, what the document XML points at, and whether the source figure
files are where the build expects them.
"""
import io
import os
import re
import zipfile

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
DOCX = os.path.join(PAPER, 'manuscript_R1R2_v1.docx')
MD = os.path.join(PAPER, 'manuscript_R1R2_v1.md')
FIGDIR = os.path.join(PAPER, 'figures')


def main():
    print('=== the figure files on disk ===')
    if os.path.isdir(FIGDIR):
        for f in sorted(os.listdir(FIGDIR)):
            full = os.path.join(FIGDIR, f)
            print('  %-34s %9d B' % (f, os.path.getsize(full)))
    else:
        print('  FIGURES DIRECTORY MISSING')
    print()

    print('=== what the markdown references ===')
    md = io.open(MD, encoding='utf-8').read()
    refs = re.findall(r'!\[([^\]]{0,60})[^\]]*\]\(([^)]+)\)', md)
    for alt, path in refs:
        full = os.path.join(PAPER, path)
        print('  %-44s %s' % (path, 'exists' if os.path.exists(full) else 'MISSING'))
    print()

    print('=== inside the built .docx ===')
    with zipfile.ZipFile(DOCX) as z:
        media = [n for n in z.namelist() if n.startswith('word/media/')]
        print('  image parts in the container: %d' % len(media))
        for m in media:
            info = z.getinfo(m)
            print('    %-40s %9d B' % (m, info.file_size))
        xml = z.read('word/document.xml').decode('utf-8', 'replace')
        rels = z.read('word/_rels/document.xml.rels').decode('utf-8', 'replace')

    print()
    print('=== how the document refers to images ===')
    drawings = len(re.findall(r'<w:drawing', xml))
    blips = re.findall(r'r:embed="([^"]+)"', xml)
    print('  w:drawing elements : %d' % drawings)
    print('  r:embed references : %d' % len(blips))
    print('  relationship targets for images:')
    for m in re.finditer(r'<Relationship[^>]*Id="([^"]+)"[^>]*Target="([^"]+)"', rels):
        if 'media' in m.group(2):
            print('    %-10s -> %s' % (m.group(1), m.group(2)))
    unused = set(blips) - set(re.findall(r'Id="([^"]+)"', rels))
    print('  embed ids with no relationship: %s' % (sorted(unused) or 'none'))
    dangling = [m.group(2) for m in
                re.finditer(r'<Relationship[^>]*Target="([^"]+)"', rels)
                if m.group(1).startswith('media/') and
                m.group(1) not in zipfile.ZipFile(DOCX).namelist()]
    print('  relationship targets absent from the container: %d' % len(dangling))

    print()
    print('=== the document body as python-docx sees it ===')
    import docx
    d = docx.Document(DOCX)
    print('  inline_shapes: %d' % len(d.inline_shapes))
    for i, s in enumerate(d.inline_shapes, 1):
        try:
            print('    %d: %s x %s EMU  type=%s'
                  % (i, s.width, s.height, s.type))
        except Exception as e:
            print('    %d: unreadable (%s)' % (i, str(e)[:50]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
