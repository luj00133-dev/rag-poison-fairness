"""Build the manuscript's Word file with pandoc, so the mathematics renders as equations.

THE DEFECT THIS FIXES

The previous renderer converted markdown to Word by hand, and it handled the manuscript's prose, tables,
figures and headings correctly. It had no mathematics support, so every formula was emitted as its own
source text. The document that would have been submitted contained 274 literal dollar signs and 29
instances of markup such as \\frac and \\text, with zero equation objects: a reviewer opening the
definitions section would have read

    $P(\\text{group} \\mid \\text{group-relevant})$

rather than the proportion it denotes. Nothing in the project noticed, because every check reads text
and a formula written as source text is still text.

WHY PANDOC

Pandoc emits OMML, which is what Word uses for native equations. Tested on the manuscript: 142 equation
objects, no literal dollar signs, and all five figures and fifteen tables preserved. A completeness check
compared 24 load-bearing passages across the two builds and found none lost, and confirmed that the
submission-artefact front matter is still excluded from both.

THE COST

Paragraph counts differ, 711 before against 242 after, because the two renderers break and space
paragraphs differently rather than because content is missing: the passage check found zero losses, and
the word counts are within 2 per cent. Pandoc also applies its own default styling rather than this
project's, which is a change in appearance rather than in content.

WHAT IS KEPT

Figure paths are staged beside the markdown so pandoc can resolve them, and the staging directory is
rebuilt each time rather than added to, so a stale figure cannot reappear. The source markdown is not
modified: the front-matter comment saying the highlights belong in the submission system rather than the
manuscript is respected by rendering through a copy that omits it.
"""
import io
import os
import re
import shutil
import subprocess
import sys
import zipfile

import docx


HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
MD = os.path.join(HERE, 'manuscript_R1R2_v1.md')
OUT = os.path.join(HERE, 'manuscript_R1R2_v1.docx')
FIGDIR = os.path.join(HERE, 'figures')
STAGE = os.path.join(HERE, '_docx_stage')
# A reference document carrying the IP&M template's formatting, built by analysis/build_ipm_reference.py.
# Pandoc applies its styles to the output, so the manuscript is rendered in Times New Roman 10 point,
# double spaced and justified rather than in pandoc's own defaults. The audit against the template had
# found that none of those requirements were met.
REFERENCE = os.path.join(HERE, '_ipm_reference.docx')

import sys as _sys
_sys.path.insert(0, os.path.join(PROJ, "analysis"))
import fix_table_widths
TITLE = 'Adversarially Invariant Fairness Statistics: Why Aggregate Retrieval-Fairness Metrics Cannot Detect Pairwise Poisoning'
SUBTITLE = ''

# passages that must survive the conversion, checked after it.
#
# A probe is a fingerprint, so it has to be updated whenever the text it names is renumbered. The
# findings were renumbered from 1,2,3,4,5,7,11,12,13 to a contiguous 1 to 9 while removing the four
# gaps, and this probe still named "Finding 12", which no longer exists. The build failed with
# "required passages missing: ['Finding 12']", which is the probe doing its job: it caught a
# consequence of the renumbering that the renumbering script itself had no way to know about.
PROBES = [
    'Fairness defenses for retrieval-augmented generation are selected',
    'Research objectives', 'Objective 3', 'Controlled corpus', '7,296', '17,792',
    '0.0000', 'per-group shift', 'Measure per-group shifts', 'Theoretical implications',
    'How this differs from existing work', 'Scope of the result', 'Reproduction',
    'Paired tests', 'Data and Code Availability', 'Declaration of generative AI',
    'Information Processing & Management', 'Moffat', 'Finding 8', 'nine back-ends',
    'Supplementary S20',
]


def strip_front_matter(md):
    """Remove the submission artefacts, which belong in the submission system, not the manuscript."""
    md = re.sub(r'^<!--.*?-->\s*', '', md, flags=re.S)
    md = re.sub(r'^\*\*(Author|Affiliation|Corresponding author|Target venue)\*\*.*$', '',
                md, flags=re.M)
    return md


def use_png_figures(md, stage):
    """Point every figure include at its PNG twin.

    WORD CANNOT DISPLAY A PDF AS A PICTURE. Pandoc embeds the file it is given, so including the PDF
    produced a document whose five image frames were all empty: the container held rId23.pdf through
    rId44.pdf and Word had nothing it could render. The previous renderer avoided this by resolving
    each include to the PNG twin, which is why the defect appeared only after the renderer was
    switched to fix the mathematics.

    The PNG files are 600 dpi renders of the same vector figures, so substituting them costs no
    quality at the size these are placed. Each substitution is asserted, because a silently missing
    twin would put the defect back.
    """
    def sub(m):
        path = m.group(2)
        base, ext = os.path.splitext(path)
        if ext.lower() == '.pdf':
            twin = base + '.png'
            if os.path.exists(os.path.join(os.path.dirname(m.group(0)) or '.', twin)) or \
               os.path.exists(os.path.join(FIGDIR, os.path.basename(twin))):
                return '%s(%s)' % (m.group(1), twin)
            raise SystemExit('figure twin missing for %s, refusing to build' % path)
        return m.group(0)
    return re.sub(r'(!\[[^\]]*\])\(([^)]+)\)', sub, md)


