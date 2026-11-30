import pandas as pd
from ..core.metrics import summary, mean_loss_cond

LOSS_COLS = ("deterioration_loss_value", "rejection_loss_value", "salvage_recovery", "cold_cost", "Q_sell")

def summary_table(df, by=None):
    """Bảng TB, SD, MCSE, P(lỗ), CVaR5%, mức lỗ có điều kiện (B5), phân rã tổn thất (B2), chi phí bảo quản
    theo nhóm; chiến lược luôn là cột cuối để xếp hạng trong từng ô."""
    if by is None:
        by = ("scenario", "t_d", "B", "strategy") if "t_d" in df.columns else ("scenario", "B", "strategy")
    rows = []
    for k, g in df.groupby(list(by)):
        r = dict(zip(by, k)) | summary(g["profit"].values) | {"mean_loss_cond": mean_loss_cond(g["profit"].values)}
        for col in LOSS_COLS:
            if col in g:
                r[f"{col}_mean"] = g[col].mean()
        if "rejected" in g:
            r["reject_rate"] = (g["rejected"] > 0).mean()
        rows.append(r)
    out = pd.DataFrame(rows)
    out["rank_mean"] = out.groupby(list(by[:-1]))["mean"].rank(ascending=False, method="min").astype(int)
    out["rank_cvar"] = out.groupby(list(by[:-1]))["cvar"].rank(ascending=False, method="min").astype(int)
    return out
