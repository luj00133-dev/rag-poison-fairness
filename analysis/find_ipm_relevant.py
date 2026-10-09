"""Find recent IP&M articles relevant to this paper, now that external access works.

This is the task that failed twice. The venue filters in the available literature tools returned
unrelated high-citation work, and topic queries returned noise, so Comment 8 was reported as
incomplete. With direct network access the approach can be different: query Semantic Scholar's API
with an explicit venue filter and check the returned venue string per record, and query OpenAlex by
the journal's ISSN so the venue is identified by identifier rather than by a name match.

What is wanted is specific: recent information-science work on fairness in retrieval and ranking
evaluation, on measurement validity for retrieval systems, and on robustness evaluation of retrieval
pipelines. Those are the communities the editor says the paper must speak to, and the deficiency
identified earlier is venue rather than recency.
"""
import json
import time
import urllib.parse
import urllib.request

MAILTO = 'lujiang12@njust.edu.cn'
UA = 'Mozilla/5.0 (compatible; reference-research/1.0; %s)' % MAILTO


def get(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:
            if k == tries - 1:
                return {'_error': str(e)[:120]}
            time.sleep(4 * (k + 1))
    return {'_error': 'exhausted'}


QUERIES = [
    'fairness evaluation retrieval systems measurement',
    'fairness ranking information retrieval metrics',
    'retrieval augmented generation fairness bias',
    'evaluation validity information retrieval',
    'robustness evaluation retrieval pipeline adversarial',
]


def semantic_scholar():
    print('=== Semantic Scholar, venue-filtered to IP&M ===')
    found = []
    for q in QUERIES:
        url = ('https://api.semanticscholar.org/graph/v1/paper/search'
               '?query=%s&limit=100&fields=title,venue,year,abstract,externalIds,citationCount'
               % urllib.parse.quote(q))
        d = get(url)
        if '_error' in d:
            print('  [%s] error: %s' % (q[:34], d['_error']))
            continue
        papers = d.get('data') or []
        hits = [p for p in papers
                if p.get('venue') and 'Information Processing' in p['venue']
                and (p.get('year') or 0) >= 2023]
        print('  [%-34s] %3d returned, %d IP&M since 2023' % (q[:34], len(papers), len(hits)))
        for p in hits:
            found.append(p)
        time.sleep(3)
    seen, uniq = set(), []
    for p in found:
        k = p.get('title', '').lower()[:60]
        if k not in seen:
            seen.add(k)
            uniq.append(p)
    print()
    print('unique IP&M hits: %d' % len(uniq))
    for p in sorted(uniq, key=lambda x: -(x.get('citationCount') or 0)):
        print('  %s  %s' % (p.get('year'), p.get('title')[:88]))
        print('     cites %-5s doi %s' % (p.get('citationCount'),
                                          (p.get('externalIds') or {}).get('DOI', '-')))
    return uniq


def main():
    ss = semantic_scholar()
    with open('G:/keyan/projects/rag-poison-fairness/results/ipm_candidates.json', 'w',
              encoding='utf-8') as fh:
        json.dump(ss, fh, indent=1, ensure_ascii=False)
    print()
    print('saved %d candidates' % len(ss))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
