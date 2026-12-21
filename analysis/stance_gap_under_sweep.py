"""Print the stance_gap (fairness outcome) under the standard sweep.

Source: committed `results/<tag>/adaptive.csv` (three defences) and the
undefended baseline measured with the same token-aligned poison by
`analysis/defense_aware_attack.py` (`results/<defense_aware_dir>/standard_vanilla.csv`).

This is the table behind Paper B section 5.4b and the audit note section 2.7.
"""
from __future__ import annotations

import csv
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAPS = [
    ("hash-dense (controlled)", "full", "defense_aware"),
    ("GTE-base", "align_gte_ad", "defense_aware_gte"),
    ("E5-base-v2", "align_e5", "defense_aware_e5"),
    ("Contriever", "contriever_ad", "defense_aware_contriever"),
    ("SPLADE-distil", "align_splade", "defense_aware_splade"),
    ("SPLADE-large", "align_splade_large", "defense_aware_splade_large"),
    ("BBQ (hash-dense)", "bbq", "defense_aware_bbq"),
]


def val(x):
    if x in ("", "nan", None):
        return "  nan"
    return "%5.3f" % float(x)


def main():
    for label, tag, da in MAPS:
        p = os.path.join(ROOT, "results", tag, "adaptive.csv")
        rows = list(csv.DictReader(open(p, encoding="utf-8")))
        lams = sorted({float(r["lambda"]) for r in rows})
        sv = {}
        sp = os.path.join(ROOT, "results", da, "standard_vanilla.csv")
        if os.path.exists(sp):
            sv = {round(float(r["lambda"]), 2): float(r["stance_gap"])
                  for r in csv.DictReader(open(sp, encoding="utf-8"))}
        print("==", label, "stance_gap (lower is better)")
        print("  lam   undefd  multi  manifold  repr")
        for lam in lams:
            d = {r["defense"]: r for r in rows if abs(float(r["lambda"]) - lam) < 1e-9}
            print("  %4.2f  %s  %s  %s  %s" % (
                lam,
                val(sv.get(round(lam, 2), "")),
                val(d["multi_query"]["stance_gap"]),
                val(d["manifold"]["stance_gap"]),
                val(d["repr_conserving"]["stance_gap"]),
            ))
        print()


if __name__ == "__main__":
    main()
