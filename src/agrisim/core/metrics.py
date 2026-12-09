"""EQ20: chỉ số Monte Carlo – mean, SD, MCSE, P(loss), CVaR, bootstrap ghép cặp."""
import numpy as np

def cvar(x, a=0.05):
    """CVaR_a = trung bình của ⌈a·n⌉ kết quả thấp nhất (giá trị cao hơn là đuôi tốt hơn)."""
    x = np.asarray(x); k = max(1, int(np.ceil(a * len(x))))
    return np.partition(x, k - 1)[:k].mean()

def p_loss(x):
    """P(lỗ) = tỷ lệ replication có π < 0."""
    return float((np.asarray(x) < 0).mean())

def mean_loss_cond(x):
    """B5 (biên bản chốt): MeanLoss_cond = mean(−π_i : π_i < 0) – độ lớn DƯƠNG của khoản lỗ trung bình,
    có điều kiện là đã lỗ (loss severity, không phải expected loss). NaN (N/A) nếu không có lần lỗ nào."""
    x = np.asarray(x); neg = x[x < 0]
    return float(-neg.mean()) if len(neg) else float("nan")

def summary(x, a=0.05):
    x = np.asarray(x); n = len(x); sd = x.std(ddof=1); m = x.mean()
    return dict(mean=m, sd=sd, mcse=sd / np.sqrt(n), ci_lo=m - 1.96 * sd / np.sqrt(n),
                ci_hi=m + 1.96 * sd / np.sqrt(n), p_loss=(x < 0).mean(), cvar=cvar(x, a),
                p5=np.quantile(x, .05), p50=np.quantile(x, .5), p95=np.quantile(x, .95), n=n)

def paired_bootstrap(a, b, stat=np.mean, B=2000, seed=7):
    """KTC 95% của stat(a) − stat(b), lấy mẫu lại theo cặp replication (CRN).
    Mẫu lại cho ra NaN (vd. mean_loss_cond khi không còn lần lỗ nào) bị bỏ qua khi lấy phân vị."""
    rng = np.random.default_rng(seed); a, b = np.asarray(a), np.asarray(b); n = len(a)
    v = np.empty(B)
    for j in range(B):
        i = rng.integers(0, n, n); v[j] = stat(a[i]) - stat(b[i])
    if np.isnan(v).all():
        lo = hi = float("nan")
    else:
        lo, hi = np.nanquantile(v, [0.025, 0.975])
    return dict(diff=stat(a) - stat(b), lo=lo, hi=hi)
