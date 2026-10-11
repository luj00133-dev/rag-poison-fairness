"""Build the anonymized manuscript, which the checklist promises for double-anonymized review.

The Data and Code Availability section names a repository URL containing the author's username, and
the submitting author's email shares that username, so the URL alone identifies the author. The
manuscript's own note already says to replace it for double-anonymized venues; this produces the
file rather than leaving the instruction for someone to carry out by hand under time pressure.

What is removed: the repository URL from the availability statement, and the name, email and ORCID
from the front matter. What is kept: everything a reviewer needs, including the software
description and the regeneration commands, because anonymising a paper is not a reason to make it
uncheckable.
"""
import io
import os
import re
import shutil
import subprocess
import sys
import zipfile

from docx import Document
from docx.shared import Pt, Inches

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAPER = os.path.join(ROOT, 'paper')
# The reference document carries the IP&M template formatting: Times New Roman 10 point, double
# spaced, the heading spacing, and the bordered Table style. Without it the anonymized file loses all
# of those, which is how it came to have fifteen tables with no borders while the main file had them.
REFERENCE = os.path.join(PAPER, '_ipm_reference.docx')
TITLE = ('Adversarially Invariant Fairness Statistics: '
         'Why Aggregate Retrieval-Fairness Metrics Cannot Detect Pairwise Poisoning')
OUTDIR = os.path.join(PAPER, 'anonymized')
sys.path.insert(0, PAPER)

import make_docx  # noqa: E402  the project's own renderer, so the build matches the main DOCX


def strip_front_matter(md):
    """Remove the submission artefacts. Identical to the named build's, and it must stay so.

    These lines are notes to the author about where to submit and what to paste into the submission system.
    They belong in neither manuscript, and in the anonymized one they also print "[anonymized]" placeholders
    where the author's details were.
    """
    md = re.sub(r'^<!--.*?-->\s*', '', md, flags=re.S)
    md = re.sub(r'^\*\*(Author|Affiliation|Corresponding author|Target venue)\*\*.*$', '',
                md, flags=re.M)
    return md


def with_title_block(md, title):
    """Turn the title line into pandoc metadata, so it renders as Title rather than as a section heading.

    The named build does this; the anonymized build did not, so its title rendered as an H1 and its subtitle
    was lost with the title line that carries it.
    """
    # The title is set in full. This function split it at its first colon, which turned one
    # declarative title into a short title and a subtitle, moving the paper's claim into smaller
    # type below the title. The named build had the same fault and both are now corrected.
    main = title.strip()
    sub = ''
    block = '---\ntitle: "%s"\n' % main
    if sub:
        block += 'subtitle: "%s"\n' % sub
    block += '---\n\n'
    kept, started = [], False
    for line in md.split('\n'):
        if not started and line.startswith('#') and 'Adversarially Invariant Fairness Statistics' in line:
            started = True
            continue
        if started and line.startswith('#'):
            started = False
        kept.append(line)
    return block + '\n'.join(kept).lstrip('\n')


def make_anonymized_markdown():
    src = os.path.join(PAPER, 'manuscript_R1R2_v1.md')
    text = io.open(src, encoding='utf-8').read()

    before = text

    # 1. the repository URL, which carries the username
    # The availability statement says what is true in this version, rather than leaving a bracket where the
    # URL was. A placeholder such as [anonymized repository] reads as an unfilled slot, which is worse than
    # the deliberate withholding it was standing in for.
    #
    # The pattern is matched on what the sentence actually says rather than on a wording it said once. The
    # named version's phrasing has been tightened twice since this rule was written -- "configuration files"
    # was dropped and the bold markers around the URL were removed -- so the rule stopped matching and the
    # generic rule below then left the sentence reading "released at the released repository", which is
    # grammatical, means nothing, and was printed in the submitted manuscript.
    text, n = re.subn(
        r'The implementation(?:\s*,?[^.]*?)?are released at\s*\*{0,2}https://github\.com/[^\s*]+?\*{0,2}\.',
        'The implementation and the scripts that regenerate every number in \u00a76 are released with this '
        'work. The location is withheld from this copy for anonymous review and is named in the final '
        'version.',
        text)
    if n == 0:
        print('   WARNING: the availability sentence was not matched, so the URL rule did not apply')
    # any remaining occurrence, e.g. a bare URL elsewhere, still has to lose the account name
    text = re.sub(r'\*{0,2}https://github\.com/[^\s*)]+\*{0,2}', 'the location withheld for review', text)

    # 2. identifying front matter
    text = re.sub(r'^\*\*Author\*\*:.*$', '**Author**: [anonymized]', text, flags=re.M)
    text = re.sub(r'^\*\*Affiliation\*\*:.*$', '**Affiliation**: [anonymized]', text, flags=re.M)
    text = re.sub(r'^\*\*Corresponding author\*\*:.*$',
                  '**Corresponding author**: [anonymized]', text, flags=re.M)

    # 3. the note that instructed a human to do this is no longer needed in the anonymized file,
    #    but the software-availability content must survive
    text = re.sub(r'\*\*Note for double-anonymized submission\.\*\*.*?(?=\n\n)',
                  'The repository is withheld here for anonymous review and will be named in the '
                  'camera-ready version.', text, flags=re.S)

    os.makedirs(OUTDIR, exist_ok=True)
    # the same front-matter pipeline as the named build, so the two documents differ only in
    # the strings that name the author and the repository
    text = strip_front_matter(text)
    text = with_title_block(text, TITLE)

    out = os.path.join(OUTDIR, 'manuscript_anonymized.md')
    io.open(out, 'w', encoding='utf-8', newline='\n').write(text)

    # report what changed, so the edit is auditable rather than trusted
    checks = [
        ('github URL gone', 'github.com' not in text),
        ('username gone', 'luj00133' not in text),
        ('email gone', 'lujiang12@njust.edu.cn' not in text),
        ('ORCID gone', '0009-0001-0717-2732' not in text),
        ('name gone', 'Lu Jiang' not in text),
        ('availability section kept', 'Data and Code Availability' in text),
        ('regeneration commands kept', 'run_experiment' in text),
        ('title kept', 'Adversarially Invariant Fairness Statistics' in text),
        ('unchanged in length within 5%',
         abs(len(text) - len(before)) < 0.05 * len(before)),
    ]
    print('anonymization checks:')
    for label, ok in checks:
        print('   %-34s %s' % (label, 'ok' if ok else 'FAIL'))
    return all(ok for _, ok in checks), out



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



