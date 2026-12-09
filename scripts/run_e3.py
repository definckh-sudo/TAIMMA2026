"""CHẠY CHÍNH: E3 – độ vững của H1, H2 (bản đồ chiến lược + độ nhạy một chiều + tornado).
Ví dụ:  python scripts/run_e3.py --n 100 --bootstrap 200      (chạy thử nhanh)
        python scripts/run_e3.py --workers 8                   (chính thức: N = 2.000 mỗi ô theo config)
        python scripts/run_e3.py --parts base one_way          (bỏ heatmap)"""
import argparse, _path  # noqa: F401
from agrisim.config import RESULTS_DIR, FIGURES_DIR, load_experiment
from agrisim.sim.experiments import e3, e3_verdicts
from agrisim.sim.provenance import run_metadata, write_table, write_meta
from agrisim.analysis.summary import summary_table
from agrisim.analysis.figures import strategy_map, tornado

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=None, help="ghi đè N mỗi ô (mặc định N_per_cell)")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--bootstrap", type=int, default=None)
    ap.add_argument("--parts", nargs="+", default=["base", "one_way", "heatmap"])
    a = ap.parse_args()
    cfg = load_experiment("e3_robustness")
    Bb = a.bootstrap or cfg["bootstrap"]
    meta = run_metadata("E3", cfg, N=a.n or cfg["N_per_cell"], bootstrap=Bb, parts=a.parts)

    df = e3(a.n, a.workers, tuple(a.parts))
    write_table(df, RESULTS_DIR / "e3_results.csv", meta)
    tab = summary_table(df, by=("part", "param", "value", "scenario", "t_d", "B", "strategy"))
    write_table(tab, RESULTS_DIR / "e3_summary.csv", meta)
    ver = e3_verdicts(df, B=Bb, main_td=2, budget=cfg["budget"])
    write_table(ver, RESULTS_DIR / "e3_verdicts.csv", meta)
    print(ver[ver.part != "heatmap"].drop(columns=[c for c in ("ship_mult", "lambda_mult") if c in ver])
          .round(3).to_string(index=False))

    if "heatmap" in a.parts:
        v1_cells = {5: (2.5, 1.5), 2: (1.05, 1.0)}          # ô ứng với v1.0 theo giai đoạn khởi hành
        h = ver[ver.part == "heatmap"]
        print(f"\nHeatmap: {len(h)} ô; H2 chính không được ủng hộ ở {int((~h.H2_primary.astype(bool)).sum())} ô.")
        for t_d in sorted(df.t_d.unique()):
            p = FIGURES_DIR / f"e3_strategy_map_td{t_d}.pdf"
            strategy_map(ver, t_d, p, v1_cells.get(t_d)); write_meta(p, meta)
    if "one_way" in a.parts and "base" in a.parts:
        for t_d in sorted(df.t_d.unique()):
            p = FIGURES_DIR / f"e3_tornado_S1-S2_td{t_d}.pdf"
            tornado(df, t_d, p); write_meta(p, meta)

if __name__ == "__main__":
    main()
