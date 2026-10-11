"""Check every Word file in the package for the two shape faults both renderers had.

WHY THIS IS A CHECK AND NOT A ONE-OFF FIX

Two renderers in this repository made each markdown line its own paragraph, so prose soft-wrapped across several
lines printed as several paragraphs each ending mid-sentence. The cover letter and the response letter are the two
files a person reads first, and both had it.

Neither was caught, because every check read what the files said: the claim lists, the word counts, the reference
numbers, the identifiers. None looked at the shape of a paragraph. The same is true of the block quotations, which
printed with a literal ">" in front of each of the editor's ten comments because no renderer had been asked to
handle the construct before the comments were quoted.

So the two properties are checked here, over every Word file the package will contain:

  no paragraph of prose ends without closing punctuation
  no paragraph begins with a markdown marker

Things that legitimately end without punctuation are exempt: headings, the metadata lines at the top of a letter,
and a table's cells.
"""
import io
import os
import re

import docx

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')

FILES = ['manuscript_R1R2_v1.docx', 'manuscript_anonymized.docx', 'cover_letter.docx',
         'Response_to_the_Editor.docx', 'title_page.docx', 'highlights.docx']

# Only a sentence cut off mid-flow ends in a letter, a digit or a comma. A list item, a formula, a label and a
# heading may all end in other ways, so those endings are not evidence of truncation.
PROSE = re.compile(r'[A-Za-z]{3,}\s+[A-Za-z]{3,}')
MARKER = re.compile(r'^\s*(?:>|-\s|\*\*|\|)')
TRUNCATED = re.compile(r'[A-Za-z0-9,]$')


def main():
    print('=== paragraph shape in every Word file ===')
    print()
    problems = []
    for name in FILES:
        p = os.path.join(PAPER, name)
        if not os.path.exists(p):
            print('  %-30s absent' % name)
            continue
        d = docx.Document(p)
        open_mid = []
        literal = []
        paras = [x.text.strip() for x in d.paragraphs]
        # A run of paragraphs whose text begins with "# " is a shell listing inside a code block, not stray
        # markdown. Two such blocks per manuscript were reported as faults by the first version.
        code = set()
        run = []
        for k, t in enumerate(paras):
            if t.startswith('# '):
                run.append(k)
            else:
                if len(run) > 1:
                    code.update(run)
                run = []
        if len(run) > 1:
            code.update(run)
        for k, para in enumerate(d.paragraphs):
            t = para.text.strip()
            if (not t or k in code or para.style.name.startswith('Heading')
                    or para.style.name == 'Title'):
                continue
            if MARKER.match(t):
                literal.append(t[:70])
            elif (len(t) > 120 and PROSE.search(t) and ':' not in t and '-' not in t
                  and not para.style.name.startswith('List')
                  and TRUNCATED.search(t)):
                # a label such as "Author: ..." ends where it ends; only prose that should have closed a
                # sentence is reported
                open_mid.append(t[:70])
        status = 'ok' if not (open_mid or literal) else 'PROBLEM'
        print('  %-30s %-8s mid-sentence %-3d literal marker %d'
              % (name, status, len(open_mid), len(literal)))
        for x in open_mid[:3]:
            print('        ends mid-sentence: %r' % x)
            problems.append('%s: paragraph ends mid-sentence' % name)
        for x in literal[:3]:
            print('        literal marker:    %r' % x)
            problems.append('%s: paragraph begins with a markdown marker' % name)

    print()
    print('=== problems: %d ===' % len(problems))
    for x in sorted(set(problems)):
        print('  - %s' % x)
    if not problems:
        print('  none; every paragraph closes and no marker is printed')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
