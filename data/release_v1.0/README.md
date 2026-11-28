# AgriSim Global v1.0 – official simulation outputs

Produced by tag **`v1.0`** (commit `b65c2b0`, model 1.0.0, parameters v1.0, scenarios baseline v1.0 and
pandemic v1.0) with `python scripts/reproduce.py all --workers 11` on 28/11/2026. Every file has a sibling
`.meta.json` recording versions, seed (20261106), N, bootstrap count, git commit (`git_dirty: false`) and command.
`run_log.txt` is the full console output of that run (tests 54/54, D7 cases, E1, E2, E3).

| Paper artefact | File |
|---|---|
| Table 5 – E1 summary (all B, t_d; body uses B = 500) | `results/e1_summary.csv` |
| E1 paired comparisons, B = 500 | `results/e1_paired_B500.csv` |
| H1 (three comparisons) / leaders and runner-up | `results/e1_H1.csv`, `results/e1_leaders.csv` |
| H2 (S3 − S2) | `results/e1_H2.csv` |
| E1 replication-level data (480,000 rows) | `results/e1_results.csv.gz` |
| Fig. 3 – E1 boxplots, pandemic, B = 500, t_d = 2 and 5 | `figures/e1_box_pandemic_B500_td{2,5}.pdf` |
| E2 / H3 deterministic and noisy | `results/e2_deterministic.csv`, `results/e2_noisy.csv` |
| Fig. 4 – E2 profit curves | `figures/e2_profit_curve_f{0,0.003}.pdf` |
| E3 summary and verdicts | `results/e3_summary.csv`, `results/e3_verdicts.csv` |
| Fig. 5 – E3 strategy maps and tornado | `figures/e3_strategy_map_td{2,5}.pdf`, `figures/e3_tornado_S1-S2_td{2,5}.pdf` |

`e3_results.csv` (replication level, about 1.9 million rows, 513 MB) is not stored because it exceeds the
GitHub file limit. Regenerate it exactly with `git checkout v1.0 && python scripts/run_e3.py --workers 8`; its
SHA-256 is in `results/e3_results.csv.sha256` and its metadata in `results/e3_results.csv.meta.json`.
Results do not depend on the number of workers.

Licence: CC BY 4.0 (see `DATA_LICENSE.md`). Scenario values are synthetic.
