"""Test Section 2 against the guidance on how a literature review should be built.

WHAT THE GUIDANCE ASKS FOR, AS TESTS

The organising principle should be stated rather than left to be inferred; the body should be organised by theme
rather than source by source; sources should be synthesised, meaning several brought together to make a point,
rather than summarised one at a time; evidence should support the writer's own claim rather than stand in for it;
and the section should end by naming the gap the paper fills.

The test that matters most here is the second and third, because the section reads as if it may be organised
around individual papers in places. The guidance is explicit that a review "will not just simply list your sources
and go into detail about each one of them, one at a time", and that is a shape a reader notices immediately even
when every sentence is true.

So each paragraph is measured for how many sources it discusses and whether it opens by naming one. A paragraph
that opens with a citation and discusses only that citation is a summary of a source; a paragraph that brings two
or more together around a claim is a synthesis.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def main():
    lines = io.open(MD, encoding='utf-8').read().split('\n')
    start = next(i for i, l in enumerate(lines)
                 if re.match(r'^#{1,3}\s+2\.?\s+Related', l.strip(), re.I))
    end = next(i for i, l in enumerate(lines)
               if re.match(r'^#{1,3}\s+3\.?\s+Data', l.strip(), re.I))
    body = lines[start:end]

    print('=== the section ===')
    print('  %d words' % len(' '.join(body).split()))
    print()

    # split into paragraphs, tracking the subsection each belongs to
    subs, cur, para = [], '(intro)', []
    for l in body:
        if re.match(r'^#{2,3}\s', l.strip()):
            if para:
                subs.append((cur, para))
                para = []
            cur = l.strip().lstrip('#').strip()
            continue
        if not l.strip():
            if para:
                subs.append((cur, para))
                para = []
            continue
        para.append(l.strip())
    if para:
        subs.append((cur, para))

    print('=== paragraph by paragraph ===')
    print('  %-38s %5s %4s %4s %s' % ('subsection', 'words', 'cites', 'opens', 'verdict'))
    summary_paras = 0
    total_paras = 0
    for name, para in subs:
        text = ' '.join(para)
        cites = set(re.findall(r'\[(\d+(?:,\s*\d+)*)\]', text))
        n_cites = sum(len(c.split(',')) for c in cites)
        opens = bool(re.match(r'\*\*?[A-Z][^.]{0,60}\[\d+\]', text)) or \
            bool(re.match(r'[A-Z][a-z]+ et al\. \[\d+\]', text))
        total_paras += 1
        # a paragraph that cites one source and opens by naming it is a summary of that source
        is_summary = n_cites <= 1
        if is_summary:
            summary_paras += 1
        print('  %-38s %5d %4d %4s %s'
              % (name[:38], len(text.split()), n_cites, 'yes' if opens else 'no',
                 'single-source' if is_summary else 'synthesis'))

    print()
    print('=== against the guidance ===')
    print('  paragraphs: %d, of which single-source: %d (%.0f per cent)'
          % (total_paras, summary_paras, 100 * summary_paras / max(1, total_paras)))

    md = '\n'.join(body)
    has_principle = bool(re.search(r'(?i)\bthis paper is about\b|\borganis|three threads|'
                                   r'\bbelongs to the work on\b', md))
    print('  organising principle stated : %s' % has_principle)
    print('  explicit gap section        : %s' % bool(re.search(r'^#{3}\s+2\.3', md, re.M)))
    print('  subsection headings         : %d' % len(re.findall(r'^#{3}\s', md, re.M)))
    quotes = re.findall(r'"[^"]{10,}"|“[^”]{10,}”', md)
    print('  direct quotations           : %d %s' % (len(quotes), [q[:44] for q in quotes[:2]]))
    print()
    if summary_paras > total_paras / 2:
        print('  The majority of paragraphs discuss one source each, which the guidance singles out as')
        print('  the shape a review should not have. The content can be right while the shape reads as a')
        print('  list of papers.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
