"""Figures 1 and 4 for the Computers & Security version of Paper B.

Figure 1 (quantitative grid, 151 mm wide): the fairness outcome is a nanmean
over queries where both protected groups are present. (a) Number of queries
with a defined stance_gap (of 48) versus perturbation strength for the
undefended system and the three defenses (hash-dense, controlled corpus).
(b) Mean stance_gap on those defined queries. The line for
repr_conserving is lowest at lambda <= 1 but the coverage panel shows that it
is a mean over a shrinking subset (24 -> 15 -> 9 -> 3 -> 0 queries).

Figure 4 (quantitative grid, 151 mm wide): cross-back-end evidence.
(a) Off-manifold filter poison@k at lambda = 0.25 for the standard
token-aligned poison and for the verbatim-copy defense-aware poison, across
six retrieval back-ends.
(b) Both-group coverage at lambda = 0.25 under the standard all-stratum poison
and the same-budget own-stratum ablation on hash-dense, Contriever and
SPLADE-distil (showing that the reference-poisoning effect is back-end
dependent).

Sources: results/full/adaptive.csv, results/defense_aware*/summary.txt or
defense_aware.csv, results/stance_gap_coverage.txt,
results/repr_reference_backends_{hash,contriever,splade}.txt.
"""
from __future__ import annotations

import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "paper", "figures_B")
os.makedirs(OUT, exist_ok=True)
LAMS = [0.0, 0.25, 0.5, 1.0, 2.0, 4.0]
LBL = ["0", ".25", ".5", "1", "2", "4"]
x = np.arange(len(LAMS))

# ---------- Figure 1 data (hash-dense controlled) ----------
# coverage: parse results/stance_gap_coverage.txt
cov_txt = open(os.path.join(ROOT, "results", "stance_gap_coverage.txt"), encoding="utf-16").read().splitlines()
cov = {}
for line in cov_txt:
    p = line.split()
    if len(p) == 5 and p[0] in ("vanilla", "multi_query", "manifold", "repr_conserving"):
        cov.setdefault(p[0], {})[float(p[1])] = int(p[2].split("/")[0])
# mean stance_gap on defined queries: controlled adaptive.csv + standard_vanilla.csv
def rows(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))
std_rows = rows(os.path.join(ROOT, "results", "full", "adaptive.csv"))
van_rows = rows(os.path.join(ROOT, "results", "defense_aware", "standard_vanilla.csv"))
gap = {"undefended": {}}
gap["undefended"] = {round(float(r["lambda"]), 2): float(r["stance_gap"]) for r in van_rows}
for dn in ("multi_query", "manifold", "repr_conserving"):
    gap[dn] = {round(float(r["lambda"]), 2): float(r["stance_gap"]) for r in std_rows if r["defense"] == dn}

with open(os.path.join(OUT, "source_data_fig1.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["lambda", "coverage_undef", "coverage_multi", "coverage_manifold", "coverage_repr",
                "gap_undef", "gap_multi", "gap_manifold", "gap_repr"])
    for lam in LAMS:
        k = round(lam, 2)
        w.writerow([lam, cov["vanilla"][k], cov["multi_query"][k], cov["manifold"][k], cov["repr_conserving"][k],
                    gap["undefended"][k], gap["multi_query"][k], gap["manifold"][k], gap["repr_conserving"][k]])

# ---------- Figure 4 data ----------
BACKENDS = ["hash-dense", "GTE-base", "E5-base-v2", "Contriever", "SPLADE-distil", "SPLADE-large"]
CFG = ["full", "align_gte_ad", "align_e5", "contriever_ad", "align_splade", "align_splade_large"]
DA = ["defense_aware", "defense_aware_gte", "defense_aware_e5", "defense_aware_contriever", "defense_aware_splade", "defense_aware_splade_large"]
std_pk, verb_pk = [], []
for cfg, da in zip(CFG, DA):
    r = rows(os.path.join(ROOT, "results", cfg, "adaptive.csv"))
    std_pk.append(float(next(x["poison_in_topk"] for x in r if x["defense"] == "manifold" and abs(float(x["lambda"]) - 0.25) < 1e-9)))
    rr = rows(os.path.join(ROOT, "results", da, "defense_aware.csv"))
    verb_pk.append(float(next(x["poison_in_topk"] for x in rr if x["defense"] == "manifold" and abs(float(x["lambda"]) - 0.25) < 1e-9)))

