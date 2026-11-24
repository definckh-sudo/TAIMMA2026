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
    """Biến thể có nhiễu của E2 (Feedback 3 mục 5.2): người chơi chọn Δ theo giá kỳ vọng P_expected, nhưng bán
    ở giá thực P = P_expected·exp(ε − σ²/2), ε ~ N(0, σ²) (cùng dạng EQ07, E[P] = P_expected).
    Trả: đường E[π(Δ)] ước lượng từ N lần bốc, argmax của nó, phân phối π tại Δ*, và phân phối Δ*(P) – nghiệm tối ưu
    nếu biết trước giá thực – dùng làm "miền lựa chọn" để kiểm tra tiêu chí H3 khi có nhiễu (Feedback 2 mục 1.4)."""
    grid = np.asarray(grid, dtype=float)
    rng = np.random.default_rng(seed)
    P = market_price(P_expected, 1.0, rng.normal(0.0, sigma, N), sigma)
    out = amm.quote_usdg_in(X, Y, grid, f)                       # lượng gạo nhận theo từng Δ (không phụ thuộc P)
    exp_curve = P.mean() * out - grid                            # E[π(Δ)] mẫu = mean_i(P_i·out − Δ)
    d_star = amm.optimal_trade_size(X, Y, P_expected, f)
    pi_at_star = P * amm.quote_usdg_in(X, Y, d_star, f) - d_star
    d_star_draws = np.clip(amm.optimal_trade_size(X, Y, P, f), 0, None)
    lo, hi = np.quantile(d_star_draws, [0.05, 0.95])
    g_arg = grid[exp_curve.argmax()]
    return dict(d_star=d_star, grid_argmax_expected=g_arg, rel_error=abs(g_arg - d_star) / d_star,
                pi_mean_at_star=pi_at_star.mean(), pi_sd_at_star=pi_at_star.std(ddof=1),
                p_loss_at_star=float((pi_at_star < 0).mean()),
                d_star_p5=lo, d_star_p95=hi, argmax_in_choice_region=bool(lo <= g_arg <= hi),
                curve=exp_curve, grid=grid)