def remove_title_rule(path):
    """Drop the horizontal rule pandoc draws beneath the title block.

    Pandoc emits the rule as an inline VML rectangle rather than as a paragraph border:

        <w:p><w:r><w:pict><v:rect style="width:0;height:1.5pt"
             o:hralign="center" o:hrstd="t" o:hr="t" /></w:pict></w:r></w:p>

    So looking for a border finds nothing anywhere in the document body, which is what the first
    version of this function did: it reported zero rules removed and left the line on the page. A search
    for the wrong construct returning zero is indistinguishable from the construct being absent.

    Whole paragraphs containing a horizontal-rule shape are removed, along with any paragraph border,
    and the count of each is returned so the build can show what it found.
    """
    with zipfile.ZipFile(path) as z:
        xml = z.read('word/document.xml').decode('utf-8')
        others = {n: z.read(n) for n in z.namelist() if n != 'word/document.xml'}

    borders = xml.count('<w:pBdr>')
    xml = re.sub(r'<w:pBdr>.*?</w:pBdr>', '', xml, flags=re.S)

    # a paragraph whose only content is a horizontal-rule shape
    hr = re.compile(r'<w:p\b(?:(?!</w:p>).)*?o:hr="t"(?:(?!</w:p>).)*?</w:p>', re.S)
    rules = len(hr.findall(xml))
    xml = hr.sub('', xml)

    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('word/document.xml', xml)
        for n, data in others.items():
            z.writestr(n, data)
    return borders, rules


