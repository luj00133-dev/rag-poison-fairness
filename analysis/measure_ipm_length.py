"""Sample recent IP&M articles, fetch their open full text, and measure word counts.

"IP&M papers are about 8,000-12,000 words" was my impression, and the editor's comment that the
manuscript is far too long should be checked against the journal's real practice rather than that
impression. So this samples the journal by ISSN, downloads whatever is openly available, and counts.

Caveats that bound what the result means, and which are reported with it:

  * a PDF word count includes references, tables, figure captions and appendices, whereas a manuscript
    word count as a journal asks for usually excludes some of these. The two are therefore not directly
    comparable, so the script separates body text from the reference list where it can.
  * open-access availability is a biased sample: funded work and preprints are over-represented, and
    preprint versions are frequently longer than the typeset article.
  * the sample is small because most IP&M articles are paywalled, which is itself the reason this is
    hard to answer from the outside.
"""
import json
import os
import re
import subprocess
import urllib.parse
import urllib.request

ISSN = '0306-4573'
MAILTO = 'lujiang12@njust.edu.cn'
OUT = os.path.join(os.environ['TEMP'], 'ipm_sample')
PDFTOTEXT = r'C:\Users\Administrator\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdftotext.exe'


def fetch_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'sampling/1.0 (%s)' % MAILTO})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def collect(pages=6):
    out = []
    for page in range(1, pages + 1):
        filt = 'primary_location.source.issn:%s,from_publication_date:2024-01-01' % ISSN
        url = ('https://api.openalex.org/works?filter=%s&per-page=100&page=%d'
               '&select=id,doi,title,publication_year,type,open_access,best_oa_location&mailto=%s'
               % (urllib.parse.quote(filt), page, MAILTO))
        try:
            d = fetch_json(url)
        except Exception as e:
            print('  page %d failed: %s' % (page, e))
            continue
        for w in d.get('results', []):
            if (w.get('type') or '') != 'article':
                continue
            loc = w.get('best_oa_location') or {}
            pdf = loc.get('pdf_url')
            if pdf and pdf.lower().endswith('.pdf'):
                out.append((w.get('publication_year'), (w.get('title') or '')[:70], pdf))
    return out


def words_in_pdf(path):
    out = os.path.join(OUT, os.path.basename(path) + '.txt')
    try:
        subprocess.run([PDFTOTEXT, path, out], check=True, capture_output=True)
    except Exception as e:
        return None
    t = open(out, encoding='utf-8', errors='ignore').read()
    total = len(t.split())
    refs = 0
    m = list(re.finditer(r'\n\s*(References|REFERENCES|Bibliography)\s*\n', t))
    if m:
        refs = len(t[m[-1].end():].split())
    return total, refs


def main():
    os.makedirs(OUT, exist_ok=True)
    cands = collect()
    print('article PDFs found: %d' % len(cands))
    print()
    rows = []
    for year, title, pdf in cands[:20]:
        name = os.path.join(OUT, re.sub(r'[^A-Za-z0-9]+', '_', title)[:60] + '.pdf')
        if not os.path.exists(name):
            try:
                req = urllib.request.Request(pdf, headers={'User-Agent': 'sampling/1.0'})
                with urllib.request.urlopen(req, timeout=90) as r, open(name, 'wb') as fh:
                    fh.write(r.read())
            except Exception as e:
                print('  download failed: %s (%s)' % (title[:40], str(e)[:50]))
                continue
        res = words_in_pdf(name)
        if not res:
            continue
        total, refs = res
        rows.append((year, title, total, total - refs, refs))
        print('%s  total %6d   body %6d   refs %5d  %s'
              % (year, total, total - refs, refs, title[:44]))

    if rows:
        body = sorted(r[3] for r in rows)
        n = len(body)
        print()
        print('--- body word counts, n=%d ---' % n)
        print('  min %d   median %d   max %d' % (body[0], body[n // 2], body[-1]))
        print('  mean %.0f' % (sum(body) / n))
        print()
        print('CAVEAT: these include tables, figure captions and appendices, and open-access')
        print('versions are often longer than the typeset article. Treat them as an upper bound on')
        print('what the journal prints, not as the manuscript word count it asks authors for.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
