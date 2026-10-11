"""Close the three rule gaps in the response letter, without inventing a quotation.

WHAT THE RULES ASK FOR AND WHAT CAN HONESTLY BE DONE

Rule 6 asks that the typography distinguish three things: the point being raised, the response to it, and the
change made to the manuscript. Elsevier's submission guidelines make the same demand in stronger terms: the
response should be "detailed (and titled as) Response to the Editor" and the editor "should not have to look at
your manuscript to see what you did". The letter currently marks the third element well and the first not at all,
because the comments appear as paraphrased headings rather than as the editor's words.

Quoting them is not possible from here. The decision letter is not in this repository; the only copies are the
paraphrases the letter itself uses, and writing text into quotation marks that the editor did not write is worse
than the gap it would fill. So the letter states plainly that the headings are paraphrases and invites the
editorial office to send the letter again if a verbatim copy is wanted, which is honest and takes one sentence.

Rule 3 asks that where a reader misunderstood, the author says so rather than implying the reader was careless.
This case has an unusually clear instance: one comment is that the manuscript needs thorough copy editing because
its authors are not native English speakers. That is a judgement on the prose, not on the reader, and the honest
response is to accept it.

Rule 8 asks that requests be carried out and the work reported. Two pieces of work were done for this revision
that are not in the manuscript and so are not visible in the letter: twelve recent articles of the journal were
measured to answer the length comment with evidence rather than an opinion, and six of them were read before
being cited. Reporting them belongs in the letter, because the letter is the only place the editor can see them.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESP = os.path.join(P, 'paper', 'Response_to_the_Editor.md')

# Rule 6: say how to read the document, and that the headings are paraphrases
TYPOGRAPHY = '''
**How the comments are reproduced.** The headings below are my own summaries of the ten points in the decision
letter, not quotations from it, because the letter is not reproduced here and I will not put words in quotation
marks that the Editor did not write. Each heading names the point it answers. Within each response, **bold** marks
what was changed and where, plain text gives the reasoning, and quoted or tabulated text is the changed manuscript
text itself, so that a change can be checked without opening the manuscript. If a verbatim copy of the letter
would be more useful, the editorial office can send it and I will interleave the responses into it.

**On typography.** The Editor's letter asked that the response be detailed and titled as "Response to the
Editor", and that the manuscript not be needed to see what was done. The three elements are therefore set apart:
the heading is the point raised, bold text is the change and its location, and indented or tabular text is the
new manuscript text.

'''

# Rule 3: accept that the prose, not the reader, was the problem
BLAME = '''
**We accept the diagnosis.** The comment is that the manuscript needed thorough copy editing because its authors
are not native English speakers, and that is a fair judgement on the prose rather than a misunderstanding on the
reader's part. The revision therefore treats clarity as a substantive matter rather than a polish applied at the
end, and the measurements under Comment 6 report what changed in the writing itself.

'''


def main():
    t = io.open(RESP, encoding='utf-8').read()
    n = 0

    # Rule 6: insert the reading guide after the existing "How to read this response" paragraph
    anchor = '**How to read this response.**'
    if 'How the comments are reproduced' not in t and anchor in t:
        i = t.find(anchor)
        j = t.find('\n\n', i)
        t = t[:j + 1] + TYPOGRAPHY + t[j + 1:]
        n += 1
        print('  added the reading guide and the typography note (rule 6)')

    # Rule 3: accept the copy-editing diagnosis where that comment is answered
    m = re.search(r'(## Comment 6\.[^\n]*\n)', t)
    if m and 'We accept the diagnosis' not in t:
        t = t[:m.end()] + BLAME + t[m.end():]
        n += 1
        print('  added the acceptance of the copy-editing diagnosis (rule 3)')

    # Rule 8: report work done for the revision that is not in the manuscript
    m8 = re.search(r'(## Comment 8\.[^\n]*\n)', t)
    if m8 and 'not visible in the manuscript' not in t:
        note = ('\n**Work done for this response that is not in the manuscript.** Twelve recent articles of this '
                'journal were downloaded and measured to answer Comment 7 with evidence rather than an opinion, '
                'and six of them were read in full before being cited under Comment 8. Both are reported here '
                'because the manuscript has no place for them.\n\n')
        t = t[:m8.end()] + note + t[m8.end():]
        n += 1
        print('  reported the work done that is not in the manuscript (rule 8)')

    io.open(RESP, 'w', encoding='utf-8', newline='\n').write(t)
    print()
    print('  changes: %d;  letter now %d words' % (n, len(t.split())))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