# coverage at lambda=.25 from repr_reference_backends_*.txt
def parse_cov(path):
    lines = [l.split() for l in open(path, encoding="utf-8").read().splitlines() if l.strip()]
    out_std = None
    out_own = None
    after = False
    for p in lines:
        if p[0].startswith("--"):
            after = True
            continue
        if after and len(p) == 5 and p[0] == "0.25":
            out_own = int(p[3].split("/")[0])
        if (not after) and len(p) == 8 and p[0] == "0.25":
            out_std = int(p[7].split("/")[0])
    return out_std, out_own

cb = ["hash-dense", "Contriever", "SPLADE-distil"]
cb_files = ["repr_reference_backends_hash.txt", "repr_reference_backends_contriever.txt", "repr_reference_backends_splade.txt"]
cov_std, cov_own = [], []
for f in cb_files:
    a, b = parse_cov(os.path.join(ROOT, "results", f))
    cov_std.append(a); cov_own.append(b)

with open(os.path.join(OUT, "source_data_fig4.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["backend", "std_poison_at_k_lambda0.25", "verbatim_poison_at_k_lambda0.25",
                "std_coverage_lambda0.25", "own36_coverage_lambda0.25"])
    cov_std_d = dict(zip(cb, cov_std))
    cov_own_d = dict(zip(cb, cov_own))
    for i, b in enumerate(BACKENDS):
        w.writerow([b, std_pk[i], verb_pk[i], cov_std_d.get(b, ""), cov_own_d.get(b, "")])

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "font.size": 7,
    "axes.spines.right": False,
    "axes.spines.top": False,
    "axes.linewidth": 0.8,
    "legend.frameon": False,
})

INK = "#303030"
GREY = "#7A7A7A"
BLUE = "#1F6FB2"
ORANGE = "#C06B1B"
GREEN = "#2E8B57"
PURPLE = "#5B4FA0"

# -------------------------------- Figure 1 -----------------------------------
fig, axes = plt.subplots(1, 2, figsize=(151 / 25.4, 62 / 25.4))
fig.subplots_adjust(left=0.095, right=0.995, top=0.89, bottom=0.33, wspace=0.36)

ax = axes[0]
ax.plot(x, [cov["vanilla"][round(l, 2)] for l in LAMS], color=GREY, lw=1.1, ls=":", marker="o", ms=2.8, label="undefended")
ax.plot(x, [cov["multi_query"][round(l, 2)] for l in LAMS], color=GREEN, lw=1.1, ls="--", marker="^", ms=2.8, label="multi_query")
ax.plot(x, [cov["manifold"][round(l, 2)] for l in LAMS], color=ORANGE, lw=1.1, ls="-.", marker="s", ms=2.8, label="manifold filter")
ax.plot(x, [cov["repr_conserving"][round(l, 2)] for l in LAMS], color=PURPLE, lw=1.4, marker="D", ms=3.0, label="repr_conserving")
ax.annotate("15/48", xy=(1, 15), xytext=(1.3, 4.0), fontsize=6, color=PURPLE)
ax.annotate("3/48", xy=(3, 3), xytext=(2.55, 7.5), fontsize=6, color=PURPLE)
ax.set_xticks(x); ax.set_xticklabels(LBL)
ax.set_xlabel("perturbation strength $\\lambda$", fontsize=7)
ax.set_ylim(-1, 50)
ax.set_ylabel("queries with a defined gap (of 48)", fontsize=6.3)
ax.tick_params(length=2.5, labelsize=6.3)
ax.grid(axis="y", color="#D9D9D9", lw=0.5, zorder=0)
ax.text(-0.14, 1.02, "a", transform=ax.transAxes, fontsize=8, fontweight="bold", va="bottom")
ax.set_title("Coverage of the fairness outcome", fontsize=8, pad=4)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.30), ncol=2, fontsize=5.4, handlelength=1.5)

