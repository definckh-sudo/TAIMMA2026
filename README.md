# AgriSim Global – simulation core

Simulation core of **AgriSim Global**, a serious game that combines AMM-based price formation (a constant-product
rice–USDG pool), perishable-goods logistics (lead time, port congestion, quality decay, climate-controlled
containers) and scenario-driven risk decisions (a three-phase *Pandemic Shock*). This repository is the online
appendix of the paper: every number, table and figure in the paper is produced by the code and configuration here.

A single set of formulas (`src/agrisim/core`) is shared by the playable game, the Monte Carlo experiments, the test
suite and the Excel cross-check, so the model that is verified computationally is the model students play.

> Scenario values are synthetic. Parameters are labelled *Calibrated*, *Design* or *Proxy* in
> `config/parameters_v1.0.json` and in the model specification; Design and Proxy values are not estimates of real
> rice markets.

## Quick start
```bash
python -m venv .venv && .venv/Scripts/activate     # Windows (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python -m pytest -q                                 # verification tests
python scripts/run_demo.py                          # S1–S4 on one baseline and one pandemic path
python scripts/run_game.py --strategy S3            # one 15-round game, SQLite event log + CSV export
```

## Reproducing the paper
```bash
python scripts/reproduce.py --list                  # artefact -> command
python scripts/reproduce.py all --workers 8         # all tables and figures at the locked sample sizes
python scripts/reproduce.py all --quick             # fast smoke run (small N, not for the paper)
```

| Artefact | Command | Output (`data/`) |
|---|---|---|
| Verification tests (Sect. 5.1) | `python -m pytest -q` | console |
| Table 5 – E1 strategy comparison, B = 500 | `python scripts/run_mc.py` | `results/e1_summary.csv`, `e1_leaders.csv`, `e1_paired_B500.csv`, `e1_H1.csv`, `e1_H2.csv` |
| Fig. 3 – E1 profit distributions | `python scripts/run_mc.py` | `figures/e1_box_pandemic_B500_td{2,5}.pdf` |
| Fig. 4 – E2 profit vs. trade size | `python scripts/run_mc.py` | `figures/e2_profit_curve_f*.pdf`, `results/e2_*.csv` |
| Fig. 5 – E3 robustness | `python scripts/run_e3.py` | `figures/e3_strategy_map_td*.pdf`, `e3_tornado_*.pdf`, `results/e3_verdicts.csv` |

**Official v1.0 outputs** (produced from tag `v1.0`, cited in the paper) are in `data/release_v1.0/`; see its README.
`data/results/` and `data/figures/` are local, git-ignored outputs of new runs.

## Versioned paper release

The paper must cite the immutable [`v1.0` release tag](https://github.com/definckh-sudo/TAIMMA2026/tree/v1.0),
not a development branch. To reproduce the released model state, use:

```bash
git checkout v1.0
```

`data/baseline_v0.1/` is a pre-release model-v0.1 reference run retained only for regression comparison.
It is not a source of tables, figures, or numerical claims in the paper. Use `data/release_v1.0/` exclusively
for paper results.

Every result file `X.csv`/`X.pdf` has a sibling `X.meta.json` recording the model version, parameter version,
scenario versions, seed, sample size, bootstrap count, git commit (with a dirty flag) and the exact command.
Result rows also carry `model_version`, `parameter_version` and `git_commit`.

Experiment protocol (locked before the main run): seed 20261106; common random numbers across strategies and
decision rounds; E1 N = 10,000 per cell, E3 N = 2,000 per cell; CVaR at 5 %; 2,000 paired bootstrap resamples for
95 % confidence intervals. See `config/experiments/*.json`.

Locked decision rules (team decision memo, 12 items; summarised in `docs/open_items.md`):
- **H1** – strategy-level ranking reversal: the leading strategy (mean net profit) differs between the two
  conditions and each leader beats the other with a paired 95 % CI excluding 0. Comparisons: baseline vs pandemic
  at t_d = 5 and at t_d = 2; pandemic t_d = 2 vs t_d = 5. `route_change` flags whether the domestic/export route
  also changes.
- **H2** – pandemic, t_d = 2: ΔP(loss) = S3 − S2 with CI entirely below 0 **and** ΔCVaR5 = S3 − S2 with CI entirely
  above 0 (`supported`); one of the two only = `partial`. Baseline: no significant mean-profit advantage for S3.
  t_d = 5: CVaR5 and conditional mean loss reported only.
- **H3 (noisy)** – per price draw P_r: grid optimum Δhat_r vs closed form Δ*_r; median(Δhat_r) within
  [P5, P95] of Δ*_r; median relative error and share ≤ 1 % reported.
- Salvage recovery = rate · P_Europe · Q_arrived for rejected lots only, no import duty, a separate ledger line.
  Loss decomposition: deterioration loss = (Q0 − Q_arrived) · P_Europe; rejection loss = 1(rejected) ·
  (Q_arrived · P_Europe − salvage). Conditional mean loss = mean(−π | π < 0), N/A if no loss.

## Repository layout
```
config/        parameters_v1.0.json, scenarios/ (baseline, pandemic), experiments/ (E1–E3)
src/agrisim/
  core/        pure formulas: AMM, pricing, NPC, quality decay, cost ledger, Monte Carlo metrics
  domain/      entities: pool, market path, player, shipment, NPC trader, events
  engine/      seeded scenario engine, hints, action validation, 9-step round, game session
  agents/      strategies S1–S4, arbitrage agent for E2
  storage/     SQLite schema (ERD), event log writer, CSV export
  sim/         Monte Carlo runner (parallel), E1–E3 definitions, parameter variants, provenance
  analysis/    summary tables, H1/H2 tests (paired bootstrap), figures, debrief
scripts/       entry points (run_*.py, reproduce.py)
tests/         unit, integration and regression tests
excel/         Excel workbook of the deterministic cost-ledger cases and its generator
docs/          ERD, open items, Vietnamese README
```
Layering rule: lower layers never import higher ones; `sim/` and `scripts/` never re-implement formulas.

## Data policy
No participant data is stored in this repository. Pilot logs use pseudonymous IDs and are kept outside the repo.
Interface screenshots, decorative assets, and other visual material are not published until their provenance and
licensing have been verified. The paper uses only data-derived vector figures generated by the repository scripts.

## Licence
Code: MIT (`LICENSE`). Simulation outputs released by the team: CC BY 4.0. Pilot data is never released here.
See `DATA_LICENSE.md`.
