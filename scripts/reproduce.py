"""One command per paper artefact (online appendix). Numbering follows the paper: Table 4, Fig. 2-3, Sect. 5.

    python scripts/reproduce.py --list
    python scripts/reproduce.py table4               # E1 (Table 4, H1, H2) and E2 in one run
    python scripts/reproduce.py all --workers 8      # every experiment at the locked N
    python scripts/reproduce.py all --quick          # small-N smoke run (NOT for the paper)
    python scripts/reproduce.py paperfigs            # redraw Fig. 2-3 from data/release_v1.0 (no rerun)
"""
import argparse
import _path  # noqa: F401  (UTF-8 output on Windows)
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable

TARGETS = {
    "tests":  ("Verification test suite (Sect. 4.4)", ["-m", "pytest", "-q"], None),
    "d7":     ("Deterministic cost-ledger cases, hand-calculation cross-check", ["scripts/run_d7_cases.py"], None),
    "table4": ("Table 4 - E1 outcomes, H1, H2 (Sect. 5.1; data/results/e1_*.csv)", ["scripts/run_mc.py"], "mc"),
    "e2":     ("E2 / H3 - AMM trade optimum (Sect. 5.2; data/results/e2_*.csv)", ["scripts/run_mc.py"], "mc"),
    "e3":     ("E3 - robustness (Sect. 5.3; data/results/e3_verdicts.csv, e3_summary.csv)", ["scripts/run_e3.py"], "e3"),
}
# Paper figures are redrawn from the frozen release data, so they are not part of "all" (which reruns experiments).
EXTRA = {
    "paperfigs": ("Fig. 2 and Fig. 3 of the paper, redrawn from data/release_v1.0 (docs/paper_figures/)",
                  ["scripts/export_paper_figures.py"], None),
}
ALIASES = {"table5": "table4", "fig3": "table4", "fig4": "e2", "fig5": "e3", "fig2": "paperfigs"}   # earlier names
QUICK = {"mc": ["--n", "300", "--bootstrap", "200"], "e3": ["--n", "60", "--bootstrap", "100"]}

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("targets", nargs="*", default=[])
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--quick", action="store_true", help="small N for a smoke run; results are not for the paper")
    a = ap.parse_args()
    if a.list or not a.targets:
        for k, (desc, *_ ) in {**TARGETS, **EXTRA}.items():
            print(f"{k:9s} {desc}")
        return
    names = list(TARGETS) if "all" in a.targets else [ALIASES.get(t, t) for t in a.targets]
    done = set()                                     # several artefacts share one script run
    for name in names:
        desc, cmd, group = {**TARGETS, **EXTRA}[name]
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
