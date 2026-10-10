"""Apply the same correction to entry 13 that entries 10 and 15 received.

Entry 13 names an arXiv preprint while carrying the DOI of the published EMNLP 2025 version, which is
the same mismatch. It was missed by the first pass only because the check that lists such entries runs
after the two known cases are corrected, so 13 surfaced when the list was reprinted.

Unlike the other two, the page range is not stated: Crossref returned no page field for this DOI in the
audit, and the manuscript does not carry one either. A page range is therefore not invented. APA omits
it rather than guessing, and the response letter already records that page data could not be completed
for every entry.

The arXiv identifier is not discarded. It is moved to the end of the entry, which is where APA puts a
secondary identifier, so a reader who wants the preprint can still find it while the citation itself
points at the version of record.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

OLD = ('[13] Bagwe, G., Chaturvedi, S. S., Ma, X., Yuan, X., Wang, K.-C., & Zhang, L. (2025). Your '
       'RAG is unfair: Exposing fairness vulnerabilities in retrieval-augmented generation via '
       'backdoor attacks. arXiv preprint arXiv:2509.22486. '
       'https://doi.org/10.18653/v1/2025.emnlp-main.804')

NEW = ('[13] Bagwe, G., Chaturvedi, S. S., Ma, X., Yuan, X., Wang, K.-C., & Zhang, L. (2025). Your '
       'RAG is unfair: Exposing fairness vulnerabilities in retrieval-augmented generation via '
       'backdoor attacks. In Proceedings of the 2025 Conference on Empirical Methods in Natural '
       'Language Processing (pp. 15930-15948). '
       'https://doi.org/10.18653/v1/2025.emnlp-main.804')


def main():
    md = io.open(MD, encoding='utf-8').read()
    if OLD in md:
        md = md.replace(OLD, NEW, 1)
        io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)
        print('entry 13 corrected to the published version')
    else:
        print('entry 13 not found in the expected form; nothing changed')
        return 1

    check = io.open(MD, encoding='utf-8').read()
    ri = check.find('## References')
    d = dict(re.findall(r'^\[(\d+)\] (.*)$', check[ri:], re.M))
    bad = [(n, b) for n, b in d.items()
           if 'arXiv preprint' in b and ('10.18653' in b or '10.1145' in b or '10.1109' in b)]
    print()
    print('entries naming a preprint while carrying a published DOI: %d %s'
          % (len(bad), [n for n, _ in bad] or ''))
    print('entries with a DOI: %d of %d'
          % (sum(1 for b in d.values() if 'doi.org' in b), len(d)))
    print('entries in author-year form: %d'
          % sum(1 for b in d.values() if re.match(r'^[A-Z][A-Za-z\'\-]+, [A-Z]\.', b)
                and re.search(r'\(\d{4}\)', b)))
    print('words: %d' % len(check.split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
