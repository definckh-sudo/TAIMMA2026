"""Kiểm định H1, H2 theo tiêu chí đã KHÓA trong biên bản chốt 12 điểm (B3, B4, B5) – khớp hồ sơ chuyên gia
final mục 6.6, Feedback 2 mục 1.4, Feedback 4 mục 1.3. Không sửa tiêu chí sau khi xem kết quả chính thức.

Mọi so sánh là ghép cặp theo replication (common random numbers) và dùng bootstrap 95% (core.metrics).
"""
from itertools import combinations
import numpy as np
import pandas as pd
from ..core.metrics import paired_bootstrap, cvar, p_loss, mean_loss_cond

STATS = {"mean": np.mean, "p_loss": p_loss, "cvar": cvar, "mean_loss_cond": mean_loss_cond}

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

def _ranking(g):
    return g.groupby("strategy")["profit"].mean().sort_values(ascending=False)

def leaders(df, budget=500, B=2000, seed=7):
    """B3: mỗi điều kiện (scenario, t_d) – chiến lược đứng đầu theo lợi nhuận ròng TB, chiến lược kế tiếp,
    khoảng cách giữa hai chiến lược đó và KTC 95% ghép cặp."""
    rows = []
    for (sc, td), g in df[df.B == budget].groupby(["scenario", "t_d"]):
        rk = _ranking(g)
        top, second = rk.index[0], rk.index[1]
        c = paired_diff(g, top, second, "mean", B, seed)
        rows.append(dict(scenario=sc, t_d=td, leader=top, leader_mean=rk.iloc[0], runner_up=second,
                         runner_up_mean=rk.iloc[1], gap=c["diff"], gap_lo=c["lo"], gap_hi=c["hi"],
                         gap_excludes_zero=c["excludes_zero"]))
    return pd.DataFrame(rows)

def h1(df, budget=500, B=2000, seed=7):
    """H1 – đảo thứ hạng ở cấp DANH TÍNH chiến lược S1–S4 (B3; không đòi đổi nhóm nội địa/xuất khẩu).
    Ba so sánh đăng ký trước: baseline vs pandemic ở t_d = 5; baseline vs pandemic ở t_d = 2;
    pandemic t_d = 2 vs t_d = 5. Ủng hộ khi chiến lược đứng đầu khác nhau giữa hai điều kiện, VÀ trong mỗi
    điều kiện, chiến lược đứng đầu hơn chiến lược đứng đầu của điều kiện kia với KTC 95% ghép cặp không chứa 0.
    Cột route_change cho biết chuyển đổi có đổi cả nhóm route (S1 nội địa ↔ S2/S3 xuất khẩu) hay không."""
    d = df[df.B == budget]
    route = {"S1": "domestic", "S2": "export", "S3": "export", "S4": "adaptive"}
    rows = []
    def compare(label, g1, g2):
        t1, t2 = _ranking(g1).index[0], _ranking(g2).index[0]
        r = dict(comparison=label, top_1=t1, top_2=t2, rank_changes=t1 != t2,
                 route_change=route.get(t1) != route.get(t2))
        if t1 != t2:
            c1 = paired_diff(g1, t1, t2, "mean", B, seed); c2 = paired_diff(g2, t2, t1, "mean", B, seed)
            r |= dict(diff_1=c1["diff"], lo_1=c1["lo"], hi_1=c1["hi"],
                      diff_2=c2["diff"], lo_2=c2["lo"], hi_2=c2["hi"],
                      supported=bool(c1["lo"] > 0 and c2["lo"] > 0))
        else:
            r["supported"] = False
        rows.append(r)
    for td in sorted(d.t_d.unique(), reverse=True):                    # t_d = 5 trước, như biên bản
        base, pand = d[(d.scenario == "baseline") & (d.t_d == td)], d[(d.scenario == "pandemic") & (d.t_d == td)]
        if len(base) and len(pand):
            compare(f"baseline vs pandemic (t_d={td})", base, pand)
    p = d[d.scenario == "pandemic"]
    if {2, 5} <= set(p.t_d.unique()):
        compare("pandemic: t_d=2 vs t_d=5", p[p.t_d == 2], p[p.t_d == 5])
    return pd.DataFrame(rows)

def h2(df, budget=500, main_td=2, B=2000, seed=7):
    """H2 – bảo quản giảm rủi ro đuôi (B4). Hiệu số luôn theo thứ tự S3 − S2.
      Chính (pandemic, t_d = main_td): ΔP(loss) < 0 với KTC nằm hẳn dưới 0 VÀ ΔCVaR5 > 0 với KTC nằm hẳn trên 0.
        status = supported (cả hai) | partial (một trong hai) | not_supported (không cái nào).
      Đối chứng (baseline, mọi t_d): S3 không có lợi thế lợi nhuận TB (cận dưới KTC của Δmean ≤ 0).
      Bổ sung (pandemic, t_d khác): chỉ báo cáo ΔCVaR5 và Δ mức lỗ có điều kiện; không kết luận."""
    d = df[df.B == budget]
    rows = []
    for (sc, td), g in d.groupby(["scenario", "t_d"]):
        if not {"S2", "S3"} <= set(g.strategy):
            continue
        role = ("primary" if sc == "pandemic" and td == main_td else
                "baseline_check" if sc == "baseline" else "supplementary")
        r = dict(scenario=sc, t_d=td, role=role)
        for st in ("mean", "p_loss", "cvar", "mean_loss_cond"):
            c = paired_diff(g, "S3", "S2", st, B, seed)
            r |= {f"{st}_diff": c["diff"], f"{st}_lo": c["lo"], f"{st}_hi": c["hi"]}
        if role == "primary":
            ok_p, ok_c = bool(r["p_loss_hi"] < 0), bool(r["cvar_lo"] > 0)
            r["status"] = "supported" if ok_p and ok_c else "partial" if ok_p or ok_c else "not_supported"
            r["supported"] = ok_p and ok_c
        elif role == "baseline_check":
            r["status"] = "consistent" if r["mean_lo"] <= 0 else "S3_advantage"
            r["supported"] = bool(r["mean_lo"] <= 0)
        rows.append(r)
    return pd.DataFrame(rows)
