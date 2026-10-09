"""Targeted IP&M search on fairness, measurement and robustness, with manual curation.

Two automatic selection attempts failed in instructive ways. The first ranked by RAG keywords and
returned twelve application papers. The second inverted the weights and returned multimedia-retrieval
papers, because "retrieval" and "metric" appear throughout cross-modal hashing work that has nothing to
do with evaluation validity.

The lesson is that keyword scoring cannot separate these, because the vocabulary overlaps and the
distinction is about what the paper claims rather than what it mentions. So this does two things
instead: it queries Crossref with phrases that only appear in the relevant literature, and it prints
the candidates with their abstracts so the selection is made by reading rather than by score.
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request

MAILTO = 'lujiang12@njust.edu.cn'
ISSN = '0306-4573'
UA = 'reference-research/1.0 (mailto:%s)' % MAILTO
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

QUERIES = [
    'fairness in information retrieval',
    'fairness evaluation ranking systems',
    'algorithmic fairness measurement',
    'evaluation validity of retrieval systems',
    'bias in search engines',
    'robustness of retrieval systems',
    'data poisoning attacks retrieval',
    'trustworthy information retrieval evaluation',
    'fair ranking',
    'reproducibility of retrieval evaluation',
    'large language model bias evaluation',
    'adversarial attacks on retrieval augmented generation',
]


def get(url, tries=5):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=70) as r:
                return json.load(r)
        except Exception as e:
            if k == tries - 1:
                return {'_error': str(e)[:110]}
            time.sleep(5 * (k + 1))
    return {'_error': 'exhausted'}


def main():
    found = {}
    for q in QUERIES:
        url = ('https://api.crossref.org/journals/%s/works'
               '?query.bibliographic=%s&filter=from-pub-date:2024-01-01,type:journal-article'
               '&rows=30&select=DOI,title,author,issued,volume,issue,page,abstract'
               '&mailto=%s' % (ISSN, urllib.parse.quote(q), MAILTO))
        d = get(url)
        if '_error' in d:
            print('  [%-42s] %s' % (q[:42], d['_error']))
            continue
        items = (d.get('message') or {}).get('items') or []
        new = 0
        for it in items:
            doi = it.get('DOI')
            if not doi or doi in found:
                continue
            abs_ = re.sub(r'<[^>]+>', ' ', it.get('abstract') or '')
            title = (it.get('title') or [''])[0]
            blob = (title + ' ' + abs_).lower()
            # keep only records whose text is about fairness, measurement or adversarial evaluation
            if not re.search(r'fair\w*|bias|equit\w*|disparit\w*|poison\w*|adversari\w*|'
                             r'robust\w*|validity|measurement|evaluat\w+ (?:metric|framework|'
                             r'methodolog)|trustworth\w*', blob):
                continue
            auth = it.get('author') or []
            found[doi] = {
                'doi': doi, 'title': title,
                'year': ((it.get('issued') or {}).get('date-parts') or [[None]])[0][0],
                'first_author': ('%s %s' % (auth[0].get('given', ''),
                                            auth[0].get('family', ''))).strip() if auth else '',
                'n_authors': len(auth), 'volume': it.get('volume'),
                'issue': it.get('issue'), 'page': it.get('page'),
                'abstract': abs_.strip()[:500], 'query': q,
            }
            new += 1
        print('  [%-42s] %3d returned, %2d kept' % (q[:42], len(items), new))
        time.sleep(1)

    out = sorted(found.values(), key=lambda x: (-(x['year'] or 0), x['title']))
    path = os.path.join(P, 'results', 'ipm_targeted.json')
    json.dump(out, open(path, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print()
    print('kept %d records -> %s' % (len(out), path))
    print()
    for it in out:
        frag = re.sub(r'\s+', ' ', it['abstract'])[:150]
        print('%s  %-24s %s' % (it['year'], it['first_author'][:24], it['title'][:82]))
        print('      %s' % frag)
        print()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
