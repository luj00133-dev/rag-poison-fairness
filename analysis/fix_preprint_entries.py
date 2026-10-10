"""Bring two preprint entries into line with the convention the other preprint entries follow.

WHAT THE AUDIT FOUND

Verifying volumes and page numbers against the publishers' records turned up one real inconsistency and
one false alarm.

The false alarm: the audit reported entry 15's pages as differing (984 against 18145-18170). Entry 15 is
cited as an arXiv preprint whose DOI belongs to the published EMNLP Findings version, so the comparison
was between a preprint and its proceedings version. The DOI itself was verified correct earlier.

The real inconsistency is about which version each preprint entry cites. Entries 2, 6, 13 and 22 cite
the published venue and year, which is the convention. Entries 10 and 15 instead say "arXiv preprint"
while carrying the DOI of a published version, so the citation and its identifier disagree about what
is being cited. Both are corrected to the published form, using the volume and page data from the DOI
records already retrieved.

WHY THIS MATTERS MORE THAN IT LOOKS

A reader who follows the DOI reaches the proceedings version; a reader who follows the citation text
expects a preprint. For a paper whose argument depends on what prior work measures, pointing at the
wrong version of that work is a citation defect rather than a formatting one.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

FIXES = [
    # entry 10: the DOI is the ACL 2026 long-paper version, pages 33804-33826
    ('[10] Ha, H., Zhan, Q., Kim, J., Bralios, D., Sanniboina, S., Peng, N., Chang, K.-W., Kang, '
     'D., & Ji, H. (2025). MM-PoisonRAG: Disrupting multimodal RAG with local and global poisoning '
     'attacks. arXiv preprint arXiv:2502.17832. https://doi.org/10.18653/v1/2026.acl-long.1558',
     '[10] Ha, H., Zhan, Q., Kim, J., Bralios, D., Sanniboina, S., Peng, N., Chang, K.-W., Kang, '
     'D., & Ji, H. (2026). MM-PoisonRAG: Disrupting multimodal RAG with local and global poisoning '
     'attacks. In Proceedings of the 64th Annual Meeting of the Association for Computational '
     'Linguistics (pp. 33804-33826). https://doi.org/10.18653/v1/2026.acl-long.1558'),

    # entry 15: the DOI is the EMNLP 2025 Findings version, pages 18145-18170
    ('[15] Hu, M., Wu, H., Guan, Z., Zhu, R., Guo, D., Qi, D., & Li, S. (2024). No free lunch: '
     'Retrieval-augmented generation undermines fairness in LLMs, even for vigilant users. arXiv '
     'preprint arXiv:2410.07589. https://doi.org/10.18653/v1/2025.findings-emnlp.984',
     '[15] Hu, M., Wu, H., Guan, Z., Zhu, R., Guo, D., Qi, D., & Li, S. (2025). No free lunch: '
     'Retrieval-augmented generation undermines fairness in LLMs, even for vigilant users. In '
     'Findings of the Association for Computational Linguistics: EMNLP 2025 (pp. 18145-18170). '
     'https://doi.org/10.18653/v1/2025.findings-emnlp.984'),
]


def main():
    md = io.open(MD, encoding='utf-8').read()
    applied = 0
    for old, new in FIXES:
        if old in md:
            md = md.replace(old, new, 1)
            applied += 1
            print('  fixed: %s' % old[5:70])
        else:
            print('  not found: %s' % old[5:70])
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    check = io.open(MD, encoding='utf-8').read()
    ri = check.find('## References')
    d = dict(re.findall(r'^\[(\d+)\] (.*)$', check[ri:], re.M))
    print()
    print('applied: %d of %d' % (applied, len(FIXES)))
    print()
    print('remaining entries that name a preprint while carrying a proceedings DOI:')
    n = 0
    for num, body in sorted(d.items(), key=lambda x: int(x[0])):
        if 'arXiv preprint' in body and ('10.18653' in body or '10.1145' in body):
            print('  [%s] %s' % (num, body[:110]))
            n += 1
    print('  count: %d' % n)
    print()
    print('entries citing arXiv with an arXiv DOI (correct form): %d'
          % sum(1 for b in d.values() if 'arXiv preprint' in b and '10.48550' in b))
    print('reference entries: %d   words: %d' % (len(d), len(check.split())))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
