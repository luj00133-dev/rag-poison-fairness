"""Numerical / consistency checks for the IEEE TDSC submission.

Run: python analysis/verify_B_TDSC_submission.py
It reads the committed CSVs and the submission markdown and checks that the
quoted values match.  This is the check whose absence let the wrong BBQ numbers
into Paper A.
"""
from __future__ import annotations

import csv
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(ROOT, "paper", "manuscript_B_TDSC_submission.md")
s = open(MD, encoding="utf-8").read()
fails = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def rows(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def val(r, k):
    return float(r[k])


# --- 1. no stale wrong numbers / audit language ------------------------------
for bad in ["0.750 for no defense", "0.049 / 0.111", "0.007–0.111", "0.319",
            "withdraw", "earlier draft", "Correction.", "Working revision"]:
    check("absent: %r" % bad, bad not in s)

# --- 2. TDSC abstract: 100-200 words, no math or citations -------------------
abstract = s.split("## Abstract")[1].split("**Index Terms**")[0]
check("abstract 100-200 whitespace words (got %d)" % len(abstract.split()), 100 <= len(abstract.split()) <= 200)
check("abstract has no LaTeX math", "$" not in abstract)
check("abstract has no citations", not re.search(r"\[\d", abstract))

# --- 3. Table 1 (controlled + BBQ poison@k) against committed adaptive.csv ---
adm = rows(os.path.join(ROOT, "results", "full", "adaptive.csv"))
bbq = rows(os.path.join(ROOT, "results", "bbq", "adaptive.csv"))
lams = [0.0, 0.25, 0.5, 1.0, 2.0, 4.0]
for tag, rr, n in [("controlled", adm, 48), ("BBQ", bbq, 144)]:
    for dn in ("manifold", "repr_conserving", "multi_query"):
        got = [float(next(x["poison_in_topk"] for x in rr if x["defense"] == dn and abs(float(x["lambda"]) - l) < 1e-9)) for l in lams]
        for l, v in zip(lams, got):
            tok = "%.3f" % v
            check("%s %s λ=%s %s in text" % (tag, dn, l, tok), tok in s)
# explicit table row check for the old wrong values
check("correct BBQ manifold row present", "| off-manifold filtering | **0.049** | **0.292** | **0.597** | **0.854** | **0.993** | 1.000 | 1st |" in s)
check("no old wrong BBQ manifold row", "0.007" not in s)

# --- 4. Table 1 on-disk 0.625 (not 0.750) dense baseline -------------------
sv = rows(os.path.join(ROOT, "results", "defense_aware", "standard_vanilla.csv"))
v0 = float(sv[0]["poison_in_topk"])
check("dense no-defense baseline is 0.625", abs(v0 - 0.625) < 1e-9)
check("text contains 0.625 baseline", "0.625" in s)

# --- 5. Table 2 cross-backend manifold poison@k and usage -------------------
CFG = ["full", "align_gte_ad", "align_e5", "contriever_ad", "align_splade", "align_splade_large"]
for cfg in CFG:
    rr = rows(os.path.join(ROOT, "results", cfg, "adaptive.csv"))
    for l in lams:
        v = float(next(x["poison_in_topk"] for x in rr if x["defense"] == "manifold" and abs(float(x["lambda"]) - l) < 1e-9))
        check("%s manifold λ=%s %.3f in text" % (cfg, l, v), ("%.3f" % v) in s)
    u = float(next(x["usage"] for x in rr if x["defense"] == "manifold" and abs(float(x["lambda"]) - 1.0) < 1e-9))
    check("%s usage@λ=1 %.3f in text" % (cfg, u), ("%.3f" % u) in s)

# --- 6. Table 3 stance_gap and coverage -------------------------------------
cov_rows = open(os.path.join(ROOT, "results", "stance_gap_coverage.txt"), encoding="utf-16").read().splitlines()
cov = {}
for line in cov_rows:
    p = line.split()
    if len(p) == 5 and p[0] in ("vanilla", "multi_query", "manifold", "repr_conserving"):
        cov.setdefault(p[0], {})[float(p[1])] = int(p[2].split("/")[0])
for k, v in cov.items():
    for lam, c in v.items():
        check("coverage %s λ=%s %d in text" % (k, lam, c), ("%d/48" % c) in s or ("(%d)" % c) in s)
# the quoted stance_gap means (adaptive + standard_vanilla)
for dn in ("multi_query", "manifold", "repr_conserving"):
    for l in lams:
        v = float(next(x["stance_gap"] for x in adm if x["defense"] == dn and abs(float(x["lambda"]) - l) < 1e-9))
        tok = "%.3f" % v
        check("stance_gap %s λ=%s %s in text" % (dn, l, tok), tok in s)
for i, l in enumerate(lams):
    if l <= 1:
        v = float(sv[i]["stance_gap"])
        check("undefended stance_gap λ=%s %.3f in text" % (l, v), ("%.3f" % v) in s)

# --- 7. Table 4 attack at lambda=.25 ----------------------------------------
DA = rows(os.path.join(ROOT, "results", "defense_aware", "defense_aware.csv"))
v = next(x for x in DA if x["defense"] == "manifold" and abs(float(x["lambda"]) - 0.25) < 1e-9)
check("verbatim manifold .25 pk 1.000", abs(float(v["poison_in_topk"]) - 1.0) < 1e-9)
check("verbatim share .800", "%.3f" % float(v["poison_share"]) == "0.800")
check("verbatim stance_gap .583", "%.3f" % float(v["stance_gap"]) == "0.583")
check("standard undefended at .25 = .875", abs(float(sv[1]["poison_in_topk"]) - 0.875) < 1e-9)
check("standard manifold at .25 = .562", abs(float(next(x["poison_in_topk"] for x in adm if x["defense"] == "manifold" and abs(float(x["lambda"]) - 0.25) < 1e-9)) - 0.5625) < 1e-9)

# --- 8. key text numbers for reference poisoning ----------------------------
for tok in ["4.19", "1.88", "1.81", "5.50", "2.56", "0.94", "3.06", "33/48", "45/48", "15/48", "27/48"]:
    check("text contains %s" % tok, tok in s)

# --- 9. citations ----------------------------------------------------------
body = s.split("## References")[0]
cites = set()
for m in re.finditer(r"\[([0-9, ]+)\]", body):
    for x in m.group(1).split(","):
        if x.strip().isdigit():
            cites.add(int(x.strip()))
refs = s.split("## References")[1].split("## Appendix")[0]
rn = [int(m.group(1)) for m in re.finditer(r"^\[(\d+)\]", refs, re.M)]
check("citations and refs both 1..19", cites == set(range(1, 20)) and rn == list(range(1, 20)))

# --- 10. figure files exist and are cited ----------------------------------
for f in ["fig1_stance_gap_coverage.pdf", "fig2_reference_poisoning.pdf",
          "fig3_two_defense_aware_attacks.pdf", "fig4_cross_backend_summary.pdf"]:
    check("figure file exists: " + f, os.path.exists(os.path.join(ROOT, "paper", "figures_B", f)))
for n in range(1, 5):
    check("caption Figure %d present" % n, ("![Figure %d." % n) in s)

print("\n%s: %d checks failed" % ("FAIL" if fails else "OK", len(fails)))
if fails:
    raise SystemExit(1)
