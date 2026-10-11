"""Exclude the editor's quoted words from the tests that judge the author's own writing.

TWO FAILURES THAT APPEARED THE MOMENT THE COMMENTS WERE QUOTED

Rules 2 and 7 are about how the author writes: is the tone non-confrontational, does each response open with a
direct answer. Both tests ran over the whole letter. While the comments appeared as my paraphrased headings that
was harmless, because the headings were short and mine. Now that each comment is reproduced in the editor's own
words, the tests read his text as though it were mine:

  rule 2  flagged the word "clearly", which occurs in Comment 5: "You must more clearly highlight your research's
          theoretical and practical implications". That is the editor asking for something, not the author being
          defensive.
  rule 7  reported that 2 of 17 responses open with a direct answer, down from 8 of 16. The count fell because the
          position after each heading is now the block quotation, so the test was reading the editor's sentence
          and asking whether it begins with "Yes" or "Done".

Both are the same fault as the four earlier ones: a pattern reading text it was not written for and reporting the
mismatch as a finding about the artefact. The tests now skip block quotations entirely, which is the correct
scope, because the rules govern the author's writing and the quotations are the editor's.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIT = os.path.join(P, 'analysis', 'audit_response_against_rules.py')


def main():
    s = io.open(AUDIT, encoding='utf-8').read()
    n = 0

    # a version of the letter with the editor's quotations removed, for the tests about the author's writing
    anchor = "    t = io.open(RESP, encoding='utf-8').read()\n"
    add = anchor + (
        "    # The rules about tone and about opening with a direct answer govern the author's writing. Once the\n"
        "    # comments are quoted in the editor's own words, a test over the whole letter reads his text as\n"
        "    # though it were the author's: rule 2 flagged \"more clearly highlight\" from Comment 5, and rule 7\n"
        "    # counted his sentences as responses that failed to open with \"Done\".\n"
        "    mine = '\\n'.join(l for l in t.split('\\n') if not l.lstrip().startswith('>'))\n")
    if anchor in s and 'mine = ' not in s:
        s = s.replace(anchor, add, 1)
        n += 1
        print('  the letter is now filtered for the tests about the author\'s writing')

    # rule 2 reads only the author's text
    s = s.replace("    sentences = re.split(r'(?<=[.!?])\\s+', t)",
                  "    sentences = re.split(r'(?<=[.!?])\\s+', mine)", 1)
    # rule 3 likewise, since an apology in a quotation is not the author's
    s = s.replace("r'thank you for (?:pointing|noting))\\b', t)",
                  "r'thank you for (?:pointing|noting))\\b', mine)", 1)
    # rule 7 skips the quotation after each heading
    old7 = "    firsts = re.findall(r'Comment\\s+\\d+[^\\n]*\\n+(.{0,90})', t, re.S)"
    new7 = ("    # skip the block quotation that now follows each heading, so the test reads the response\n"
            "    firsts = []\n"
            "    for _m in re.finditer(r'Comment\\s+\\d+[^\\n]*\\n((?:[^\\n]*\\n){0,6})', t):\n"
            "        _blk = _m.group(1)\n"
            "        _resp = [l for l in _blk.split('\\n')\n"
            "                 if l.strip() and not l.lstrip().startswith('>')]\n"
            "        firsts.append(_resp[0] if _resp else '')")
    if old7 in s:
        s = s.replace(old7, new7, 1)
        n += 1
        print('  rule 7 now reads the response rather than the quotation')

    io.open(AUDIT, 'w', encoding='utf-8', newline='\n').write(s)
    print('  corrections: %d' % n)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
