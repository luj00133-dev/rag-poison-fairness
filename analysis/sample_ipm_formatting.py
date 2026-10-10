"""Download recent IP&M articles and extract what their formatting actually looks like.

WHY SAMPLE THE PUBLISHED ARTICLES RATHER THAN ONLY THE TEMPLATE

The template states the requirements, but it is a document about formatting rather than an example of
the finished thing, and the two can differ: a template cannot show how much space a heading gets above
it, whether a systematic review runs to eight pages or twenty, or how tables are numbered in practice.

A previous pass sampled twelve recent IP&M articles and measured their length. This one reuses the same
route, querying the journal by ISSN through Crossref, and measures the formatting features the template
specifies, so the template's claims can be checked against published practice rather than taken on
trust.
"""
import io
import json
import os
import re
import subprocess
import urllib.parse
import urllib.request

MAILTO = 'lujiang12@njust.edu.cn'
ISSN = '0306-4573'
UA = 'format-sample/1.0 (mailto:%s)' % MAILTO
OUT = os.path.join(os.environ['TEMP'], 'ipm_format_sample')
PDFTOTEXT = r'C:\Users\Administrator\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdftotext.exe'


def fetch_json(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:
            if k == tries - 1:
                return {'_error': str(e)[:110]}
    return {'_error': 'exhausted'}


def candidates(pages=8):
    seen, out = set(), []
    for page in range(1, pages + 1):
        filt = 'primary_location.source.issn:%s,from_publication_date:2025-01-01' % ISSN
        url = ('https://api.openalex.org/works?filter=%s&per-page=100&page=%d'
               '&select=id,doi,title,publication_year,type,locations&mailto=%s'
               % (urllib.parse.quote(filt), page, MAILTO))
        d = fetch_json(url)
        if '_error' in d:
            continue
        for w in d.get('results', []):
            if (w.get('type') or '') != 'article':
                continue
            for loc in (w.get('locations') or []):
                pdf = loc.get('pdf_url')
                if not pdf:
                    continue
                key = w.get('doi') or w.get('id')
                if key in seen:
                    continue
                seen.add(key)
                out.append((w.get('publication_year'), (w.get('title') or '')[:70], pdf))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    cands = candidates()
    print('IP&M articles since 2025 with an open PDF: %d' % len(cands))
    print()

    got = []
    for year, title, pdf in cands[:30]:
        if len(got) >= 8:
            break
        name = os.path.join(OUT, re.sub(r'[^A-Za-z0-9]+', '_', title)[:54] + '.pdf')
        if not os.path.exists(name):
            try:
                req = urllib.request.Request(pdf, headers={'User-Agent': UA})
                with urllib.request.urlopen(req, timeout=90) as r, open(name, 'wb') as fh:
                    fh.write(r.read())
            except Exception:
                continue
        txt = name + '.txt'
        try:
            subprocess.run([PDFTOTEXT, name, txt], check=True, capture_output=True)
        except Exception:
            continue
        t = io.open(txt, encoding='utf-8', errors='ignore').read()
        if len(t.split()) < 3000:
            continue
        got.append((year, title, t))
        print('  got: %-64s %6d words' % (title[:64], len(t.split())))

    print()
    print('=== formatting features measured in the published articles ===')
    n = len(got)
    if not n:
        print('  no usable sample')
        return 1

    def share(pred):
        return sum(1 for _y, _t, t in got if pred(t))

    feats = [
        ('numbered section headings ("1. Introduction")',
         lambda t: bool(re.search(r'^\s*1\.\s+Introduction', t, re.M | re.I))),
        ('un-numbered section headings',
         lambda t: bool(re.search(r'^\s*Introduction\s*$', t, re.M | re.I))),
        ('"1. Introduction" and "2." both present',
         lambda t: bool(re.search(r'^\s*2\.', t, re.M))),
        ('keyword list present',
         lambda t: bool(re.search(r'^\s*Keywords?\b', t, re.M | re.I))),
        ('abstract as a labelled block',
         lambda t: bool(re.search(r'^\s*A\s*B\s*S\s*T\s*R\s*A\s*C\s*T', t, re.M))
         or bool(re.search(r'^\s*Abstract\s*$', t, re.M | re.I))),
        ('"Table 1." caption style in the text',
         lambda t: bool(re.search(r'\bTable\s+1\.', t))),
        ('"Figure 1." caption style in the text',
         lambda t: bool(re.search(r'\bFigure\s+1\.', t))),
        ('"Fig." abbreviation used',
         lambda t: bool(re.search(r'\bFig\.\s*\d', t))),
        ('references use author-year',
         lambda t: bool(re.search(r'\(\d{4}[a-z]?\)', t))),
        ('reference list headed REFERENCES (upper case)',
         lambda t: bool(re.search(r'^\s*REFERENCES\s*$', t, re.M))),
        ('reference list headed References (mixed case)',
         lambda t: bool(re.search(r'^\s*References\s*$', t, re.M))),
        ('APA-style DOI in references',
         lambda t: bool(re.search(r'https://doi\.org/10\.', t))),
        ('section called "Related work" or "Literature review"',
         lambda t: bool(re.search(r'^\s*\d?\.?\s*(Related [Ww]ork|Literature [Rr]eview)',
                                  t, re.M))),
        ('section called "Discussion"', lambda t: bool(re.search(r'Discussion', t))),
        ('section called "Conclusion"', lambda t: bool(re.search(r'^\s*\d?\.?\s*Conclusion',
                                                                  t, re.M | re.I))),
        ('section called "Implications"', lambda t: bool(re.search(r'Implications', t))),
        ('"Methodology" or "Methods" section', lambda t: bool(re.search(r'Methodolog|Methods', t))),
    ]
    for label, pred in feats:
        c = share(pred)
        print('  %-52s %d of %d' % (label, c, n))

    print()
    print('=== length of the sample for context ===')
    ws = sorted(len(t.split()) for _y, _t, t in got)
    print('  words: min %d  median %d  max %d' % (ws[0], ws[len(ws) // 2], ws[-1]))

    json.dump([{'year': y, 'title': t} for y, t, _ in got],
              open(os.path.join(OUT, 'sample.json'), 'w', encoding='utf-8'),
              indent=1, ensure_ascii=False)
    print()
    print('  sample kept in %s' % OUT)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
