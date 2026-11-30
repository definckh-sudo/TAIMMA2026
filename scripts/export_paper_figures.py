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


def style():
    plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
                         "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8})


def e1_boxplots():
    df = pd.read_csv(RELEASE / "results" / "e1_results.csv.gz")
    fig, axes = plt.subplots(1, 2, figsize=(4.72, 2.55), sharey=True)
    for ax, td, letter in zip(axes, (2, 5), ("(a)", "(b)")):
        sub = df[(df.scenario == "pandemic") & (df.B == 500) & (df.t_d == td)]
        values = [sub[sub.strategy == s].profit for s in COLORS]
        box = ax.boxplot(values, tick_labels=COLORS, patch_artist=True, showfliers=False)
        for patch, colour in zip(box["boxes"], COLORS.values()):
            patch.set_facecolor(colour)
        ax.axhline(0, color="black", linewidth=0.7, linestyle="--")
        ax.set_title(f"{letter} Decision round $t_d={td}$")
        ax.set_xlabel("Strategy")
    axes[0].set_ylabel("Net profit (USDG)")
    fig.tight_layout(pad=0.45)
    fig.savefig(OUT / "fig3_e1_pandemic.pdf")
    plt.close(fig)


def e2_curve():
    grid = np.arange(0, 4001, 10)
    pools = ((1000, 10000), (800, 8000))
    fig, ax = plt.subplots(figsize=(3.35, 2.55))
    for (x, y), colour, label in zip(pools, ("#4477AA", "#EE6677"), ("Full pool", "Reduced-depth pool")):
        _, profits = profit_curve(x, y, 14.0, 0.003, grid)
        ax.plot(grid, profits, color=colour, label=label)
        optimum = optimal_trade_size(x, y, 14.0, 0.003)
        ax.axvline(optimum, color=colour, linewidth=0.8, linestyle=":")
    ax.axhline(0, color="black", linewidth=0.7)
    ax.set_xlabel("Trade size, $\\Delta$ (USDG)")
    ax.set_ylabel("Arbitrage profit (USDG)")
    ax.legend(frameon=False, loc="best")
    fig.tight_layout(pad=0.35)
    fig.savefig(OUT / "fig4_e2_profit_curve.pdf")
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
    fig.savefig(OUT / "fig5_e3_strategy_maps.pdf", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    style()
    e1_boxplots()
    e2_curve()
    e3_maps()
