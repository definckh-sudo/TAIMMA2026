"""Tác tử H3: quét cỡ lệnh Δ trên lưới, so argmax với nghiệm đóng Δ* (E2, UT-05)."""
import numpy as np
from ..core import amm
from ..core.pricing import market_price

def profit_curve(X, Y, P_market, f, grid):
    grid = np.asarray(grid, dtype=float)
    return grid, amm.arbitrage_profit(X, Y, grid, P_market, f)

def argmax_vs_analytic(X, Y, P_market, f, step=0.5, stop=4000):
    g, prof = profit_curve(X, Y, P_market, f, np.arange(0, stop + step / 2, step))
    d_star = amm.optimal_trade_size(X, Y, P_market, f)
    return dict(grid_argmax=g[prof.argmax()], d_star=d_star, max_profit=prof.max(),
                rel_error=abs(g[prof.argmax()] - d_star) / d_star)

def noisy_trade_size(X, Y, P_expected, f, grid, sigma, N, seed):
    """Biến thể có nhiễu của E2 – tiêu chí H3 theo biên bản chốt B9.
    Với mỗi lần bốc r: giá thực P_r = P_expected·exp(ε_r − σ²/2), ε_r ~ N(0, σ²) (cùng dạng EQ07);
    Δ*_r = nghiệm đóng EQ18 tại P_r; Δhat_r = argmax trên lưới của π(Δ; P_r) với CÙNG P_r.
    Báo cáo: sai lệch tương đối |Δhat_r − Δ*_r| / Δ*_r (trung vị, tỷ lệ ≤ 1%), dải P5–P95 của Δ*_r
    (độ biến thiên của nghiệm tham chiếu, KHÔNG phải KTC), tiêu chí median(Δhat_r) ∈ [P5(Δ*_r), P95(Δ*_r)],
    và tỷ lệ Δhat_r dồn ở biên lưới. Lần bốc không có cơ hội arbitrage (Δ*_r ≤ 0) bị loại và đếm riêng.
    Bổ sung: rủi ro khi người chơi chọn Δ* theo giá kỳ vọng nhưng bán ở P_r (π trung bình, SD, P(lỗ))."""
    grid = np.asarray(grid, dtype=float)
    rng = np.random.default_rng(seed)
    P = market_price(P_expected, 1.0, rng.normal(0.0, sigma, N), sigma)
    out = amm.quote_usdg_in(X, Y, grid, f)                       # lượng gạo nhận theo từng Δ (không phụ thuộc P)
    d_hat = grid[(P[:, None] * out[None, :] - grid[None, :]).argmax(axis=1)]
    d_star_r = amm.optimal_trade_size(X, Y, P, f)
    ok = d_star_r > 0
    rel = np.abs(d_hat[ok] - d_star_r[ok]) / d_star_r[ok]
    lo, hi = np.quantile(d_star_r[ok], [0.05, 0.95])
    med_hat = float(np.median(d_hat[ok]))
    at_edge = (d_hat[ok] <= grid[0]) | (d_hat[ok] >= grid[-1])
    d_star = amm.optimal_trade_size(X, Y, P_expected, f)
    pi_at_star = P * amm.quote_usdg_in(X, Y, d_star, f) - d_star
    exp_curve = P.mean() * out - grid
    return dict(d_star_expected_price=d_star, n_draws=N, n_no_arbitrage=int((~ok).sum()),
                median_rel_error=float(np.median(rel)), share_rel_error_le_1pct=float((rel <= 0.01).mean()),
                max_rel_error=float(rel.max()), d_star_p5=lo, d_star_p95=hi, median_d_hat=med_hat,
                median_in_p5_p95=bool(lo <= med_hat <= hi), share_at_grid_edge=float(at_edge.mean()),
                pi_mean_at_expected_star=pi_at_star.mean(), pi_sd_at_expected_star=pi_at_star.std(ddof=1),
                p_loss_at_expected_star=float((pi_at_star < 0).mean()),
                curve=exp_curve, grid=grid)
