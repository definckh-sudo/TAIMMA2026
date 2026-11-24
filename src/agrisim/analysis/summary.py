import pandas as pd
from ..core.metrics import summary, avg_loss

def summary_table(df, by=None):
    """Bảng TB, SD, MCSE, P(lỗ), CVaR5%, mức lỗ TB, tổn thất do hư hỏng/từ chối theo nhóm;
    chiến lược luôn là cột cuối để xếp hạng trong từng ô."""
    if by is None:
        by = ("scenario", "t_d", "B", "strategy") if "t_d" in df.columns else ("scenario", "B", "strategy")
    rows = []
    for k, g in df.groupby(list(by)):
        r = dict(zip(by, k)) | summary(g["profit"].values) | {"avg_loss": avg_loss(g["profit"].values)}
        for col in ("spoilage_value", "rejected_value"):
            if col in g:
                r[f"{col}_mean"] = g[col].mean()
        if "rejected" in g:
            r["reject_rate"] = (g["rejected"] > 0).mean()
        rows.append(r)
    out = pd.DataFrame(rows)
    out["rank_mean"] = out.groupby(list(by[:-1]))["mean"].rank(ascending=False).astype(int)
    out["rank_cvar"] = out.groupby(list(by[:-1]))["cvar"].rank(ascending=False).astype(int)
    return out
