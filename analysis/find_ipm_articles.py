"""Find recent IP&M articles with open-access full text, so their word counts can be measured.

The question the editor's comment raises is what length IP&M expects, and the defensible answer comes
from the journal's own recent papers rather than from a general impression. This queries OpenAlex
filtered to the journal by ISSN, which is a reliable filter because it identifies the venue rather
than matching a name string, and returns candidates whose full text is openly available.
"""
import json
import urllib.parse
import urllib.request

ISSN = '0306-4573'          # Information Processing & Management
MAILTO = 'lujiang12@njust.edu.cn'


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'reference-check/1.0 (%s)' % MAILTO})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def main():
    filt = 'primary_location.source.issn:%s,from_publication_date:2025-01-01' % ISSN
    url = ('https://api.openalex.org/works?filter=%s'
           '&per-page=50&select=id,doi,title,publication_year,type,open_access,'
           'best_oa_location,primary_location&mailto=%s'
           % (urllib.parse.quote(filt), MAILTO))
    d = fetch(url)
    results = d.get('results', [])
    print('IP&M works since 2025 returned: %d (of %s total)'
          % (len(results), d.get('meta', {}).get('count')))

    oa = []
    for w in results:
        loc = w.get('best_oa_location') or {}
        pdf = loc.get('pdf_url')
        if pdf:
            oa.append((w.get('publication_year'), (w.get('title') or '')[:80],
                       w.get('type'), pdf))
    print('with an open-access PDF: %d' % len(oa))
    print()
    for year, title, typ, pdf in oa[:15]:
        print('%s  %-12s %s' % (year, typ, title))
        print('     %s' % pdf)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
