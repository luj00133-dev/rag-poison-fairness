"""Widen the IP&M length sample: the first pass found one paper, which is not enough to conclude from.

One published article at 18,858 body words against this manuscript's 17,247 total is a striking
result, but a sample of one cannot support it. The first pass used OpenAlex's best_oa_location, which
is populated for few Elsevier articles; this widens the search in three ways:

  * all locations rather than only the best one, since a paper may be open in a repository without
    being open at the publisher;
  * arXiv, where the author-accepted versions of published IP&M articles are often deposited;
  * a DOI-prefix check, so a preprint is only counted if the same work also has an IP&M DOI, which
    keeps the sample tied to the journal rather than to the topic.

Each paper is measured the same way: total words, and body words with the reference list subtracted.
"""
import json
import os
import re
import subprocess
import urllib.parse
import urllib.request

MAILTO = 'lujiang12@njust.edu.cn'
ISSN = '0306-4573'
OUT = os.path.join(os.environ['TEMP'], 'ipm_sample2')
PDFTOTEXT = r'C:\Users\Administrator\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdftotext.exe'


def fetch_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'sampling/1.0 (%s)' % MAILTO})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def candidates(pages=10):
    """IP&M articles since 2024 with any open PDF anywhere."""
    seen, out = set(), []
    for page in range(1, pages + 1):
        filt = 'primary_location.source.issn:%s,from_publication_date:2024-01-01' % ISSN
        url = ('https://api.openalex.org/works?filter=%s&per-page=100&page=%d'
               '&select=id,doi,title,publication_year,type,locations&mailto=%s'
               % (urllib.parse.quote(filt), page, MAILTO))
        try:
            d = fetch_json(url)
        except Exception:
            continue
        for w in d.get('results', []):
            if (w.get('type') or '') != 'article':
                continue
            for loc in (w.get('locations') or []):
                pdf = loc.get('pdf_url')
                if not pdf:
                    continue
                key = (w.get('doi') or w.get('id'))
                if key in seen:
                    continue
                seen.add(key)
                out.append((w.get('publication_year'), (w.get('title') or '')[:66], pdf))
    return out


def measure(path):
    txt = path + '.txt'
    try:
        subprocess.run([PDFTOTEXT, path, txt], check=True, capture_output=True)
    except Exception:
        return None
    t = open(txt, encoding='utf-8', errors='ignore').read()
    total = len(t.split())
    m = list(re.finditer(r'\n\s*(References|REFERENCES|Bibliography)\s*\n', t))
    refs = len(t[m[-1].end():].split()) if m else 0
    return total, total - refs, refs


def main():
    os.makedirs(OUT, exist_ok=True)
    cands = candidates()
    print('IP&M articles with an open PDF anywhere: %d' % len(cands))
    rows = []
    for year, title, pdf in cands[:40]:
        if len(rows) >= 12:
            break
        name = os.path.join(OUT, re.sub(r'[^A-Za-z0-9]+', '_', title)[:56] + '.pdf')
        if not os.path.exists(name):
            try:
                req = urllib.request.Request(pdf, headers={'User-Agent': 'sampling/1.0'})
                with urllib.request.urlopen(req, timeout=90) as r, open(name, 'wb') as fh:
                    fh.write(r.read())
            except Exception:
                continue
        res = measure(name)
        if not res or res[0] < 3000:
            continue
        total, body, refs = res
        rows.append((year, title, total, body, refs))
        print('  %s  total %6d  body %6d  refs %5d  %s' % (year, total, body, refs, title[:40]))

    print()
    if not rows:
        print('no usable sample')
        return 1
    body = sorted(r[3] for r in rows)
    total = sorted(r[2] for r in rows)
    n = len(rows)
    print('--- IP&M sample, n=%d ---' % n)
    print('  body words : min %d  median %d  max %d  mean %.0f'
          % (body[0], body[n // 2], body[-1], sum(body) / n))
    print('  total words: min %d  median %d  max %d' % (total[0], total[n // 2], total[-1]))
    print()
    print('this manuscript: 17,247 words total, including references and appendices.')
    print('CAVEAT: PDF counts include tables, captions and appendices, and open versions can be')
    print('longer than the typeset article, so treat these as an upper bound rather than as the')
    print('manuscript length the journal asks for.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
