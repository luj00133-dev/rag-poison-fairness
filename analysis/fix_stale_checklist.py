"""Answer precisely what the two missing things are, and fix a stale file found while looking.

THE TWO THINGS

The first is the decision letter itself, as the editor wrote it. The response letter answers its ten points using
my own headings, and says so in a paragraph of its own, because the letter is not in this repository. Only
fragments of it survive here, inside scripts: one script quotes "I should not have to look at your manuscript",
another has "WAY too long", a third has the highlights word range. Those fragments were typed into the scripts
when they were read, and none of them is the full text.

What is wanted is the body of the decision email: the ten numbered comments in the editor's own words. With it,
the headings in the response become quotations and the letter satisfies the requirement that it be self-contained,
which is the one requirement of that kind it currently cannot meet. Without it, the response says the headings are
summaries and offers to interleave the responses into a verbatim copy if the editorial office sends one.

The second is three papers, and the reason is narrower than it sounds. One sentence in Section 2.3 used to quote
them and now paraphrases them:

    Second, the limitations the fairness defenses report are of the same kind rather than different ones: each
    of these works concludes that its defense needs further development before it can be relied on, and each
    states that as a direction for future work rather than as a result [4, 16, 6].

    [4]  Wang, Zhu, Qin, Gao, Zhou. Bias amplification in RAG: Poisoning knowledge retrieval to steer LLMs.
         IEEE TDSC 23(5):11033-11050, 2025.
    [16] Mohanty, Patel, Yuvaraj, Chaudhary, Singhania. TriShieldRAG: 3 rings, one blind spot in layered
         defenses for retrieval-augmented generation. arXiv:2607.23838, 2026.
    [6]  Wu, Li, Wu, Tao, Fang. Does RAG introduce unfairness in LLMs? Evaluating fairness in
         retrieval-augmented generation systems. COLING 2025, pp. 10021-10036.

The sentence now asserts that claim in the paper's own voice rather than borrowing theirs, so it must be true of
all three. Reading the three abstracts is enough to settle it. The change was made without checking because those
papers are not reachable from here, and the earlier version quoted them, so the quotations were evidence that
somebody had read them; the paraphrase rests on that.

THE STALE FILE FOUND WHILE LOOKING

paper/SUBMISSION_CHECKLIST.txt still names manuscript_R1R2_v1.docx as the manuscript and
supplementary_data.zip as the supplementary material. Both are the named versions and the journal reviews double
anonymized, so following that file would upload the author's name and the repository URL to every reviewer. It
also gives a size for a file that has since changed.

It is replaced by a pointer to paper/WHAT_TO_UPLOAD.md, which is maintained and which a check reads. A stale
instruction file is worse than none, because it looks authoritative and it was right when it was written.
"""
import io
import os

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
OLD = os.path.join(PAPER, 'SUBMISSION_CHECKLIST.txt')

NEW = """Submission file mapping
=======================

This file used to list the upload slots and is no longer maintained, because it named the wrong files.

What it said, and why it was wrong: it named manuscript_R1R2_v1.docx as the manuscript and
supplementary_data.zip as the supplementary material. Both are the named versions, and this journal reviews
double anonymized, so following it would have sent the author's name and the repository URL to every reviewer.
It was correct when written and became wrong when the review model was confirmed, which is the failure mode of
any instruction file that nothing checks.

The maintained list is paper/WHAT_TO_UPLOAD.md. It states which six files go in, which three must not, what each
one is built from, and the order to do things in before uploading. A pre-submission check reads the package it
describes, so a file it names that is missing or mis-anonymised fails a check rather than being discovered at the
upload page.

Briefly, for the double anonymized review this journal uses:

    manuscript_anonymized.docx              the manuscript
    title_page.docx                         not sent to reviewers
    cover_letter.docx                       not sent to reviewers
    highlights.docx
    Response_to_the_Editor.docx
    supplementary_data_anonymized.zip       repository location withheld

not to be uploaded: manuscript_R1R2_v1.docx, supplementary_data.zip, and manuscript_B_adaptive_v1.docx, which is a
different paper that shares this repository.

Harvest, 2026.
"""


def main():
    if os.path.exists(OLD):
        s = io.open(OLD, encoding='utf-8', errors='ignore').read()
        print('replacing %s (%d characters)' % (os.path.basename(OLD), len(s)))
        print('  it named manuscript_R1R2_v1.docx: %s' % ('manuscript_R1R2_v1.docx' in s))
        print('  it named supplementary_data.zip : %s' % ('supplementary_data.zip' in s))
    io.open(OLD, 'w', encoding='utf-8', newline='\n').write(NEW)
    print('written; it now points at WHAT_TO_UPLOAD.md')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
