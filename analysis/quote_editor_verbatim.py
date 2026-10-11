"""Put the editor's own words into the response letter, replacing the paraphrased headings.

WHAT CHANGED AND WHY IT MATTERS

The editor asked for a response "detailed (and titled as) Response to the Editor" and added the test: "I should
not have to look at your manuscript to see what you did." The letter answered all ten points and explained its own
typography, but every heading was my summary of the point rather than the point itself, because the decision
letter was not in this repository and inventing a quotation was not an option. The letter said so in a paragraph
and offered to interleave the responses into a verbatim copy if the editorial office sent one.

The letter has now been sent, so the headings can be the editor's own text and the offer can be withdrawn. Each
comment appears as a block quotation, followed by the response. That is the arrangement the advice describes: the
comment, the response, and the change, each typographically distinct, with the first now verbatim.

WHAT IS NOT INCLUDED

The letter also carries two paragraphs that are not revision requests: the two paper-award invitations, which
apply only if the lead author is a master's or doctoral student, and the request that authors accept at least two
review invitations. The awards do not apply and the reviewing commitment is already acknowledged in the opening,
so neither is reproduced as a numbered comment. Reproducing them would make the response look as though it had
answered eleven items when it answered ten.

Nothing else in the letter is rewritten. The responses, the numbers in them and the two matters of guidance are
the ones already verified.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESP = os.path.join(P, 'paper', 'Response_to_the_Editor.md')

# the editor's words, verbatim, keyed by the comment number
VERBATIM = {
    1: "Highlights are not highlights (i.e., what is unique about your research) or are too long. Keep each to "
       "about a sentence or two, which would be about 15 to 30 words. Highlight the great stuff!",
    2: "Your abstract does not highlight the specifics of your research or findings but contains too much "
       "background information. Some details of your research would be nice, for example, numbers addressing "
       "the sample, data, percentage improvement, etc. An abstract with some details helps show the impact of "
       "your research. This does not mean making the abstract longer! -- Shorter is better!; remove some of the "
       "background material and add some details of your research. To aid in this, here is one of many good "
       "articles concerning crafting an abstract https://writing.wisc.edu/handbook/assignments/"
       "writing-an-abstract-for-your-research-paper. Again, it is good to provide some specifics "
       "(e.g., sample size, dataset size, numbers from results, etc.)",
    3: "There needs to be an explicit research objective(s) stated, preferably as a separate section. This helps "
       "readers find out what the research is trying to address.",
    4: "I have questions about your dataset/sample. So, you need to explicitly provide a description of your "
       "dataset(s)/samples(s), in the manuscript, which is currently lacking.",
    5: "You must more clearly highlight your research's theoretical and practical implications; it is unclear "
       "how this research differs from existing work. There should be an explicit section addressing the "
       "discussion of results and implications.",
    6: "The manuscript requires thorough copy editing. Please keep in mind that many of the IP&M audience "
       "members are not native English speakers, so the manuscript must be accessible to them. Coherent English "
       "greatly aids in this.",
    7: "The manuscript is WAY too long; please shorten it.",
    8: "Your references need to tie this research into the computing and information science community, which is "
       "the central community of IP&M readers, reviewers, and authors. Certainly, more recent (within the last "
       "two years - in many fields, the last two months are needed!) research on this topic has been published "
       "in information science and/or computer science outlets. An academic search on the topic (using keywords "
       "from the manuscript's title) shows that there is recent work in this area. Therefore, you must update "
       "your literature review. To aid in this, here is one of many good articles concerning crafting a "
       "literature review https://writingcenter.unc.edu/tips-and-tools/literature-reviews/",
    9: "Your reference list needs tidying up, as there are references missing items or formatting issues. Please "
       "be consistent with the formatting and use a standard formatting style. IP&M uses APA for published "
       "articles if this helps.",
    10: "Please review recent IP&M articles on similar topics to get some insights on manuscript structure, "
        "presentation, and level of research.",
}

OLD_GUIDE = re.compile(
    r'\*\*How the comments are reproduced\.\*\*.*?(?=\n\n\*\*On typography\.\*\*)', re.S)
OLD_GUIDE2 = re.compile(r'\*\*On typography\.\*\*.*?(?=\n\n)', re.S)

NEW_GUIDE = ("""**How to read this response.** Each comment is reproduced below in the Editor's own words, indented
and italicised, exactly as it appears in the decision letter. My response follows it in plain text, and **bold**
marks what was changed and where. Where a change is short enough to quote, the revised manuscript text is given
directly, so that nothing in this response requires opening the manuscript to check; where a change is a new
section, its title and contents are given instead. The comments are numbered as the letter numbered them.

**On typography.** The three elements are set apart deliberately: the indented italic text is the Editor, the
plain text is my response, and the bold text and quoted or tabulated material are the manuscript. The Editor's
letter asked that the response be titled as *Response to the Editor* and that the manuscript not be needed to see
what was done, which is the reason for quoting the comments in full rather than summarising them.""")


def main():
    t = io.open(RESP, encoding='utf-8').read()
    n = 0

    # 1. the reading guide now says the comments are verbatim
    t2 = OLD_GUIDE.sub(NEW_GUIDE, t, count=1)
    if t2 != t:
        t = t2
        n += 1
        print('  the reading guide now states that the comments are the Editor\'s own words')
    t2 = OLD_GUIDE2.sub('', t, count=1)
    if t2 != t:
        t = t2
        n += 1

    # 2. insert each comment verbatim after its heading
    for num, text in sorted(VERBATIM.items()):
        m = re.search(r'^## Comment %d\.[^\n]*\n' % num, t, re.M)
        if not m:
            print('  WARNING: heading for comment %d not found' % num)
            continue
        quoted = '> *%s*\n\n' % text
        if quoted in t:
            continue
        t = t[:m.end()] + '\n' + quoted + t[m.end():]
        n += 1
    print('  comments reproduced verbatim: %d' % len(VERBATIM))

    io.open(RESP, 'w', encoding='utf-8', newline='\n').write(t)
    print()
    print('  changes: %d;  letter now %d words' % (n, len(t.split())))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
