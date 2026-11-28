"""Debrief cho người chơi: waterfall các khoản LC của từng shipment (Must) và chạy lại phản thực tế (Could, D18)."""

def lc_waterfall(settlement):
    keys = ["C_acq", "export_fee", "shipping", "cold_cost", "import_duty", "capital_cost"]
    return [(k, settlement.get(k, 0.0)) for k in keys] + [("revenue", settlement["revenue"]),
                                                          ("salvage_recovery", settlement.get("salvage_recovery", 0.0)),
                                                          ("net_profit", settlement["net_profit"])]

def counterfactual(game_factory, strategies):
    """Could (D18) – để sau khi nộp (Feedback 4 mục 4.3): chạy lại S1–S3 trên đúng seed/replication người chơi đã gặp."""
    raise NotImplementedError
