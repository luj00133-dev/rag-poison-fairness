"""Find recent IP&M articles on the paper's topics via Crossref, filtered by the journal's ISSN.

Semantic Scholar rate-limited, and its venue string is unreliable anyway. Crossref indexes publisher
deposits, so it can be filtered by ISSN directly and returns the bibliographic record the publisher
supplied rather than a name match, which is what makes it the right tool for the question "what has
this journal published on this topic".

The topics are the ones the editor's comment implies: fairness in retrieval and ranking, evaluation
and measurement validity for retrieval systems, robustness of retrieval pipelines, and
retrieval-augmented generation. Results are deduplicated and sorted by recency.
"""
import json
import time
import urllib.parse
import urllib.request

MAILTO = 'lujiang12@njust.edu.cn'
ISSN = '0306-4573'
UA = 'reference-research/1.0 (mailto:%s)' % MAILTO

TOPICS = [
    'fairness retrieval',
    'fairness ranking',
    'bias large language model',
    'retrieval augmented generation',
    'evaluation measurement retrieval',
    'robustness adversarial retrieval',
    'search result evaluation',
    'recommendation fairness',
]


def get(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:
            if k == tries - 1:
                return {'_error': str(e)[:130]}
            time.sleep(5 * (k + 1))
    return {'_error': 'exhausted'}


def main():
    found = {}
    for topic in TOPICS:
        url = ('https://api.crossref.org/journals/%s/works'
               '?query.bibliographic=%s&filter=from-pub-date:2024-01-01,type:journal-article'
               '&rows=40&select=DOI,title,author,issued,container-title,volume,issue,page,abstract'
               '&mailto=%s' % (ISSN, urllib.parse.quote(topic), MAILTO))
        d = get(url)
        if '_error' in d:
            print('  [%-32s] error: %s' % (topic[:32], d['_error']))
            continue
        items = (d.get('message') or {}).get('items') or []
        print('  [%-32s] %d records' % (topic[:32], len(items)))
        for it in items:
            doi = it.get('DOI')
            if doi and doi not in found:
                title = (it.get('title') or [''])[0]
                year = ((it.get('issued') or {}).get('date-parts') or [[None]])[0][0]
                auth = it.get('author') or []
                first = ''
                if auth:
                    a = auth[0]
                    first = '%s %s' % (a.get('given', ''), a.get('family', ''))
                found[doi] = {
                    'doi': doi, 'title': title, 'year': year, 'first_author': first.strip(),
                    'n_authors': len(auth), 'volume': it.get('volume'),
                    'issue': it.get('issue'), 'page': it.get('page'),
                    'journal': (it.get('container-title') or [''])[0],
                    'topic': topic,
                }
        time.sleep(1)

    out = sorted(found.values(), key=lambda x: (-(x['year'] or 0), x['title']))

    # Save before printing. The first run lost every record because a title containing a
    # non-console character killed the print loop before the write was reached.
    path = 'G:/keyan/projects/rag-poison-fairness/results/ipm_via_crossref.json'
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False)
    print('saved %d records to %s' % (len(out), path))

    # Printing is best-effort: the records matter, the console rendering does not.
    print()
    print('unique IP&M articles since 2024: %d' % len(out))
    print()
    for it in out:
        try:
            print('%s  %-30s %s' % (it['year'], it['first_author'][:28], it['title'][:78]))
        except Exception:
            print('%s  <title not printable>' % it['year'])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
