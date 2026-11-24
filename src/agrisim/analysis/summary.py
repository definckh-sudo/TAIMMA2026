import pandas as pd
from ..core.metrics import summary

def summary_table(df, by=None):
    """Bảng TB, SD, P(lỗ), CVaR… theo nhóm; chiến lược luôn là cột cuối để xếp hạng trong từng ô."""
    if by is None:
        by = ("scenario", "t_d", "B", "strategy") if "t_d" in df.columns else ("scenario", "B", "strategy")
    rows = [dict(zip(by, k)) | summary(g["profit"].values) for k, g in df.groupby(list(by))]
    out = pd.DataFrame(rows)
    out["rank_mean"] = out.groupby(list(by[:-1]))["mean"].rank(ascending=False).astype(int)
    out["rank_cvar"] = out.groupby(list(by[:-1]))["cvar"].rank(ascending=False).astype(int)
    return out
