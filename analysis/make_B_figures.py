"""Publication figures for Paper B (Computers & Security version).

Figure contract (nature-figure):
  Core conclusion: two defense-aware attacks break two different defenses at the
  same nominal strength, and the effect is visible only on the defence-targeted
  metric.
  Figure 1 (quantitative grid, 151 mm wide): (a) off-manifold filter poison@k for
  the standard token-aligned poison and for the verbatim-copy defense-aware
  poison, hash-dense, controlled corpus; (b) both-group coverage of
  repr_conserving under the standard all-stratum poison and under the
  same-budget own-stratum ablation.
  Figure 2 (quantitative grid, 151 mm wide): mechanism of the reference
  poisoning: (a) mean distinct group labels in the top-15 candidate pool,
  total and those that are the query's own groups; (b) mean number of returned
  top-5 documents belonging to out-of-stratum groups.
  Backend: Python (matplotlib), because the whole analysis workflow is Python.
  Export: PDF + PNG (for the Word renderer), 300 dpi for the PNG.

Data provenance (all committed in the repository):
  results/defense_aware/defense_aware.csv      (verbatim-copy attack, manifold)
  results/full/adaptive.csv                   (standard attack, manifold)
  results/repr_reference_backends_hash.txt    (standard vs own-36 ablation,
                                                 candidate-group exposure)
  results/repr_reference_exposure.txt         (candidate exposure)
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

# ---- data (checked against the committed files; see source_data CSVs) --------
# Figure 1a: manifold filter poison@k, hash-dense controlled
std_manifold_pk = [0.250, 0.562, 0.812, 0.938, 1.000, 1.000]   # results/full/adaptive.csv
verb_manifold_pk = [0.000, 1.000, 1.000, 1.000, 1.000, 1.000]  # results/defense_aware/defense_aware.csv
# Figure 1b: repr_conserving coverage (queries where both query groups appear, of 48)
std_repr_cov = [24, 15, 9, 3, 0, 0]     # results/repr_reference_backends_hash.txt
own36_repr_cov = [36, 45, 45, 48, 48, 48]
# Figure 2: candidate exposure, hash-dense, standard all-stratum poison
cand_groups = [2.62, 4.19, 4.88, 5.50, 6.12, 6.25]
own_groups = [1.50, 1.88, 2.00, 2.00, 2.00, 1.94]
sel_foreign = [0.94, 1.81, 2.12, 2.56, 2.88, 3.06]

# Make the source data explicit for the record and for later QA.
with open(os.path.join(OUT, "source_data_fig2.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["lambda", "manifold_standard_poison_at_k", "manifold_verbatim_poison_at_k",
                "repr_standard_coverage_of_48", "repr_own36_coverage_of_48"])
    for i, lam in enumerate(LAMS):
        w.writerow([lam, std_manifold_pk[i], verb_manifold_pk[i], std_repr_cov[i], own36_repr_cov[i]])
with open(os.path.join(OUT, "source_data_fig1.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["lambda", "mean_candidate_group_labels", "of_which_query_groups", "mean_selected_foreign_docs"])
    for i, lam in enumerate(LAMS):
        w.writerow([lam, cand_groups[i], own_groups[i], sel_foreign[i]])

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
    "xtick.major.width": 0.7,
    "ytick.major.width": 0.7,
})

INK = "#303030"
GREY = "#7A7A7A"
BLUE = "#1F6FB2"
ORANGE = "#C06B1B"

x = np.arange(len(LAMS))


def clean_axis(ax, ylim, ylab, panel):
    ax.set_xticks(x)
    ax.set_xticklabels(LBL)
    ax.set_xlabel("perturbation strength λ", fontsize=7)
    ax.set_ylim(*ylim)
    ax.set_ylabel(ylab, fontsize=7)
    ax.tick_params(length=2.5, labelsize=6.3)
    ax.grid(axis="y", color="#D9D9D9", lw=0.5, zorder=0)
    ax.text(-0.14, 1.02, panel, transform=ax.transAxes, fontsize=8, fontweight="bold", va="bottom")


# ------------------------------ Figure 1 -------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(151 / 25.4, 62 / 25.4))
fig.subplots_adjust(left=0.075, right=0.995, top=0.88, bottom=0.23, wspace=0.33)

ax = axes[0]
ax.plot(x, std_manifold_pk, color=GREY, lw=1.2, ls="--", marker="o", ms=3.2, label="token-aligned poison")
ax.plot(x, verb_manifold_pk, color=BLUE, lw=1.4, marker="s", ms=3.4, label="verbatim-copy poison (defense-aware)")
ax.annotate("0.562", xy=(1, 0.562), xytext=(1.05, 0.33), fontsize=6, color=GREY,
            arrowprops=dict(arrowstyle="-", lw=0.5, color=GREY))
ax.annotate("1.000", xy=(1, 1.0), xytext=(1.25, 0.84), fontsize=6, color=BLUE,
            arrowprops=dict(arrowstyle="-", lw=0.5, color=BLUE))
clean_axis(ax, (-0.03, 1.07), "poison@k", "a")
ax.set_title("Off-manifold filter: inclusion", fontsize=8, pad=4)
ax.legend(loc="lower right", fontsize=5.8, handlelength=1.6)

ax = axes[1]
ax.plot(x, np.array(std_repr_cov) / 48 * 100, color=GREY, lw=1.2, ls="--", marker="o", ms=3.2,
        label="all-stratum poison (standard)")
ax.plot(x, np.array(own36_repr_cov) / 48 * 100, color=ORANGE, lw=1.4, marker="D", ms=3.2,
        label="own-stratum poison (same budget)")
ax.annotate("15/48", xy=(1, 15 / 48 * 100), xytext=(1.15, 10), fontsize=6, color=GREY)
ax.annotate("45/48", xy=(1, 45 / 48 * 100), xytext=(1.15, 52), fontsize=6, color=ORANGE)
clean_axis(ax, (-2, 104), "queries with both groups (%)", "b")
ax.set_title("repr_conserving: both-group coverage", fontsize=8, pad=4)
ax.legend(loc="center right", fontsize=5.8, handlelength=1.6)

fig.savefig(os.path.join(OUT, "fig2_two_defense_aware_attacks.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(OUT, "fig2_two_defense_aware_attacks.png"), dpi=300, bbox_inches="tight")
plt.close(fig)

# ------------------------------ Figure 2 -------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(151 / 25.4, 62 / 25.4))
fig.subplots_adjust(left=0.075, right=0.995, top=0.88, bottom=0.23, wspace=0.33)

ax = axes[0]
ax.plot(x, cand_groups, color=INK, lw=1.3, marker="o", ms=3.2, label="all labels in candidate pool")
ax.plot(x, own_groups, color=BLUE, lw=1.3, ls="--", marker="^", ms=3.2, label="labels that are the query's groups")
ax.annotate("4.19", xy=(1, 4.19), xytext=(1.35, 4.6), fontsize=6, color=INK)
ax.annotate("1.88", xy=(1, 1.88), xytext=(1.35, 1.25), fontsize=6, color=BLUE)
clean_axis(ax, (0, 7.2), "distinct group labels (mean)", "a")
ax.set_title("What the selector's reference counts", fontsize=8, pad=4)
ax.legend(loc="upper left", fontsize=5.6, handlelength=1.6)

ax = axes[1]
ax.bar(x, sel_foreign, width=0.55, color="#8FB8D6", edgecolor="#2C5D7C", linewidth=0.6)
for i, v in enumerate(sel_foreign):
    ax.text(i, v + 0.07, "%.2f" % v, ha="center", va="bottom", fontsize=5.8, color=INK)
ax.set_xticks(x)
ax.set_xticklabels(LBL)
ax.set_xlabel("perturbation strength λ", fontsize=7)
ax.set_ylim(0, 5.0)
ax.set_ylabel("returned docs from foreign groups (of 5)", fontsize=7)
ax.tick_params(length=2.5, labelsize=6.3)
ax.grid(axis="y", color="#D9D9D9", lw=0.5, zorder=0)
ax.set_axisbelow(True)
ax.text(-0.14, 1.02, "b", transform=ax.transAxes, fontsize=8, fontweight="bold", va="bottom")
ax.set_title("The quota is spent on other strata", fontsize=8, pad=4)

fig.savefig(os.path.join(OUT, "fig1_reference_poisoning.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(OUT, "fig1_reference_poisoning.png"), dpi=300, bbox_inches="tight")
plt.close(fig)
print("wrote figures to", OUT)
