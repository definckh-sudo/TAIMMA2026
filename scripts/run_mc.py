"""CHẠY CHÍNH: Monte Carlo E1 (H1, H2) và E2 (H3), kèm kiểm định bootstrap ghép cặp và metadata.
Ví dụ:  python scripts/run_mc.py --n 200            (chạy nhanh để thử)
        python scripts/run_mc.py --workers 8          (chạy chính thức N = 10.000 theo config)"""
import argparse, _path  # noqa: F401
import pandas as pd
from agrisim.config import RESULTS_DIR, FIGURES_DIR, load_experiment
from agrisim.sim.experiments import e1, e2, e2_noisy
from agrisim.sim.provenance import run_metadata, write_table, write_meta
from agrisim.analysis.summary import summary_table
from agrisim.analysis.hypotheses import paired_table, h1, h2, leaders
from agrisim.analysis.figures import boxplot_profit, profit_curves

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=None, help="ghi đè N (mặc định theo config)")
    ap.add_argument("--workers", type=int, default=1, help="số tiến trình chạy song song")
    ap.add_argument("--bootstrap", type=int, default=None, help="ghi đè số lần bootstrap (mặc định theo config)")
    a = ap.parse_args()
    cfg1, cfg2 = load_experiment("e1_strategies"), load_experiment("e2_trade_size")
    Bb = a.bootstrap or cfg1["bootstrap"]
    main_B = cfg1.get("main_budget", 500)
    meta = run_metadata("E1", cfg1, N=a.n or cfg1["N"], bootstrap=Bb)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True); FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    # ---- E1
    df = e1(a.n, a.workers)
    write_table(df, RESULTS_DIR / "e1_results.csv", meta)
    tab = summary_table(df); write_table(tab, RESULTS_DIR / "e1_summary.csv", meta)
    main = df[df.B == main_B]
    write_table(paired_table(main, B=Bb), RESULTS_DIR / "e1_paired_B500.csv", meta)
    v1, v2 = h1(df, main_B, Bb), h2(df, main_B, cfg1.get("h2_main_td", 2), Bb)
    lead = leaders(df, main_B, Bb)
    write_table(v1, RESULTS_DIR / "e1_H1.csv", meta); write_table(v2, RESULTS_DIR / "e1_H2.csv", meta)
    write_table(lead, RESULTS_DIR / "e1_leaders.csv", meta)
    cols = ["scenario", "t_d", "strategy", "mean", "p_loss", "cvar", "mean_loss_cond", "rank_mean", "rank_cvar"]
    print(tab[tab.B == main_B][cols].round(2).to_string(index=False))
    print("\nChiến lược đứng đầu và khoảng cách với chiến lược kế tiếp:"); print(lead.round(2).to_string(index=False))
    print("\nH1:"); print(v1.round(2).to_string(index=False))
    print("\nH2 (S3 - S2):"); print(v2[["scenario", "t_d", "role", "p_loss_diff", "p_loss_lo", "p_loss_hi",
                                       "cvar_diff", "cvar_lo", "cvar_hi", "status"]].round(3).to_string(index=False))
    for t_d in sorted(df.t_d.unique()):
        p = FIGURES_DIR / f"e1_box_pandemic_B{main_B}_td{t_d}.pdf"
        boxplot_profit(df, "pandemic", main_B, p, t_d=t_d); write_meta(p, meta)

    # ---- E2
    meta2 = run_metadata("E2", cfg2)
    det = pd.DataFrame(e2()); write_table(det, RESULTS_DIR / "e2_deterministic.csv", meta2)
    noisy = e2_noisy()
    nz = pd.DataFrame([{k: v for k, v in r.items() if k not in ("curve", "grid")} for r in noisy])
    write_table(nz, RESULTS_DIR / "e2_noisy.csv", meta2)
    print("\nE2 xác định:"); print(det.round(4).to_string(index=False))
    print("\nE2 có nhiễu:"); print(nz.round(4).to_string(index=False))
    g = cfg2["grid"]; grid = range(g["start"], g["stop"] + 1, g["step"])
    for f in cfg2["fees"]:
        p = FIGURES_DIR / f"e2_profit_curve_f{f:g}.pdf"
        profit_curves([tuple(x) for x in cfg2["pools"]], f, cfg2["P_m_asia"], grid, p,
                      noisy={tuple(r["pool"]): r for r in noisy if r["f"] == f})
        write_meta(p, meta2)

if __name__ == "__main__":
    main()
