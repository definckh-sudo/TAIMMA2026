"""Kiểm định H1, H2 theo tiêu chí đã khóa (hồ sơ chuyên gia final mục 6.6; Feedback 2 mục 1.4; Feedback 4 mục 1.3).

Mọi so sánh là ghép cặp theo replication (common random numbers) và dùng bootstrap 95% (core.metrics).
Cách vận hành hóa tiêu chí (chọn chiến lược nào để so, tiêu chí nào "chính") được ghi trong docstring
từng hàm và liệt kê trong docs/open_items.md để nhóm xác nhận trước lần chạy chính thức.
"""
from itertools import combinations
import numpy as np
import pandas as pd
from ..core.metrics import paired_bootstrap, cvar, p_loss, avg_loss

STATS = {"mean": np.mean, "p_loss": p_loss, "cvar": cvar, "avg_loss": avg_loss}

def _profits(df, strategy):
    """Lợi nhuận của một chiến lược, sắp theo replication để ghép cặp đúng."""
    s = df[df.strategy == strategy].sort_values("replication")
    return s["profit"].to_numpy(), s["replication"].to_numpy()

def paired_diff(df, a, b, stat="mean", B=2000, seed=7):
    """stat(a) − stat(b) và KTC 95% bootstrap ghép cặp, trong cùng một ô (scenario, t_d, B)."""
    xa, ra = _profits(df, a); xb, rb = _profits(df, b)
    assert np.array_equal(ra, rb), "hai chiến lược phải có cùng tập replication (CRN)"
    r = paired_bootstrap(xa, xb, STATS[stat], B=B, seed=seed)
    return dict(a=a, b=b, stat=stat, diff=r["diff"], lo=r["lo"], hi=r["hi"],
                excludes_zero=bool(r["lo"] > 0 or r["hi"] < 0))

def paired_table(df, cells=("scenario", "t_d", "B"), stats=("mean", "p_loss", "cvar"), B=2000, seed=7):
    """Mọi cặp chiến lược × mọi chỉ số, cho từng ô. Dùng làm bảng phụ lục và đầu vào cho H1/H2."""
    rows = []
    for key, g in df.groupby(list(cells)):
        for a, b in combinations(sorted(g.strategy.unique()), 2):
            for st in stats:
                rows.append(dict(zip(cells, key if isinstance(key, tuple) else (key,))) | paired_diff(g, a, b, st, B, seed))
    return pd.DataFrame(rows)

def _top(g):
    return g.groupby("strategy")["profit"].mean().idxmax()

def h1(df, budget=500, B=2000, seed=7):
    """H1 – đảo thứ hạng. Hai so sánh (Feedback 4 mục 1.3):
      (i)  baseline vs pandemic ở cùng t_d;  (ii) t_d = 2 vs t_d = 5 trong pandemic.
    Một so sánh được "ủng hộ" khi chiến lược đứng đầu (theo lợi nhuận TB) khác nhau giữa hai điều kiện, VÀ
    trong mỗi điều kiện, chiến lược đứng đầu hơn chiến lược đứng đầu của điều kiện kia với KTC 95% không chứa 0."""
    d = df[df.B == budget]
    rows = []
    def compare(label, g1, g2):
        t1, t2 = _top(g1), _top(g2)
        r = dict(comparison=label, top_1=t1, top_2=t2, rank_changes=t1 != t2)
        if t1 != t2:
            c1 = paired_diff(g1, t1, t2, "mean", B, seed); c2 = paired_diff(g2, t2, t1, "mean", B, seed)
            r |= dict(diff_1=c1["diff"], lo_1=c1["lo"], hi_1=c1["hi"],
                      diff_2=c2["diff"], lo_2=c2["lo"], hi_2=c2["hi"],
                      supported=bool(c1["lo"] > 0 and c2["lo"] > 0))
        else:
            r["supported"] = False
        rows.append(r)
    for td in sorted(d.t_d.unique()):
        base, pand = d[(d.scenario == "baseline") & (d.t_d == td)], d[(d.scenario == "pandemic") & (d.t_d == td)]
        if len(base) and len(pand):
            compare(f"baseline vs pandemic (t_d={td})", base, pand)
    p = d[d.scenario == "pandemic"]
    if {2, 5} <= set(p.t_d.unique()):
        compare("pandemic: t_d=2 vs t_d=5", p[p.t_d == 2], p[p.t_d == 5])
    return pd.DataFrame(rows)

def h2(df, budget=500, main_td=2, B=2000, seed=7):
    """H2 – bảo quản giảm rủi ro đuôi (S3 so với S2).
      Chính (pandemic, t_d = main_td): P(lỗ) S3 − S2 có KTC < 0  VÀ  CVaR5% S3 − S2 có KTC > 0.
      Phụ (baseline, mọi t_d): lợi nhuận TB S3 − S2 không dương có ý nghĩa (KTC dưới ≤ 0).
      Bổ sung (pandemic, t_d khác): báo cáo CVaR5% và mức lỗ trung bình, không dùng để kết luận."""
    d = df[df.B == budget]
    rows = []
    for (sc, td), g in d.groupby(["scenario", "t_d"]):
        if not {"S2", "S3"} <= set(g.strategy):
            continue
        role = ("primary" if sc == "pandemic" and td == main_td else
                "baseline_check" if sc == "baseline" else "supplementary")
        r = dict(scenario=sc, t_d=td, role=role)
        for st in ("mean", "p_loss", "cvar", "avg_loss"):
            c = paired_diff(g, "S3", "S2", st, B, seed)
            r |= {f"{st}_diff": c["diff"], f"{st}_lo": c["lo"], f"{st}_hi": c["hi"]}
        if role == "primary":
            r["supported"] = bool(r["p_loss_hi"] < 0 and r["cvar_lo"] > 0)
        elif role == "baseline_check":
            r["supported"] = bool(r["mean_lo"] <= 0)
        rows.append(r)
    return pd.DataFrame(rows)
