"""Replace the rule-removal function with one that finds the rule pandoc actually draws.

The first version looked for a paragraph border and reported zero rules removed while the line was
still on the page. Reading the raw XML showed why: pandoc emits the rule as an inline VML rectangle,

    <w:p><w:r><w:pict><v:rect style="width:0;height:1.5pt"
         o:hralign="center" o:hrstd="t" o:hr="t" /></w:pict></w:r></w:p>

so no border element exists anywhere in the document body. A search for the wrong construct returning
zero is indistinguishable from the construct being absent, which is why the check appeared to pass.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILDER = os.path.join(P, 'paper', 'build_manuscript_docx.py')

NEW = '''def remove_title_rule(path):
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
    hr = re.compile(r'<w:p\\b(?:(?!</w:p>).)*?o:hr="t"(?:(?!</w:p>).)*?</w:p>', re.S)
    rules = len(hr.findall(xml))
    xml = hr.sub('', xml)

    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('word/document.xml', xml)
        for n, data in others.items():
            z.writestr(n, data)
    return borders, rules


'''


def main():
    s = io.open(BUILDER, encoding='utf-8').read()
    i = s.find('def remove_title_rule')
    j = s.find('def counts(path)')
    if i < 0 or j < 0:
        print('ABORT: anchors not found (i=%d j=%d)' % (i, j))
        return 1
    s = s[:i] + NEW + s[j:]

    # the call site must handle two return values
    old_call = ("    n_rules = remove_title_rule(OUT)\n"
                "    print('  title rules removed       : %d' % n_rules)")
    new_call = ("    n_borders, n_rules = remove_title_rule(OUT)\n"
                "    print('  title rules removed       : %d border(s), %d rule shape(s)'\n"
                "          % (n_borders, n_rules))")
    if old_call in s:
        s = s.replace(old_call, new_call, 1)
        print('call site updated')
    else:
        print('call site not found; checking')
        m = re.search(r'.*remove_title_rule\(OUT\).*', s)
        print(m.group(0) if m else 'no call site')

    io.open(BUILDER, 'w', encoding='utf-8', newline='\n').write(s)
    print('remove_title_rule replaced')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
