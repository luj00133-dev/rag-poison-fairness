"""Fetch abstracts for the six proposed IP&M citations, so no claim is written from a title alone.

A title tells you the topic, not the finding. Writing "X et al. show that fairness metrics fail under
Y" on the strength of a title would be inventing a result, which is the failure mode this project has
already recorded once. So each abstract is fetched before anything is written about it, and where an
abstract cannot be retrieved the citation is proposed with its topic stated and no claim attached.

OpenAlex indexes abstracts as an inverted index, which has to be reassembled into word order. The
PowerShell parse of that structure failed, so this reads it in Python where a dict of word to positions
is straightforward.
"""
import json
import os
import re
import time
import urllib.request

MAILTO = 'lujiang12@njust.edu.cn'
UA = 'reference-research/1.0 (mailto:%s)' % MAILTO
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(P, 'results', 'ipm_citations_with_abstracts.json')


def get(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:
            if k == tries - 1:
                return {'_error': str(e)[:110]}
            time.sleep(4 * (k + 1))
    return {'_error': 'exhausted'}


def rebuild(inv):
    """OpenAlex stores an abstract as {word: [positions]}; turn it back into a sentence."""
    if not inv:
        return ''
    pairs = []
    for word, positions in inv.items():
        for p in positions:
            pairs.append((int(p), word))
    pairs.sort()
    return ' '.join(w for _, w in pairs)


def main():
    path = os.path.join(P, 'results', 'ipm_citations_proposed.json')
    recs = json.load(open(path, encoding='utf-8'))
    print('records to enrich: %d' % len(recs))
    print()
    out = []
    for r in recs:
        d = get('https://api.openalex.org/works/doi:%s?mailto=%s' % (r['doi'], MAILTO))
        ab, extra = '', {}
        if '_error' not in d:
            ab = rebuild(d.get('abstract_inverted_index'))
            extra = {
                'openalex_id': (d.get('id') or '').replace('https://openalex.org/', ''),
                'cited_by': d.get('cited_by_count'),
                'oa_url': ((d.get('best_oa_location') or {}) or {}).get('pdf_url'),
                'type': d.get('type'),
                'concepts': [c.get('display_name') for c in (d.get('concepts') or [])[:6]],
            }
        rec = dict(r)
        rec.update(extra)
        rec['abstract_full'] = ab
        out.append(rec)
        status = 'abstract %d chars' % len(ab) if ab else 'NO ABSTRACT'
        print('  %-52s %s' % (r['title'][:52], status))
        time.sleep(2)

    json.dump(out, open(OUT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print()
    print('saved -> %s' % OUT)
    print()
    for r in out:
        print('=' * 76)
        print('%s (%s)' % (r['title'], r['year']))
        print('  %s' % '; '.join(r['authors']))
        print('  IP&M %s(%s), %s   doi:%s' % (r['volume'], r['issue'], r['page'], r['doi']))
        if r.get('concepts'):
            print('  concepts: %s' % ', '.join(r['concepts']))
        ab = re.sub(r'\s+', ' ', r.get('abstract_full') or '')
        print('  %s' % (ab[:520] if ab else '(no abstract available)'))
        print()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
