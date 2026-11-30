"""Chạy trọn ván 15 vòng: luồng vòng, D1 (thời điểm đến), D6 (chặn shipment muộn), log liên tục."""
import pytest
from agrisim.config import load_params, load_scenario
from agrisim.agents import STRATEGIES
from agrisim.engine.game import GameSession

def _run(sc, st, **kw):
    g = GameSession(load_scenario(sc), load_params(), STRATEGIES[st](budget=500, **kw), seed=1, replication=0)
    return g, g.run()

def test_baseline_shipment_arrives_after_T_base():
    g, res = _run("baseline", "S2")
    sh = g.player.shipments[0]
    assert sh.settlement["arrival_round"] == 5 + 6 and sh.port_delay == 0

def test_pandemic_runs_and_settles():
    g, res = _run("pandemic", "S3")
    assert all(s.status.value != "in_transit" for s in g.player.shipments)
    assert [e.seq for e in g.events] == list(range(1, len(g.events) + 1))

def test_cancel_is_logged_without_changing_state():
    from agrisim.agents.base import Strategy
    from agrisim.domain.events import EventType
    from agrisim.engine.actions import Action

    class CancelOnly(Strategy):
        def decide(self, obs):
            return [Action("cancel")] if obs["round"] == 3 else []

    g = GameSession(load_scenario("baseline"), load_params(), CancelOnly(), seed=1)
    res = g.run()
    cancels = [e for e in g.events if e.event_type == EventType.ACTION_CANCEL]
    assert len(cancels) == 1 and cancels[0].round == 3
    assert res["profit"] == 0 and res["n_shipments"] == 0

def test_log_ui_accepts_only_ui_events():
    import pytest
    from agrisim.domain.events import EventType
    g = GameSession(load_scenario("baseline"), load_params(), None, seed=1)
    g.log_ui(1, EventType.DASHBOARD_VIEW, {"panel": "risk"})
    assert g.events[-1].event_type == EventType.DASHBOARD_VIEW and g.events[-1].actor == "player"
    with pytest.raises(ValueError):
        g.log_ui(1, EventType.SWAP_CONFIRM)

def test_log_ui_carries_link_keys():
    """Biên bản Phần V.2: sự kiện UI liên kết được session/run, round, phase, action_id, state_version, mã giả danh."""
    from agrisim.domain.events import EventType
    g = GameSession(load_scenario("pandemic"), load_params(), None, seed=1, player_id="anon-07", session_id="S-1")
    g.log_ui(5, EventType.QUOTE_VIEW, {"usdg_in": 500}, action_id="A12")
    p = g.events[-1].payload
    assert p["session_id"] == "S-1" and p["phase"] == 2 and p["action_id"] == "A12"
    assert p["pseudonymous_player_id"] == "anon-07" and p["state_version"] == 0 and p["usdg_in"] == 500

@pytest.mark.parametrize("t_d,phase,T_base,c_mult", [(2, 1, 6, 1.05), (5, 2, 10, 2.5)])
def test_end_to_end_one_replication(t_d, phase, T_base, c_mult):
    """Biên bản Phần V.3: một replication end-to-end cho t_d = 2 và 5 – thời điểm đến, vòng settlement,
    chất lượng, accepted, sổ chi phí khớp lợi nhuận, và các trường B6 ghi đúng."""
    from agrisim.sim.runner import run_cell
    g, res = _run("pandemic", "S3", decision_round=t_d)
    sh = g.player.shipments[0]; s = sh.settlement
    assert sh.phase_depart == phase and sh.T_base == T_base
    assert s["arrival_round"] == t_d + T_base + sh.port_delay and sh.elapsed_rounds == sh.T_total
    lam = 0.01 * g.scenario.phases[phase - 1].lambda_mult * 0.5
    assert s["s_T"] == pytest.approx((1 - lam) ** sh.T_total) and s["accepted"] == (s["s_T"] >= 0.85)
    assert res["profit"] == pytest.approx(s["net_profit"])                  # cả lô đi xuất: lợi nhuận = π của lô
    row = run_cell("pandemic", "S3", 500, 1, 1, t_d).iloc[0]
    assert row.departure_phase == phase and row.c_ship_multiplier == c_mult and row.T_base_departure == T_base

def test_d6_blocks_late_shipment():
    g, res = _run("pandemic", "S2", decision_round=12)    # 12 + 8 > 15
    assert res["n_shipments"] == 0
    assert any(e.payload.get("reason_code") == "SHIPMENT_CANNOT_ARRIVE_BEFORE_END" for e in g.events)
