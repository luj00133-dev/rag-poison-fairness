"""Make the anonymized build strip the title rule too, and stop it splitting the title at the colon.

TWO DEFECTS, BOTH SEEN ON PAGE ONE OF THE FILE THAT GOES TO REVIEWERS

The first is a horizontal rule under the title block. `remove_title_rule` was written because pandoc draws it as
an inline VML rectangle and the first version of the function looked for a paragraph border instead, found
nothing, reported zero and left the line on the page. It works: the named build reports ten shapes removed and
the file has none left.

The anonymized build never called it. So the file submitted for review carried the rule, and the render shows it
as a full-width dark row 215 pixels down page one. This is the same fault as the front matter that was stripped
from one build and not the other, and it was found the same way, by looking at the page rather than by trusting
that both builders do the same thing.

The second is the title itself. `with_title_block` splits the title on its first colon, so

    Adversarially Invariant Fairness Statistics: Why Aggregate Retrieval-Fairness Metrics Cannot Detect ...

became a Title reading "Adversarially Invariant Fairness Statistics" with a Subtitle carrying the second half.
Nobody asked for that split. The title is one declarative sentence whose second half is the claim, and dividing it
puts the claim in smaller type below the title, which is the opposite of what a title is for.

The split is removed and the title is set in full. The code keeps the ability to set a subtitle, from the
`subtitle` argument, rather than by guessing at a colon.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILDER = os.path.join(P, 'paper', 'build_manuscript_docx.py')
ANON = os.path.join(P, 'analysis', 'make_anonymized.py')

# the rule stripper, and a title function that does not guess at a colon
HELPER = '''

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
    hr = _re.compile(r'<w:p\\b(?:(?!</w:p>).)*?o:hr="t"(?:(?!</w:p>).)*?</w:p>', _re.S)
    rules = len(hr.findall(xml))
    xml = hr.sub('', xml)
    if borders or rules:
        with _zip.ZipFile(path, 'w', _zip.ZIP_DEFLATED) as z:
            z.writestr('word/document.xml', xml)
            for n, data in others.items():
                z.writestr(n, data)
    return borders, rules
'''


def main():
    # 1. the anonymized build strips the rule
    s = io.open(ANON, encoding='utf-8').read()
    if 'def remove_title_rule' not in s:
        s = s.replace('\ndef main(', HELPER + '\n\ndef main(', 1)
        anchor = '    n_caps = keep_table_captions_with_tables(out)\n'
        if anchor in s:
            s = s.replace(anchor, anchor +
                          '    n_b, n_r = remove_title_rule(out)\n'
                          "    print('   title rules removed %d border(s), %d rule shape(s)' % (n_b, n_r))\n", 1)
            print('  anonymized build now strips the title rule')
        else:
            print('  WARNING: the caption anchor was not found in the anonymizer')
    else:
        print('  anonymized build already strips the rule')
    io.open(ANON, 'w', encoding='utf-8', newline='\n').write(s)

    # 2. the title is no longer split at the colon
    b = io.open(BUILDER, encoding='utf-8').read()
    old = ("    parts = title.split(':', 1)\n"
           "    main = parts[0].strip()\n"
           "    sub = subtitle or (parts[1].strip() if len(parts) > 1 else '')\n")
    new = ("    # The title is set in full. An earlier version split it at its first colon, which turned one\n"
           "    # declarative title into a short title and a subtitle, moving the paper's actual claim into\n"
           "    # smaller type below the title. A subtitle is taken from the argument, not guessed from\n"
           "    # punctuation.\n"
           "    main = title.strip()\n"
           "    sub = subtitle.strip() if subtitle else ''\n")
    if old in b:
        b = b.replace(old, new, 1)
        io.open(BUILDER, 'w', encoding='utf-8', newline='\n').write(b)
        print('  the title is no longer split at the colon')
    else:
        print('  the title split was not found verbatim')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
