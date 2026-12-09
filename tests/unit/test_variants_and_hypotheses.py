"""E3 (biến thể tham số), E2 có nhiễu, kiểm định H1/H2 và metadata kết quả."""
import numpy as np
import pandas as pd
import pytest
from agrisim.config import load_params, load_scenario
from agrisim.sim.variants import apply_overrides, t_base_series

def test_t_conventions_from_proposal_A4():
    m = [1.10, 1.60, 1.25]
    assert t_base_series(6, m, "ceil") == [7, 10, 8]
    assert t_base_series(6, m, "round") == [7, 10, 8]          # 7,5 làm tròn nửa lên = 8 → trùng ceil
    assert t_base_series(6, m, "floor") == [6, 9, 7]

def test_overrides_do_not_touch_originals_and_relabel_version():
    p, sc = load_params(), load_scenario("pandemic")
    p2, sc2 = apply_overrides(p, sc, {"params.quality.salvage": 0.3, "scenario.phaseD.ship_mult": 3.0,
                                      "scenario.port.delta_port": 2, "scenario.sigma_mult": 0.5}, t_d=5)
    assert p["quality"]["salvage"] == 0.0 and sc.phases[1].ship_mult == 2.5          # bản gốc giữ nguyên
    assert p2["quality"]["salvage"] == 0.3 and sc2.phases[1].ship_mult == 3.0        # t_d = 5 -> GĐ2
    assert sc2.port_events["delta_port"] == 2 and sc2.phases[1].sigma == pytest.approx(0.05)
    assert p2["parameter_version"].startswith("v1.0+")

def test_phaseD_follows_decision_round_and_T_convention():
    p, sc = load_params(), load_scenario("pandemic")
    tcfg = {"scenarios": ["pandemic"], "T0": 6, "T_mult": [1.10, 1.60, 1.25]}
    _, sc2 = apply_overrides(p, sc, {"scenario.phaseD.lambda_mult": 2.0, "scenario.T_convention": "floor"},
                             t_d=2, t_convention_cfg=tcfg)
    assert sc2.phases[0].lambda_mult == 2.0 and sc2.phases[1].lambda_mult == 1.5
    assert [ph.T_base for ph in sc2.phases] == [6, 9, 7]
    _, base = apply_overrides(p, load_scenario("baseline"), {"scenario.T_convention": "ceil"}, 5, tcfg)
    assert base.phases[0].T_base == 6                                          # baseline không đổi T

def test_salvage_override_changes_only_rejected_lots():
    from agrisim.sim.runner import run_cell
    a = run_cell("pandemic", "S2", 500, 40, 3, 5)
    b = run_cell("pandemic", "S2", 500, 40, 3, 5, overrides={"params.quality.salvage": 0.5})
    rej = a.rejected > 0
    assert rej.any() and (~rej).any()
    assert np.allclose(a.profit[~rej], b.profit[~rej])
    assert (b.profit[rej] > a.profit[rej]).all()

def test_e2_noisy_keeps_argmax_near_d_star():
    from agrisim.agents.arbitrage import noisy_trade_size
    """B9: so Δhat_r (lưới) với Δ*_r (nghiệm đóng) trên CÙNG giá P_r của từng lần bốc."""
    r = noisy_trade_size(1000, 10000, 14.0, 0.003, np.arange(0, 4001, 10), 0.10, 2000, 1)
    assert r["median_rel_error"] < 0.01 and r["share_rel_error_le_1pct"] > 0.95
    assert r["median_in_p5_p95"] and r["d_star_p5"] < r["d_star_expected_price"] < r["d_star_p95"]
    assert r["share_at_grid_edge"] < 0.01         # hiếm: lần bốc giá rất cao làm Δ*_r vượt biên 4.000 USDG
    assert 0 < r["p_loss_at_expected_star"] < 1

def test_hypothesis_tables_on_synthetic_data():
    from agrisim.analysis.hypotheses import h1, h2, paired_table
    rng = np.random.default_rng(0); n = 400; rows = []
    mean = {("baseline", "S1"): -20, ("baseline", "S2"): 10, ("baseline", "S3"): 8,
            ("pandemic", "S1"): 60, ("pandemic", "S2"): -50, ("pandemic", "S3"): 20}
    noise = rng.normal(0, 30, n)                                               # nhiễu chung (CRN)
    for (sc, st), m in mean.items():
        for td in (2, 5):
            for rep in range(n):
                rows.append(dict(scenario=sc, strategy=st, t_d=td, B=500, replication=rep, profit=m + noise[rep]))
    df = pd.DataFrame(rows)
    v1 = h1(df, B=200)
    assert v1[v1.comparison.str.startswith("baseline vs pandemic")].supported.all()
    v2 = h2(df, B=200)
    prim = v2[v2.role == "primary"].iloc[0]
    assert prim.supported and prim.status == "supported"
    assert len(paired_table(df[df.t_d == 2], B=50)) == 2 * 3 * 3
    from agrisim.analysis.hypotheses import leaders
    ld = leaders(df, B=100).set_index(["scenario", "t_d"])
    assert ld.loc[("pandemic", 2), "leader"] == "S1" and ld.loc[("pandemic", 2), "runner_up"] == "S3"
    assert ld.loc[("pandemic", 2), "gap"] == pytest.approx(40) and ld.loc[("pandemic", 2), "gap_excludes_zero"]

def test_h2_partial_when_only_cvar_improves():
    """B4: chỉ một trong hai điều kiện đạt -> 'partial', không đổi tiêu chí sang một chỉ số."""
    from agrisim.analysis.hypotheses import h2
    n = 600; rows = []
    for rep in range(n):
        base = 10 + (rep % 50)                                     # luôn lãi, trừ đuôi bên dưới
        s2 = base if rep >= 30 else -200.0                         # 5% đuôi rất xấu
        s3 = base if rep >= 30 else -50.0                          # cùng số lần lỗ, nhưng lỗ nhẹ hơn
        rows += [dict(scenario="pandemic", strategy="S2", t_d=2, B=500, replication=rep, profit=s2),
                 dict(scenario="pandemic", strategy="S3", t_d=2, B=500, replication=rep, profit=s3)]
    prim = h2(pd.DataFrame(rows), B=200).iloc[0]
    assert prim.status == "partial" and not prim.supported

def test_metadata_has_versions_and_commit(tmp_path):
    from agrisim.sim.provenance import run_metadata, write_table
    meta = run_metadata("TEST", {"scenarios": ["pandemic"]}, N=1)
    assert meta["model_version"] and meta["parameter_version"] == "v1.0" and "pandemic" in meta["scenario_versions"]
    p = write_table(pd.DataFrame({"x": [1]}), tmp_path / "t.csv", meta)
    assert (tmp_path / "t.csv.meta.json").exists() and "git_commit" in pd.read_csv(p).columns