def remove_title_rule(path):
    """Drop the horizontal rule pandoc draws beneath the title block.

    Pandoc emits it as an inline VML rectangle, so a search for a paragraph border finds nothing and reports
    zero while the line stays on the page. The count is returned so a build can show what it found, because a
    zero here once meant the search was wrong rather than that the rule was absent.
    """
    import re as _re
    import zipfile as _zip
    with _zip.ZipFile(path) as z:
        xml = z.read('word/document.xml').decode('utf-8')
        others = {n: z.read(n) for n in z.namelist() if n != 'word/document.xml'}
    borders = xml.count('<w:pBdr>')
    xml = _re.sub(r'<w:pBdr>.*?</w:pBdr>', '', xml, flags=_re.S)
    hr = _re.compile(r'<w:p\b(?:(?!</w:p>).)*?o:hr="t"(?:(?!</w:p>).)*?</w:p>', _re.S)
    rules = len(hr.findall(xml))
    xml = hr.sub('', xml)
    if borders or rules:
        with _zip.ZipFile(path, 'w', _zip.ZIP_DEFLATED) as z:
            z.writestr('word/document.xml', xml)
            for n, data in others.items():
                z.writestr(n, data)
    return borders, rules


def main():
    assert_writable(os.path.join(OUTDIR, "manuscript_anonymized.docx"))
    ok, md = make_anonymized_markdown()
    if not ok:
        print('NOT built: anonymization incomplete, so the file would still identify the author')
        return 1

    out = os.path.join(OUTDIR, 'manuscript_anonymized.docx')

    # Pandoc, not the project's own renderer, so that the mathematics renders as equations. The
    # hand-written renderer has no maths support and emitted every formula as its own source text:
    # 274 literal dollar signs and zero equation objects in the file that would have been submitted.
    # Rendering both documents the same way also means the anonymized copy cannot differ from the
    # main one in anything except the identifying details.
    stage = os.path.join(OUTDIR, '_anon_stage')
    if os.path.isdir(stage):
        shutil.rmtree(stage)
    os.makedirs(stage)
    # Figure includes are pointed at their PNG twins for the same reason as the main document: Word
    # cannot display a PDF as a picture, and pandoc embeds whatever file it is given. The manuscript
    # includes PDFs, so without this the anonymized file would carry five empty frames.
    anon_md = io.open(md, encoding='utf-8').read()
    anon_md = re.sub(r'(!\[[^\]]*\])\(figures/([A-Za-z0-9_.\-]+)\.pdf\)',
                     r'\1(figures/\2.png)', anon_md)
    io.open(os.path.join(stage, 'ms.md'), 'w', encoding='utf-8', newline='\n').write(anon_md)
    figs = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        'paper', 'figures')
    if os.path.isdir(figs):
        shutil.copytree(figs, os.path.join(stage, 'figures'))
    proc = subprocess.run(['pandoc', os.path.join(stage, 'ms.md'), '-o', out,
                           '--resource-path', stage,
                           '--reference-doc', REFERENCE],
                          capture_output=True, text=True, encoding='utf-8', errors='replace')
    if proc.returncode != 0 or not os.path.exists(out):
        print('pandoc failed: %s' % (proc.stderr or 'no output')[:300])
        return 1
    shutil.rmtree(stage)
    sys.path.insert(0, HERE)
    import fix_table_widths
    fix_table_widths.apply_to(out)
    n_caps = keep_table_captions_with_tables(out)
    n_b, n_r = remove_title_rule(out)
    print('   title rules removed %d border(s), %d rule shape(s)' % (n_b, n_r))
    print('   captions kept with tables %d' % n_caps)
    print('wrote %s (%d bytes)' % (out, os.path.getsize(out)))

    # confirm the DOCX itself is clean, not just the markdown it came from
    d = Document(out)
    joined = '\n'.join(p.text for p in d.paragraphs)
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                joined += '\n' + c.text
    for label, bad in (('github URL', 'github.com'), ('username', 'luj00133'),
                       ('email', 'lujiang12'), ('ORCID', '0009-0001-0717-2732'),
                       ('author name', 'Lu Jiang')):
        present = bad in joined
        print('   docx contains %-14s %s' % (label, 'STILL PRESENT' if present else 'no'))
        if present:
            return 1

    # and that the mathematics survived the same pipeline as the main document
    with zipfile.ZipFile(out) as z:
        xml = z.read('word/document.xml').decode('utf-8', 'replace')
    print('   equations %d   literal dollars %d   figures %d   tables %d'
          % (xml.count('<m:oMath'), joined.count('$'), len(d.inline_shapes), len(d.tables)))
    print('anonymized DOCX verified clean')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
