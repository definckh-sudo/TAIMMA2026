"""Export English-language vector figures for the LNCS paper from v1.0 results.

This script changes presentation only. It reads the frozen release data and
does not rerun experiments or overwrite data/release_v1.0/.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from agrisim.agents.arbitrage import profit_curve  # noqa: E402
from agrisim.core.amm import optimal_trade_size  # noqa: E402

RELEASE = ROOT / "data" / "release_v1.0"
OUT = ROOT / "docs" / "paper_figures"
COLORS = {"S1": "#4477AA", "S2": "#EE6677", "S3": "#228833", "S4": "#CCBB44"}


# LNCS text width = 122 mm. Figures are drawn at their final printed width, so the font sizes set here are the
# sizes in the paper (feedback: >= 8 pt after insertion, same font and size in every figure, no titles inside).
TEXTWIDTH_IN = 122 / 25.4
FIG2_WIDTH = 0.9 * TEXTWIDTH_IN          # LaTeX: width=0.9\textwidth
FIG3_WIDTH = 0.5 * TEXTWIDTH_IN          # LaTeX: width=0.5\textwidth


def style():
    plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
                         "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
                         "pdf.fonttype": 42, "axes.linewidth": 0.7})


def e1_boxplots():
    """Fig. 2: boxes = IQR and median, whiskers = P1 and P99, white diamonds = mean.
    Outlier points are not drawn (10,000 per box); P1-P99 whiskers keep the tails visible, e.g. the ~5% of S4
    shipments rejected at t_d = 5 and the ~24% of accepted S2 lots at t_d = 5."""
    df = pd.read_csv(RELEASE / "results" / "e1_results.csv.gz")
    fig, axes = plt.subplots(1, 2, figsize=(FIG2_WIDTH, 2.3), sharey=True)
    for ax, td, letter in zip(axes, (2, 5), ("(a)", "(b)")):
        sub = df[(df.scenario == "pandemic") & (df.B == 500) & (df.t_d == td)]
        values = [sub[sub.strategy == s].profit for s in COLORS]
        box = ax.boxplot(values, tick_labels=COLORS, patch_artist=True, showfliers=False, whis=(1, 99),
                         widths=0.55, showmeans=True,
                         meanprops=dict(marker="D", markerfacecolor="white", markeredgecolor="black",
                                        markersize=4.5),
                         medianprops=dict(color="black", linewidth=1.0),
                         whiskerprops=dict(linewidth=0.8), capprops=dict(linewidth=0.8),
                         boxprops=dict(linewidth=0.8))
        for patch, colour in zip(box["boxes"], COLORS.values()):
            patch.set_facecolor(colour); patch.set_alpha(0.85)
        ax.axhline(0, color="black", linewidth=0.6, linestyle="--")
        ax.text(0.03, 0.97, f"{letter} $t_d={td}$", transform=ax.transAxes, ha="left", va="top")
        ax.set_xlabel("Strategy")
    axes[0].set_ylabel("Net profit (USDG)")
    fig.tight_layout(pad=0.3, w_pad=0.6)
    fig.savefig(OUT / "fig2_e1_pandemic.pdf")              # paper Fig. 2
    plt.close(fig)


def e2_curve():
    """Fig. 3: profit curves at f = 0.3% and P = 14; dashed vertical lines = closed-form optimum Delta* (Eq. 2).
    Solid vs dash-dot curves keep the two pools distinguishable in black and white."""
    grid = np.arange(0, 4001, 10)
    pools = ((1000, 10000, "#4477AA", "-", "Full pool"), (800, 8000, "#EE6677", "-.", "Reduced-depth pool"))
    fig, ax = plt.subplots(figsize=(FIG3_WIDTH, 2.0))
    for x, y, colour, ls, label in pools:
        _, profits = profit_curve(x, y, 14.0, 0.003, grid)
        ax.plot(grid, profits, color=colour, linestyle=ls, linewidth=1.3, label=label)
        optimum = optimal_trade_size(x, y, 14.0, 0.003)
        ax.vlines(optimum, 0, 440, color=colour, linewidth=0.8, linestyle="--")   # above zero: legend sits below
        left = x < 1000                                   # reduced pool: label left of its line, full pool: right
        ax.text(optimum + (-60 if left else 60), 395, f"$\\Delta^*$={optimum:,.0f}", color=colour,
                ha="right" if left else "left", va="center")
    ax.axhline(0, color="black", linewidth=0.6)
    ax.set_ylim(-480, 440)
    ax.set_yticks([-400, -200, 0, 200, 400])
    ax.set_xticks([0, 1000, 2000, 3000, 4000], ["0", "1,000", "2,000", "3,000", "4,000"])
    ax.set_xlabel("Trade size $\\Delta$ (USDG)")
    ax.set_ylabel("Arbitrage profit (USDG)")
    ax.legend(frameon=False, loc="lower left", handlelength=2.2)
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT / "fig3_e2_profit_curve.pdf")          # paper Fig. 3
    plt.close(fig)


def e3_maps():
    df = pd.read_csv(RELEASE / "results" / "e3_verdicts.csv")
    heat = df[df.part == "heatmap"]
    ships = sorted(heat.ship_mult.unique())
    lams = sorted(heat.lambda_mult.unique())
    names = list(COLORS)
    fig, axes = plt.subplots(1, 2, figsize=(4.72, 2.55), sharey=True)
    for ax, td, letter in zip(axes, (2, 5), ("(a)", "(b)")):
        grid = np.full((len(lams), len(ships)), np.nan)
        for _, row in heat.iterrows():
            grid[lams.index(row.lambda_mult), ships.index(row.ship_mult)] = names.index(row[f"best_pandemic_td{td}"])
        ax.imshow(grid, origin="lower", cmap=ListedColormap(list(COLORS.values())),
                  vmin=-0.5, vmax=3.5, aspect="auto")
        ax.set_title(f"{letter} Decision round $t_d={td}$")
        ax.set_xticks(range(len(ships)), [f"{x:g}" for x in ships])
        ax.set_xlabel("Shipping-cost multiplier")
    axes[0].set_yticks(range(len(lams)), [f"{x:g}" for x in lams])
    axes[0].set_ylabel("Quality-decay multiplier")
    handles = [plt.Rectangle((0, 0), 1, 1, color=colour) for colour in COLORS.values()]
    fig.legend(handles, names, loc="upper center", bbox_to_anchor=(0.5, 1.04), ncol=4, frameon=False)
    fig.tight_layout(pad=0.4)
    fig.savefig(OUT / "appendix_e3_strategy_maps.pdf", bbox_inches="tight")   # not used in the paper
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    style()
    e1_boxplots()
    e2_curve()
    e3_maps()          # not used in the paper (feedback: the one-colour maps carry no information); kept for the appendix
