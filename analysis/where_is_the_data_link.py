"""Report exactly where the repository location appears, and where it must not.

WHY THIS IS CHECKED RATHER THAN ASSUMED

The journal reviews double anonymized, so any file that reaches a reviewer must not carry the repository location:
its account name is the author's, which identifies the author as effectively as a byline. The location must
nonetheless appear where the journal's research-data policy expects it, and in the record the editor can ask for
if a named copy is wanted.

The repository has had two anonymisation defects of exactly this kind already. The anonymized supplementary
archive once carried the URL in its README, and the anonymized manuscript once carried a bracketed placeholder
where the sentence should be. Both were found by looking rather than by a check, so the answer is now produced by
scanning every file and every internal part of every file, including document properties and the zip archives.
"""
import io
import os
import re
import zipfile

import docx

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')

# everything that exists as a candidate deliverable, and whether reviewers receive it
FILES = [
    ('manuscript_anonymized.docx', True),
    ('manuscript_R1R2_v1.docx', False),
    ('title_page.docx', False),
    ('cover_letter.docx', False),
    ('highlights.docx', True),
    ('Response_to_the_Editor.docx', True),
    ('supplementary_data_anonymized.zip', True),
    ('supplementary_data.zip', False),
]

PATTERNS = [
    ('repository URL', re.compile(r'github\.com[/\\][\w.-]+[/\\][\w.-]+', re.I)),
    ('account name', re.compile(r'luj00133', re.I)),
    ('any URL', re.compile(r'https?://[^\s\)\]\}<>"]+', re.I)),
]


def docx_text(path):
    d = docx.Document(path)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                parts.append(c.text)
    props = d.core_properties
    for k in ('author', 'last_modified_by', 'title', 'subject', 'comments', 'category', 'keywords'):
        v = getattr(props, k, None)
        if v:
            parts.append('property:%s=%s' % (k, v))
    # and the raw XML, which catches text the paragraph API does not expose, e.g. in headers or footnotes
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            if n.endswith('.xml'):
                try:
                    parts.append(z.read(n).decode('utf-8', 'ignore'))
                except Exception:
                    pass
    return '\n'.join(parts)


def zip_text(path):
    out = []
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            if n.endswith('/'):
                continue
            try:
                out.append('=== %s ===\n%s' % (n, z.read(n).decode('utf-8', 'ignore')))
            except Exception:
                out.append('=== %s === (binary)' % n)
    return '\n'.join(out)


def main():
    print('=== where the repository location appears ===')
    print()
    for name, sent in FILES:
        p = os.path.join(PAPER, name)
        if not os.path.exists(p):
            print('  %-36s absent' % name)
            continue
        text = zip_text(p) if name.endswith('.zip') else docx_text(p)
        found = {}
        for label, rx in PATTERNS:
            hits = sorted(set(m.group(0) for m in rx.finditer(text)))
            if hits:
                found[label] = hits
        visible = 'REVIEWERS SEE THIS' if sent else 'not sent to reviewers'
        if not found:
            print('  %-36s %-24s no link' % (name, visible))
            continue
        print('  %-36s %-24s' % (name, visible))
        for label, hits in found.items():
            for h in hits[:4]:
                print('        %-14s %s' % (label, h[:96]))
            if len(hits) > 4:
                print('        %-14s (%d more)' % (label, len(hits) - 4))

    print()
    print('=== the sentence that has to carry the location, in each manuscript ===')
    for name in ('manuscript_anonymized.docx', 'manuscript_R1R2_v1.docx'):
        p = os.path.join(PAPER, name)
        if not os.path.exists(p):
            continue
        d = docx.Document(p)
        for i, para in enumerate(d.paragraphs):
            if 'Data and Code Availability' in para.text or 'released at' in para.text:
                txt = para.text.strip()
                if txt:
                    print('  %s:' % name)
                    print('    %s' % ' '.join(txt.split())[:300])
                break
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
