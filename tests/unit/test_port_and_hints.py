"""PORT-01..03 và hint biên: tần suất port event ≈ p_port; hint không sửa trạng thái thật."""
import numpy as np
from agrisim.config import load_params, load_scenario
from agrisim.engine.scenario_engine import generate_true_path
from agrisim.engine.hints import make_hints

def test_port_frequency_close_to_config():
    sc, p = load_scenario("pandemic"), load_params()
    hits = [generate_true_path(sc, p, 3, rep).port_event[7] for rep in range(2000)]
    assert abs(np.mean(hits) - 0.30) < 0.03

def test_no_port_event_outside_window():
    tp = generate_true_path(load_scenario("pandemic"), load_params(), 3, 0)
    assert not any(tp.port_event[r] for r in (1, 2, 3, 4, 5, 10, 11, 12))

def _s2_port_delay(sc, seed):
    from agrisim.agents import STRATEGIES
    from agrisim.engine.game import GameSession
    g = GameSession(sc, load_params(), STRATEGIES["S2"](budget=500), seed=seed)
    g.run()
    return g.player.shipments[0].port_delay

def test_delta_port_read_from_scenario():
    """Lô đi vòng 5 (T_base 10) nằm trên đường suốt cửa sổ cảng 6–9, nên δ_port = 2 nhân đôi số vòng trễ
    (tối đa max_port_delay = 4); δ_port = 1 giữ nguyên hành vi cũ."""
    from dataclasses import replace
    sc1 = load_scenario("pandemic")
    sc2 = replace(sc1, port_events={**sc1.port_events, "delta_port": 2})
    seen_delay = False
    for seed in range(30):
        d1, d2 = _s2_port_delay(sc1, seed), _s2_port_delay(sc2, seed)
        assert d2 == min(2 * d1, 4)
        seen_delay |= d1 > 0
    assert seen_delay

def test_false_hint_on_stable_is_balanced():
    """Hint sai khi giá thật 'stable' phải chia đều up/down, không luôn là 'up'."""
    sc, p = load_scenario("pandemic"), load_params()
    shown = []
    for rep in range(1500):
        tp = generate_true_path(sc, p, 3, rep)
        for r in range(1, 16):
            h = make_hints(tp, sc, p, 3, rep, r)
            if h["price_hint_is_false"] and h["price_trend_true"] == "stable":
                assert h["price_trend_shown"] in ("up", "down")
                shown.append(h["price_trend_shown"] == "up")
    assert len(shown) >= 150
    assert 0.4 < np.mean(shown) < 0.6

def test_hint_does_not_change_truth():
    sc, p = load_scenario("pandemic"), load_params()
    tp = generate_true_path(sc, p, 3, 0); before = dict(tp.europe.prices)
    make_hints(tp, sc, p, 3, 0, 5)
    assert tp.europe.prices == before
