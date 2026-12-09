"""Định nghĩa E1–E3 (Feedback 3 mục 5.2; Feedback 4 mục 1.3 và 4.2). Chỉ ghép job và gọi runner;
không viết công thức. E3 ghi đè tham số qua sim.variants và gắn parameter_version của biến thể."""
import numpy as np
import pandas as pd
from ..config import load_experiment
from .runner import run_experiment, run_jobs, decision_rounds

# ---------------------------------------------------------------- E1
def e1(N=None, workers=1):
    return run_experiment(load_experiment("e1_strategies"), N, workers)

# ---------------------------------------------------------------- E2
def _grid(cfg):
    g = cfg["grid"]
    return np.arange(g["start"], g["stop"] + g["step"] / 2, g["step"])

def e2():
    """Benchmark xác định: argmax trên lưới (bước theo config) so với nghiệm đóng Δ*."""
    from ..agents.arbitrage import argmax_vs_analytic
    cfg = load_experiment("e2_trade_size")
    return [dict(pool=p, f=f, **argmax_vs_analytic(p[0], p[1], cfg["P_m_asia"], f,
                                                   step=cfg["grid"]["step"], stop=cfg["grid"]["stop"]))
            for p in cfg["pools"] for f in cfg["fees"]]

def e2_noisy(N=None):
    """Biến thể giá bán có nhiễu σ = noise_sigma (đường E[π(Δ)] trả kèm để vẽ hình)."""
    from ..agents.arbitrage import noisy_trade_size
    cfg = load_experiment("e2_trade_size")
    return [dict(pool=p, f=f, sigma=cfg["noise_sigma"],
                 **noisy_trade_size(p[0], p[1], cfg["P_m_asia"], f, _grid(cfg), cfg["noise_sigma"],
                                    N or cfg["N"], cfg["seed"]))
            for p in cfg["pools"] for f in cfg["fees"]]

# ---------------------------------------------------------------- E3
def _frange(start, stop, step):
    return [round(v, 6) for v in np.arange(start, stop + step / 2, step)]

def e3_jobs(cfg=None, N=None, parts=("base", "one_way", "heatmap")):
    """Danh sách ô E3. Mỗi ô mang tags để phân tích: part, param, value (một chiều) hoặc ship_mult/lambda_mult."""
    cfg = cfg or load_experiment("e3_robustness")
    N = N or cfg["N_per_cell"]
    common = dict(budget=cfg["budget"], N=N, seed=cfg["seed"], t_convention_cfg=cfg.get("T_convention"))
    jobs = []
    def add(sc, td, overrides, tags):
        for st in cfg["strategies"]:
            jobs.append(dict(scenario_id=sc, strategy=st, decision_round=td, overrides=overrides,
                             tags=tags, **common))
    for td in decision_rounds(cfg):
        if "base" in parts:
            for sc in cfg["scenarios"]:
                add(sc, td, None, dict(part="base", param="v1.0", value="v1.0"))
        if "one_way" in parts:
            for key, values in cfg["one_way"].items():
                for v in values:
                    for sc in cfg["scenarios"]:
                        add(sc, td, {key: v}, dict(part="one_way", param=key, value=str(v)))
        if "heatmap" in parts:
            h = cfg["heatmap"]
            for s in _frange(*h["ship_mult"]):
                for l in _frange(*h["lambda_mult"]):
                    add(h["scenario"], td, {"scenario.phaseD.ship_mult": s, "scenario.phaseD.lambda_mult": l},
                        dict(part="heatmap", param="ship_mult x lambda_mult", value=f"{s}x{l}",
                             ship_mult=s, lambda_mult=l))
    return jobs

def e3(N=None, workers=1, parts=("base", "one_way", "heatmap")):
    return run_jobs(e3_jobs(N=N, parts=parts), workers)

def e3_verdicts(df, B=2000, main_td=2, budget=500):
    """H1/H2 cho từng biến thể E3. Biến thể một chiều: áp cho cả baseline và pandemic.
    Ô heatmap: chỉ đổi pandemic, baseline lấy từ biến thể gốc (part = base). Trả một bảng 'vùng giả thuyết'."""
    from ..analysis.hypotheses import h1, h2
    base_bl = df[(df.part == "base") & (df.scenario == "baseline")]
    rows = []
    for (part, param, value), g in df.groupby(["part", "param", "value"], sort=False):
        full = pd.concat([base_bl, g[g.scenario == "pandemic"]]) if part == "heatmap" else g
        r = dict(part=part, param=param, value=value)
        if part == "heatmap":
            r |= dict(ship_mult=g.ship_mult.iloc[0], lambda_mult=g.lambda_mult.iloc[0])
        for td in sorted(full.t_d.unique()):
            p = full[(full.scenario == "pandemic") & (full.t_d == td)]
            r[f"best_pandemic_td{td}"] = p.groupby("strategy")["profit"].mean().idxmax()
        v1 = h1(full, budget, B)
        for _, row in v1.iterrows():
            r[f"H1[{row.comparison}]"] = row.supported
        v2 = h2(full[full.scenario == "pandemic"] if part == "heatmap" else full, budget, main_td, B)
        prim = v2[v2.role == "primary"]
        if len(prim):
            r["H2_primary"] = bool(prim.supported.iloc[0]); r["H2_status"] = prim.status.iloc[0]
            r["H2_p_loss_diff"] = prim.p_loss_diff.iloc[0]; r["H2_cvar_diff"] = prim.cvar_diff.iloc[0]
        chk = v2[v2.role == "baseline_check"]
        if len(chk):
            r["H2_baseline_check"] = bool(chk.supported.all())
        rows.append(r)
    return pd.DataFrame(rows)
