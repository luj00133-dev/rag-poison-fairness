"""Rebuild the anonymized manuscript so it is current, complete, and written where it is uploaded from.

WHAT WAS WRONG

Three separate things, all of which would have been discovered at submission:

  * the anonymized file in the submission directory was built before the revision began and is now
    five structural changes out of date: 1,041,135 bytes against the current manuscript's 786,775, so
    it is a different and longer paper;
  * the anonymizer writes its output into a subdirectory, so the file it rebuilt did not replace the
    one that would be uploaded, and the timestamp on the uploaded copy is unchanged;
  * one figure was not staged, so the rebuild reported "figure not found" for the encoder-scale figure
    and would have produced a document missing Figure 5.

The staging directory is also emptied and repopulated rather than added to, because a stale figure left
from an earlier build would silently reappear in the output.
"""
import io
import os
import re
import shutil
import subprocess
import sys

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
FIGDIR = os.path.join(PAPER, 'figures')
ANON = os.path.join(PAPER, 'anonymized')
SCRIPT = os.path.join(P, 'analysis', 'make_anonymized.py')


def main():
    md = io.open(os.path.join(PAPER, 'manuscript_R1R2_v1.md'), encoding='utf-8').read()

    # every figure the manuscript includes
    wanted = sorted(set(re.findall(r'\(figures/([A-Za-z0-9_.\-]+)\)', md)))
    print('figures the manuscript includes: %d' % len(wanted))

    # restage from scratch so nothing stale survives
    if os.path.exists(ANON):
        shutil.rmtree(ANON)
    os.makedirs(os.path.join(ANON, 'figures'), exist_ok=True)

    missing = []
    for f in wanted:
        src = os.path.join(FIGDIR, f)
        if not os.path.exists(src):
            # the docx renderer resolves a pdf include to its png twin
            alt = os.path.join(FIGDIR, os.path.splitext(f)[0] + '.png')
            src = alt if os.path.exists(alt) else src
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(ANON, 'figures', os.path.basename(src)))
        else:
            missing.append(f)
    print('figures staged: %d   missing: %s' % (len(wanted) - len(missing), missing or 'none'))

    # also stage the png twins, since the renderer prefers them
    for f in os.listdir(FIGDIR):
        if f.endswith('.png'):
            shutil.copy2(os.path.join(FIGDIR, f), os.path.join(ANON, 'figures', f))
    print('png twins staged: %d' % len([f for f in os.listdir(os.path.join(ANON, 'figures'))
                                        if f.endswith('.png')]))

    proc = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True,
                          encoding='utf-8', errors='replace', cwd=P)
    print()
    print(proc.stdout.strip()[-1200:])
    if proc.returncode != 0:
        print('anonymizer failed: %s' % proc.stderr[-300:])
        return 1

    built = os.path.join(ANON, 'manuscript_anonymized.docx')
    target = os.path.join(PAPER, 'manuscript_anonymized.docx')
    if not os.path.exists(built):
        print('ABORT: the anonymizer produced no file at %s' % built)
        return 1
    shutil.copy2(built, target)
    print()
    print('copied to %s' % target)
    print('  size: %d bytes' % os.path.getsize(target))

    # verify the uploaded copy, not the intermediate
    import docx
    d = docx.Document(target)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                parts.append(c.text)
    txt = '\n'.join(parts)
    print()
    print('--- the file that would be uploaded ---')
    print('  paragraphs: %d   figures: %d   tables: %d'
          % (len(d.paragraphs), len(d.inline_shapes), len(d.tables)))
    for probe in ('luj00133', 'github.com', 'Lu Jiang', 'njust.edu.cn', 'ORCID'):
        print('  contains %-16s %s' % (probe, 'YES' if probe in txt else 'no'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
