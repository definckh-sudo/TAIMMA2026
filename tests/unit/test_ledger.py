"""IT-01, IT-02, IT-04 – bộ số kiểm thử của thầy (Feedback 3 mục 4.1, r_c = 0, ±0,01)."""
import pytest
from agrisim.core import amm, logistics, ledger

Q = amm.quote_usdg_in(1000, 10000, 1000, 0.0)

@pytest.mark.parametrize("PE,lam,T,cs,e,cold,exp", [
    (13, .010, 6, .50, 0, 0, -16.43), (13, .010, 6, .50, 0, 1, -18.65),
    (18, .015, 10, 1.25, .15, 0, 54.10), (18, .015, 11, 1.25, .15, 0, -1263.64),
    (18, .015, 10, 1.25, .15, 1, 128.61), (18, .015, 11, 1.25, .15, 1, 117.22),
    (18, .015, 13, 1.25, .15, 1, 94.71)])
def test_teacher_values(PE, lam, T, cs, e, cold, exp):
    s = logistics.survival(logistics.lambda_effective(lam, 1.0, cold, 0.5), T)
    r = ledger.export_settlement(1000, Q, Q, s, PE, e=e, c_ship=cs, C_cold=0.4, cold=cold,
                                 tau=0.08, s_min=0.85, r_c=0.0, T=T)
    assert r["net_profit"] == pytest.approx(exp, abs=0.01)

def test_capital_cost_example():
    s = logistics.survival(0.015, 10)
    r = ledger.export_settlement(1000, Q, Q, s, 18, e=.15, c_ship=1.25, C_cold=.4, cold=0,
                                 tau=.08, s_min=.85, r_c=.002, T=10)
    assert r["capital_cost"] == pytest.approx(25.27, abs=.01) and r["net_profit"] == pytest.approx(28.83, abs=.01)

def test_local_sale_pro_rata():
    r = ledger.local_sale(14, Q / 2, 1000, Q)
    assert r["allocated_cost_basis"] == pytest.approx(500)

def _shock_one_delay(salvage):
    """S2 trong cú sốc, 1 port delay (T = 11): lô bị từ chối (bộ số của thầy: π = −1.263,64 khi r_c = 0)."""
    s = logistics.survival(0.015, 11)
    return s, ledger.export_settlement(1000, Q, Q, s, 18, e=.15, c_ship=1.25, C_cold=.4, cold=0,
                                       tau=.08, s_min=.85, r_c=0.0, T=11, salvage=salvage)

@pytest.mark.parametrize("salvage", [0.0, 0.3, 0.5])
def test_salvage_on_rejected_lot(salvage):
    """B1: SalvageRecovery = rate · P_E · Q_arrived, dòng riêng (revenue bán hàng vẫn = 0), không thuế nhập khẩu."""
    s, r = _shock_one_delay(salvage)
    assert not r["accepted"] and r["import_duty"] == 0 and r["Q_sell"] == 0 and r["revenue"] == 0
    assert r["LC"] == pytest.approx(1263.64, abs=.01)                      # LC không đổi theo salvage
    assert r["Q_arrived"] == pytest.approx(Q * s)
    assert r["salvage_recovery"] == pytest.approx(salvage * 18 * Q * s)
    assert r["net_profit"] == pytest.approx(salvage * 18 * Q * s - 1263.64, abs=.01)

@pytest.mark.parametrize("salvage", [0.0, 0.3, 0.5])
def test_loss_decomposition_rejected(salvage):
    """B2: hai thành phần tách riêng, không cộng lại vào net_profit."""
    s, r = _shock_one_delay(salvage)
    assert r["deterioration_loss_value"] == pytest.approx((Q - Q * s) * 18)
    assert r["rejection_loss_value"] == pytest.approx(Q * s * 18 - r["salvage_recovery"])
    assert r["net_profit"] == pytest.approx(r["revenue"] + r["salvage_recovery"] - r["LC"])

def test_salvage_ignored_when_accepted():
    s = logistics.survival(0.015, 10)
    a = ledger.export_settlement(1000, Q, Q, s, 18, e=.15, c_ship=1.25, C_cold=.4, cold=0,
                                 tau=.08, s_min=.85, r_c=0.0, T=10, salvage=0.5)
    assert a["salvage_recovery"] == 0 and a["net_profit"] == pytest.approx(54.10, abs=.01)
    assert a["deterioration_loss_value"] == pytest.approx(18 * Q * (1 - s)) and a["rejection_loss_value"] == 0

def test_mean_loss_cond():
    """B5: độ lớn dương của lỗ trung bình, chỉ trên các lần lỗ; N/A (NaN) khi không có lần lỗ nào."""
    import math
    from agrisim.core.metrics import mean_loss_cond
    assert mean_loss_cond([-10, -30, 5, 20]) == pytest.approx(20)
    assert math.isnan(mean_loss_cond([1, 2, 3]))

def test_boundaries():
    assert logistics.survival(0.0, 10) == 1.0
    assert logistics.survival(0.01, 8) < logistics.survival(0.01, 6)