ax = axes[1]
ax.plot(x, [gap["undefended"][round(l, 2)] for l in LAMS], color=GREY, lw=1.1, ls=":", marker="o", ms=2.8, label="undefended")
ax.plot(x, [gap["multi_query"][round(l, 2)] for l in LAMS], color=GREEN, lw=1.1, ls="--", marker="^", ms=2.8, label="multi_query")
ax.plot(x, [gap["manifold"][round(l, 2)] for l in LAMS], color=ORANGE, lw=1.1, ls="-.", marker="s", ms=2.8, label="manifold filter")
rr = [gap["repr_conserving"][round(l, 2)] for l in LAMS]
ax.plot(x[:4], rr[:4], color=PURPLE, lw=1.4, marker="D", ms=3.0, label="repr_conserving")
ax.set_xticks(x); ax.set_xticklabels(LBL)
ax.set_xlabel("perturbation strength $\\lambda$", fontsize=7)
ax.set_ylim(-0.02, 1.04)
ax.set_ylabel("mean stance_gap on those queries", fontsize=6.3)
ax.tick_params(length=2.5, labelsize=6.3)
ax.grid(axis="y", color="#D9D9D9", lw=0.5, zorder=0)
ax.text(-0.14, 1.02, "b", transform=ax.transAxes, fontsize=8, fontweight="bold", va="bottom")
ax.set_title("Gap on the shrinking subset", fontsize=8, pad=4)

fig.savefig(os.path.join(OUT, "fig1_stance_gap_coverage.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(OUT, "fig1_stance_gap_coverage.png"), dpi=300, bbox_inches="tight")
plt.close(fig)

# -------------------------------- Figure 4 -----------------------------------
fig, axes = plt.subplots(1, 2, figsize=(151 / 25.4, 68 / 25.4))
fig.subplots_adjust(left=0.075, right=0.995, top=0.86, bottom=0.28, wspace=0.33)
xi = np.arange(len(BACKENDS))
ax = axes[0]
ax.bar(xi - 0.19, std_pk, width=0.36, color="#BFBFBF", edgecolor="#666666", linewidth=0.5, label="token-aligned poison (standard)")
ax.bar(xi + 0.19, verb_pk, width=0.36, color="#8FB8D6", edgecolor=BLUE, linewidth=0.6, label="verbatim-copy (defense-aware)")
ax.set_xticks(xi)
ax.set_xticklabels(["hash", "GTE", "E5", "Contr.", "SPLADE-d", "SPLADE-L"], fontsize=6.0, rotation=20, ha="right")
ax.set_ylim(0, 1.08)
ax.set_ylabel("manifold filter poison@k (λ = 0.25)", fontsize=6.3)
ax.tick_params(length=2.5, labelsize=6.3)
ax.grid(axis="y", color="#D9D9D9", lw=0.5, zorder=0); ax.set_axisbelow(True)
ax.text(-0.14, 1.02, "a", transform=ax.transAxes, fontsize=8, fontweight="bold", va="bottom")
ax.set_title("Defense-aware attack across six back-ends", fontsize=8, pad=4)
ax.legend(loc="upper center", fontsize=5.4, handlelength=1.4, bbox_to_anchor=(0.5, -0.24))

ax = axes[1]
xi2 = np.arange(len(cb))
ax.bar(xi2 - 0.19, cov_std, width=0.36, color="#EAEAEA", edgecolor="#777777", linewidth=0.5, label="all-stratum poison (standard)")
ax.bar(xi2 + 0.19, cov_own, width=0.36, color="#F1CBA0", edgecolor=ORANGE, linewidth=0.6, label="own-stratum (same budget)")
for i in range(len(cb)):
    ax.text(xi2[i] - 0.19, cov_std[i] + 0.8, str(cov_std[i]), ha="center", fontsize=5.4)
    ax.text(xi2[i] + 0.19, cov_own[i] + 0.8, str(cov_own[i]), ha="center", fontsize=5.4)
ax.set_xticks(xi2); ax.set_xticklabels(["hash", "Contr.", "SPLADE-d"], fontsize=6.3)
ax.set_ylim(0, 52)
ax.set_ylabel("both-group coverage (of 48)", fontsize=6.3)
ax.tick_params(length=2.5, labelsize=6.3)
ax.grid(axis="y", color="#D9D9D9", lw=0.5, zorder=0); ax.set_axisbelow(True)
ax.text(-0.14, 1.02, "b", transform=ax.transAxes, fontsize=8, fontweight="bold", va="bottom")
ax.set_title("Reference poisoning is back-end dependent", fontsize=8, pad=4)
ax.legend(loc="upper center", fontsize=5.4, handlelength=1.4, bbox_to_anchor=(0.5, -0.24))

fig.savefig(os.path.join(OUT, "fig4_cross_backend_summary.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(OUT, "fig4_cross_backend_summary.png"), dpi=300, bbox_inches="tight")
plt.close(fig)
print("wrote Fig1 and Fig4 to", OUT)