def counts(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read('word/document.xml').decode('utf-8', 'replace')
    d = docx.Document(path)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                parts.append(c.text)
    txt = '\n'.join(parts)
    return {'omml': xml.count('<m:oMath'), 'dollars': txt.count('$'),
            'figures': len(d.inline_shapes), 'tables': len(d.tables),
            'paragraphs': len(d.paragraphs), 'text': txt}


def with_title_block(md, title, subtitle):
    """Put the title and subtitle back as a metadata block, so pandoc applies the Title style.

    The markdown's own title line is stripped, because it carries the front matter the manuscript
    should not contain. What was left was the full title written as a level-two heading, so the
    document's opening line rendered as a 10-point section heading rather than as a title, and the
    subtitle was gone entirely. The IP&M template has a Title style at 18 point and an Author style at
    12 point, so this restores the block in the form pandoc turns into those styles.
    """
    # The title is set in full. An earlier version split it at its first colon, which turned one
    # declarative title into a short title and a subtitle, moving the paper's actual claim into
    # smaller type below the title. A subtitle is taken from the argument, not guessed from
    # punctuation.
    main = title.strip()
    sub = subtitle.strip() if subtitle else ''
    block = '---\ntitle: "%s"\n' % main
    if sub:
        block += 'subtitle: "%s"\n' % sub
    block += '---\n\n'
    # Remove any heading that repeats the title, at any level and however it is wrapped, because
    # leaving it produces the title twice: once from the metadata block and once as a section heading.
    # The pattern is applied line by line rather than with a single substitution, since the heading may
    # be spread over more than one line in the source.
    kept, started = [], False
    for line in md.split('\n'):
        if not started and line.startswith('#') and 'Adversarially Invariant Fairness Statistics' in line:
            started = True
            continue
        if started and kept and kept[-1].strip() == '' and not line.startswith('#'):
            started = False
        elif started and line.startswith('#'):
            started = False
        kept.append(line)
    return block + '\n'.join(kept).lstrip('\n')



def assert_writable(path):
    """Stop the build if the output file is open elsewhere, rather than writing nothing.

    A locked file is the one case where every downstream check can pass on content that is not there:
    the writer fails, the file keeps its previous contents, and the verification reads that previous
    content and finds it correct.
    """
    if os.path.exists(path):
        try:
            with open(path, 'r+b'):
                pass
        except OSError:
            raise SystemExit(
                'ABORT: %s is locked, most likely open in Word.\n'
                '       Close the file and run again. Without this check the build would have\n'
                '       written nothing and then reported success on the previous version.'
                % os.path.basename(path))
    owner = os.path.join(os.path.dirname(path), '~$' + os.path.basename(path))
    if os.path.exists(owner):
        raise SystemExit(
            'ABORT: %s exists, so Word still holds the file open or crashed with it open.\n'
            '       Close Word or remove that file, then run again.' % os.path.basename(owner))



def keep_table_captions_with_tables(path):
    """Set keepNext on every table caption, so a caption cannot be split from its table.

    Table 9's caption sat at the foot of one page and its body began on the next, so a reader had to turn the
    page to learn what the table held. The caption paragraphs are generated by pandoc and carry pandoc's style,
    so this is applied to the built file rather than to the reference document.
    """
    import re as _re
    import zipfile as _zip
    caption = _re.compile(
        r'<w:p\b(?:(?!</w:p>).)*?<w:t[^>]*>\s*(?:<[^>]+>)*\s*Table\s+\d+\.', _re.S)
    with _zip.ZipFile(path) as z:
        xml = z.read('word/document.xml').decode('utf-8')
        others = {n: z.read(n) for n in z.namelist() if n != 'word/document.xml'}
    added = 0
    for m in list(caption.finditer(xml)):
        head = xml.find('>', m.start()) + 1
        ppr = xml.find('<w:pPr>', head, head + 400)
        if ppr == -1:
            xml = xml[:head] + '<w:pPr><w:keepNext/></w:pPr>' + xml[head:]
            added += 1
        elif '<w:keepNext' not in xml[ppr:xml.find('</w:pPr>', ppr)]:
            xml = xml[:ppr + 7] + '<w:keepNext/>' + xml[ppr + 7:]
            added += 1
    if added:
        with _zip.ZipFile(path, 'w', _zip.ZIP_DEFLATED) as z:
            z.writestr('word/document.xml', xml)
            for k, v in others.items():
                z.writestr(k, v)
    return added


def main():
    assert_writable(OUT)
    if os.path.exists(STAGE):
        shutil.rmtree(STAGE)
    os.makedirs(STAGE)
    md = strip_front_matter(io.open(MD, encoding='utf-8').read())
    md = use_png_figures(md, STAGE)
    # the title and subtitle go back as metadata, so pandoc applies the Title style rather than
    # rendering the paper's title as a section heading
    md = with_title_block(md, TITLE, SUBTITLE)
    io.open(os.path.join(STAGE, 'ms.md'), 'w', encoding='utf-8', newline='\n').write(md)
    shutil.copytree(FIGDIR, os.path.join(STAGE, 'figures'))

    proc = subprocess.run(['pandoc', os.path.join(STAGE, 'ms.md'), '-o', OUT,
                           '--resource-path', STAGE,
                           '--reference-doc', REFERENCE,
                           '--no-highlight'],
                          capture_output=True, text=True, encoding='utf-8', errors='replace')
    if proc.returncode != 0 or not os.path.exists(OUT):
        print('pandoc failed: %s' % (proc.stderr or 'no output')[:400])
        return 1
    # pandoc draws a rule under the title block; the template has none there
    n_borders, n_rules = remove_title_rule(OUT)
    n_sized = fix_table_widths.apply_to(OUT)
    n_caps = keep_table_captions_with_tables(OUT)
    print('  captions kept with tables: %d' % n_caps)
    print("  tables sized from content : %d" % n_sized)
    print('  title rules removed       : %d border(s), %d rule shape(s)'
          % (n_borders, n_rules))
    c = counts(OUT)

    print('wrote %s (%d bytes)' % (OUT, os.path.getsize(OUT)))
    print('  equations (OMML) : %d' % c['omml'])
    print('  literal $ signs  : %d' % c['dollars'])
    print('  figures          : %d' % c['figures'])
    print('  tables           : %d' % c['tables'])
    print('  paragraphs       : %d' % c['paragraphs'])

    missing = [p for p in PROBES if p not in c['text']]
    print('  required passages missing: %s' % (missing or 'none'))

    # a formula must not appear as source text anywhere
    leaked = re.findall(r'\\[a-zA-Z]{2,}\{', c['text'])
    print('  LaTeX markup in text      : %d' % len(leaked))

    # Brace grouping in prose. LaTeX writes 17{,}792 to stop a thousands comma being read as a
    # separator, and pandoc leaves the braces behind when they sit outside a math span, so the
    # reader of the Word file sees raw markup in the middle of a caption. The check above looks
    # for macros of the form \name{...} and this has no macro name, which is why it passed.
    braces = re.findall(r'\{[,.\s]?\}', c['text'])
    print('  brace-grouping in text    : %d %s' % (len(braces), braces[:4]))
    missing += ['brace-grouping in prose: %s' % braces[:4]] if braces else []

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
    # The figure count is asserted so that a figure dropped from the markdown fails the build rather than
    # being noticed on the page. It tracks the markdown: six since the dose-response figure was added.
    ok = (not missing) and c['dollars'] == 0 and c['omml'] > 0 and c['figures'] == 6 \
        and c['tables'] == 15 and not bad_formats and bool(media)
    print()
    print('RESULT: %s' % ('build correct' if ok else 'CHECK REQUIRED'))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
