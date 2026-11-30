"""One command per paper artefact (Feedback 4, section 4.2 – online appendix).

    python scripts/reproduce.py --list
    python scripts/reproduce.py table5 fig3          # E1 table + boxplots
    python scripts/reproduce.py all --workers 8      # every table and figure at the locked N
    python scripts/reproduce.py all --quick          # small-N smoke run (NOT for the paper)
"""
import argparse
import _path  # noqa: F401  (UTF-8 output on Windows)
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable

TARGETS = {
    "tests":  ("Verification test suite (Sect. 5.1)", ["-m", "pytest", "-q"], None),
    "d7":     ("Deterministic cost-ledger cases, Excel cross-check", ["scripts/run_d7_cases.py"], None),
    "table5": ("Table 5 – E1 summary at B = 500 (data/results/e1_summary.csv, e1_H1.csv, e1_H2.csv)",
               ["scripts/run_mc.py"], "mc"),
    "fig3":   ("Fig. 3 – E1 profit boxplots, pandemic, t_d = 2 and 5 (data/figures/e1_box_*.pdf)",
               ["scripts/run_mc.py"], "mc"),
    "fig4":   ("Fig. 4 – E2 profit curve π(Δ) with Δ* (data/figures/e2_profit_curve_*.pdf)",
               ["scripts/run_mc.py"], "mc"),
    "fig5":   ("Fig. 5 – E3 optimal-strategy maps and tornado (data/figures/e3_*.pdf, e3_verdicts.csv)",
               ["scripts/run_e3.py"], "e3"),
}
QUICK = {"mc": ["--n", "300", "--bootstrap", "200"], "e3": ["--n", "60", "--bootstrap", "100"]}

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("targets", nargs="*", default=[])
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--quick", action="store_true", help="small N for a smoke run; results are not for the paper")
    a = ap.parse_args()
    if a.list or not a.targets:
        for k, (desc, *_ ) in TARGETS.items():
            print(f"{k:7s} {desc}")
        return
    names = list(TARGETS) if "all" in a.targets else a.targets
    done = set()                                     # several artefacts share one script run
    for name in names:
        desc, cmd, group = TARGETS[name]
        key = tuple(cmd)
        if key in done:
            continue
        done.add(key)
        extra = []
        if group:
            extra += ["--workers", str(a.workers)] + (QUICK[group] if a.quick else [])
        print(f"\n=== {name}: {desc}\n$ python {' '.join(cmd + extra)}", flush=True)
        subprocess.run([PY, *cmd, *extra], cwd=ROOT, check=True)

if __name__ == "__main__":
    main()
