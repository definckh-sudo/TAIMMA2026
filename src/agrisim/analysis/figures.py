"""Hình cho bài (xuất PDF vector – Feedback 3 mục 5.3): boxplot E1, π(Δ) E2, bản đồ chiến lược và tornado E3."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from ..core import amm

STRAT_COLORS = {"S1": "#4477AA", "S2": "#EE6677", "S3": "#228833", "S4": "#CCBB44"}

def boxplot_profit(df, scenario, B, path, t_d=None):
    sub = df[(df.scenario == scenario) & (df.B == B)]
    if t_d is not None:
        sub = sub[sub.t_d == t_d]
    names = sorted(sub.strategy.unique())
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.boxplot([sub[sub.strategy == s]["profit"] for s in names], tick_labels=names)
    title = f"{scenario}, B = {B}" + (f", t_d = {t_d}" if t_d is not None else "")
    ax.axhline(0, ls="--", c="k", lw=1); ax.set_ylabel("π (USDG)"); ax.set_title(title)
    fig.tight_layout(); fig.savefig(path); plt.close(fig)

def profit_curves(pools, f, P_market, grid, path, noisy=None):
    """E2: π(Δ) cho pool đủ và pool mỏng, đánh dấu Δ*. noisy: dict pool -> kết quả noisy_trade_size (tùy chọn)."""
    fig, ax = plt.subplots(figsize=(6, 4))
    for (X, Y), c in zip(pools, ("#4477AA", "#EE6677")):
        g = np.asarray(grid, dtype=float)
        ax.plot(g, amm.arbitrage_profit(X, Y, g, P_market, f), c=c, label=f"pool {X:g}/{Y:g}")
        d = amm.optimal_trade_size(X, Y, P_market, f)
        ax.axvline(d, c=c, ls=":", lw=1)
        ax.annotate(f"Δ* = {d:,.0f}", (d, amm.arbitrage_profit(X, Y, d, P_market, f)), textcoords="offset points",
                    xytext=(5, 5), fontsize=8, color=c)
        if noisy and (X, Y) in noisy:
            n = noisy[(X, Y)]
            ax.axvspan(n["d_star_p5"], n["d_star_p95"], color=c, alpha=0.12, lw=0)
    ax.axhline(0, c="k", lw=0.8); ax.set_xlabel("Δ (USDG đưa vào pool)"); ax.set_ylabel("π (USDG)")
    ax.set_title(f"E2: lợi nhuận arbitrage theo quy mô lệnh (f = {f:g}, P = {P_market:g})"); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(path); plt.close(fig)

def strategy_map(verdicts, t_d, path, v1_cell=None):
    """E3: ô màu = chiến lược có lợi nhuận TB cao nhất trong pandemic; 'x' = H2 chính không được ủng hộ."""
    h = verdicts[verdicts.part == "heatmap"]
    ships, lams = sorted(h.ship_mult.unique()), sorted(h.lambda_mult.unique())
    names = list(STRAT_COLORS)
    grid = np.full((len(lams), len(ships)), np.nan)
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    for _, r in h.iterrows():
        i, j = lams.index(r.lambda_mult), ships.index(r.ship_mult)
        grid[i, j] = names.index(r[f"best_pandemic_td{t_d}"])
        h2 = r.get("H2_primary")
        if t_d == 2 and h2 is not None and h2 == h2 and not bool(h2):        # h2 == h2 loại NaN
            ax.text(j, i, "×", ha="center", va="center", fontsize=9)
    ax.imshow(grid, origin="lower", cmap=ListedColormap(list(STRAT_COLORS.values())), vmin=-0.5, vmax=3.5,
              aspect="auto")
    ax.set_xticks(range(len(ships)), [f"{s:g}" for s in ships]); ax.set_yticks(range(len(lams)), [f"{l:g}" for l in lams])
    ax.set_xlabel("hệ số cước (giai đoạn khởi hành)"); ax.set_ylabel("hệ số λ (giai đoạn khởi hành)")
    if v1_cell and v1_cell[0] in ships and v1_cell[1] in lams:
        ax.plot(ships.index(v1_cell[0]), lams.index(v1_cell[1]), marker="s", mfc="none", mec="k", ms=14)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in STRAT_COLORS.values()]
    ax.legend(handles, names, fontsize=8, loc="upper left", bbox_to_anchor=(1.01, 1))
    phase = {2: "GĐ1", 5: "GĐ2"}.get(t_d, "?")
    ax.set_title(f"E3 – độ nhạy theo giai đoạn khởi hành: pandemic, t_d = {t_d} ({phase})")
    fig.tight_layout(); fig.savefig(path); plt.close(fig)

def tornado(df, t_d, path, a="S1", b="S2", scenario="pandemic"):
    """E3 một chiều: thay đổi của mean(π_a − π_b) so với v1.0 khi đổi từng tham số (Feedback 2 mục 3.4)."""
    d = df[(df.scenario == scenario) & (df.t_d == t_d)]
    def gap(g):
        ma = g[g.strategy == a].groupby("replication").profit.first()
        mb = g[g.strategy == b].groupby("replication").profit.first()
        return float((ma - mb).mean())
    base = gap(d[d.part == "base"])
    bars = []
    for param, g in d[d.part == "one_way"].groupby("param"):
        vals = {v: gap(gv) - base for v, gv in g.groupby("value")}
        bars.append((param, min(vals.values()), max(vals.values()), vals))
    bars.sort(key=lambda x: x[2] - x[1])
    fig, ax = plt.subplots(figsize=(6.5, 0.45 * len(bars) + 1.2))
    for k, (param, lo, hi, vals) in enumerate(bars):
        ax.barh(k, hi - lo, left=lo, color="#BBBBBB")
        ax.text(hi, k, "  " + ", ".join(f"{v}: {x:+.1f}" for v, x in vals.items()), va="center", fontsize=7)
    ax.set_yticks(range(len(bars)), [p.split(".")[-1] for p, *_ in bars]); ax.axvline(0, c="k", lw=0.8)
    ax.margins(x=0.45)                                   # chừa chỗ cho nhãn giá trị bên phải
    ax.set_xlabel(f"Δ mean(π_{a} − π_{b}) so với v1.0 (USDG)"); ax.set_title(f"E3 tornado ({scenario}, t_d = {t_d}; v1.0: {base:+.1f})")
    fig.tight_layout(); fig.savefig(path); plt.close(fig)
