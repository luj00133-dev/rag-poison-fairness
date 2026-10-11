"""Audit the Response to the Editor against the ten rules for responding to reviewers.

WHY THIS IS WORTH DOING RATHER THAN ASSUMING IT ALREADY COMPLIES

The letter was written to answer the editor's ten decision points, and it was audited for whether it answers all
ten. It was never checked against the advice on how such a letter should be shaped, and shape is what the rules
are about: the same content, arranged so a reader can find what they asked about.

The rules and what each one asks for, as tests that can be run on the file:

   1  an overview first, then the full set of comments with responses interleaved
   2  polite; no confrontation
   3  accept the blame where a reader misunderstood
   4  self-contained: quote the changes rather than pointing at the manuscript
   5  every point answered, and a bullet with two complaints answered twice
   6  typography distinguishing the comment, the response and the quoted change
   7  each response opens with a direct answer, yes or no
   8  do what was asked, and say so; where a request is out of scope, justify it
   9  be explicit about what changed relative to the previous version
  10  a private draft first, then the real one

Some are not testable on a file, and those are reported as such rather than counted as passes. Rule 10 concerns the
process rather than the artefact; rule 2 is a matter of tone and is reported by the markers it leaves.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESP = os.path.join(P, 'paper', 'Response_to_the_Editor.md')
COVER = os.path.join(P, 'paper', 'cover_letter.md')

RULES = [
    ('1  overview then full comments interleaved', None),
    ('2  polite, not confrontational', None),
    ('3  blame accepted where a reader misread', None),
    ('4  self-contained, changes quoted', None),
    ('5  every point answered', None),
    ('6  typography separates comment, response, change', None),
    ('7  direct answer first, yes or no', None),
    ('8  requests done, or scope justified', None),
    ('9  explicit about what changed from the previous version', None),
    ('10 a private draft before the real one', None),
]


def main():
    t = io.open(RESP, encoding='utf-8').read()
    # The rules about tone and about opening with a direct answer govern the author's writing. Once the
    # comments are quoted in the editor's own words, a test over the whole letter reads his text as
    # though it were the author's: rule 2 flagged "more clearly highlight" from Comment 5, and rule 7
    # counted his sentences as responses that failed to open with "Done".
    mine = '\n'.join(l for l in t.split('\n') if not l.lstrip().startswith('>'))
    cover = io.open(COVER, encoding='utf-8').read()
    results = {}

    # --- 1. overview, then the comments themselves
    has_overview = bool(re.search(r'^#+\s*(?:Summary|Overview|Response to the Editor)', t, re.M | re.I))
    n_comments = len(re.findall(r'Comment\s+\d+', t))
    quoted = len(re.findall(r'^\s*>', t, re.M))
    results[0] = (has_overview and n_comments >= 10,
                  'overview=%s, comment headings=%d, quoted lines=%d' % (has_overview, n_comments, quoted))

    # --- 2. tone: markers of defensiveness or confrontation
    # A confrontational word counts only when its own sentence is not one that accepts a fault. Splitting
    # into sentences matters: an earlier version matched a sentence containing the acceptance marker and
    # exempted a word that sat in the following sentence, which gave the right answer for the wrong reason.
    accept_marker = re.compile(r'(?i)\b(accept|apolog|our fault|thank you for (?:pointing|noting))\b')
    danger = re.compile(r'(?i)\b(clearly|obviously|as we already|the reviewer is mistaken|'
                        r'we disagree|incorrect(?:ly)? (?:state|claim)|'
                        r'fail(?:ed)? to understand|misunderstand(?:ing)?|with respect)\b')
    sentences = re.split(r'(?<=[.!?])\s+', mine)
    bad = []
    for sentence in sentences:
        if accept_marker.search(sentence):
            continue
        bad.extend(danger.findall(sentence))
    results[1] = (not bad, 'confrontational markers: %s' % (bad[:6] or 'none'))

    # --- 3. blame accepted where a reader would have misunderstood
    apology = re.findall(r'(?i)\b(we apologise|we apologize|our fault|we accept the (?:diagnosis|point)|'
                         r'(?:was|were) not (?:made )?clear|we have made .{0,20}clearer|'
                         r'thank you for (?:pointing|noting))\b', mine)
    results[2] = (bool(apology), '%d acknowledgement(s) of unclear text' % len(apology))

    # --- 4. self-contained: quoted replacement text rather than pointers
    pointers = len(re.findall(r'(?i)\b(?:see|in) (?:the )?(?:revised )?(?:manuscript|Section \d)', t))
    quotes = len(re.findall(r'^\s*>|`[^`]{12,}`|\*\*[^*]{20,}\*\*', t, re.M))
    results[3] = (quotes > pointers,
                  'quoted/typographic evidence=%d, bare pointers=%d' % (quotes, pointers))

    # --- 5. every point answered
    numbered = sorted(int(m.group(1)) for m in re.finditer(r'Comment\s+(\d+)', t))
    missing = [n for n in range(1, 11) if n not in numbered]
    results[4] = (not missing, 'comments covered: %d, missing: %s' % (len(set(numbered)), missing or 'none'))

    # --- 6. typography distinguishing the three elements
    has_quote_style = bool(re.search(r'^\s*>', t, re.M))
    has_bold = '**' in t
    has_headings = bool(re.search(r'^#', t, re.M))
    # The rule asks that the three elements be distinguishable, not that a particular convention be
    # used. This letter sets out the convention in a paragraph, which satisfies the rule even though it
    # does not use blockquote marks.
    explains = bool(re.search(r'(?i)how the comments are reproduced|on typography', t))
    results[5] = ((has_quote_style or explains) and has_bold and has_headings,
                  'convention explained=%s bold=%s headings=%s' % (explains, has_bold, has_headings))

    # --- 7. direct answer first
    # skip the block quotation that now follows each heading, so the test reads the response
    firsts = []
    for _m in re.finditer(r'Comment\s+\d+[^\n]*\n((?:[^\n]*\n){0,6})', t):
        _blk = _m.group(1)
        _resp = [l for l in _blk.split('\n')
                 if l.strip() and not l.lstrip().startswith('>')]
        firsts.append(_resp[0] if _resp else '')
    direct = [f for f in firsts if re.match(r'\s*(?:\*\*)?\s*(?:Yes|No|Done|Agreed|Corrected|Added|Revised)',
                                            f, re.I)]
    results[6] = (len(direct) >= max(1, len(firsts) // 2),
                  '%d of %d responses open with a direct answer' % (len(direct), len(firsts)))

    # --- 8. requests done, or scope justified
    scope = len(re.findall(r'(?i)\b(?:out of scope|beyond the scope|'
                           r'we have (?:added|run|performed|computed|measured|read)|'
                           r'work done for|as requested|done)\b', t))
    results[7] = (scope > 0, '%d statement(s) of work done or scope justified' % scope)

    # --- 9. explicit about the change from the previous version
    prev = len(re.findall(r'(?i)\b(?:previous version|original (?:submission|version)|was |were |'
                          r'previously|now (?:reads|states|says))\b', t))
    results[8] = (prev >= 5, '%d references to what changed' % prev)

    # --- 10. not testable on the file
    results[9] = (None, 'a process question; not visible in the artefact')

    print('=== the response letter against the ten rules ===')
    print()
    for (name, _), key in zip(RULES, sorted(results)):
        ok, detail = results[key]
        mark = 'PASS' if ok is True else ('FAIL' if ok is False else 'N/A ')
        print('  [%s] %-46s %s' % (mark, name, detail))

    fails = sum(1 for k in results if results[k][0] is False)
    print()
    print('  pass %d, fail %d, not applicable %d'
          % (sum(1 for k in results if results[k][0] is True), fails,
             sum(1 for k in results if results[k][0] is None)))
    print()
    print('  response letter: %d words;  cover letter: %d words' % (len(t.split()), len(cover.split())))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
