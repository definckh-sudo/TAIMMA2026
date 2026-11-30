"""Chạy N replication cho mỗi chiến lược × kịch bản × ngân sách × thời điểm quyết định t_d (và biến thể E3),
dùng common random numbers: cùng (seed, replication) -> cùng TruePath cho mọi chiến lược và mọi t_d.
Monte Carlo chỉ gọi lại engine/core, không tự viết công thức (GAME02 mục 2.3.8)."""
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
from ..agents import STRATEGIES
from ..config import load_params, load_scenario
from ..engine.game import GameSession
from .variants import apply_overrides

def run_cell(scenario_id, strategy, budget, N, seed, decision_round=5, params=None,
             overrides=None, t_convention_cfg=None, tags=None):
    """Một ô thí nghiệm. overrides (dict) tạo biến thể tham số; tags (dict) được ghi thêm vào mọi dòng."""
    params = params or load_params()
    sc = load_scenario(scenario_id)
    if overrides:
        params, sc = apply_overrides(params, sc, overrides, decision_round, t_convention_cfg)
    ph = sc.phase_of(decision_round)          # B6: giai đoạn khởi hành và hệ số thực dùng, ghi vào mọi dòng
    used = dict(departure_phase=ph.phase, c_ship_multiplier=ph.ship_mult, lambda_multiplier=ph.lambda_mult,
                T_base_departure=ph.T_base)
    rows = []
    for rep in range(N):
        agent = STRATEGIES[strategy](budget=budget, decision_round=decision_round)
        res = GameSession(sc, params, agent, seed=seed, replication=rep).run()
        rows.append(res | {"strategy": strategy, "B": budget, "t_d": decision_round} | used | (tags or {}))
    return pd.DataFrame(rows)

def _run_job(job):
    return run_cell(**job)

def run_jobs(jobs, workers=1):
    """Chạy danh sách ô (mỗi ô là dict tham số của run_cell); workers > 1 thì chạy song song nhiều tiến trình.
    Kết quả không phụ thuộc số workers vì mỗi replication có seed riêng."""
    if workers and workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            frames = list(ex.map(_run_job, jobs, chunksize=1))
    else:
        frames = [_run_job(j) for j in jobs]
    return pd.concat(frames, ignore_index=True)

def decision_rounds(cfg):
    """Danh sách t_d; vẫn đọc được config cũ chỉ có một 'decision_round'."""
    return cfg.get("decision_rounds") or [cfg.get("decision_round", 5)]

def run_experiment(cfg, N=None, workers=1):
    jobs = [dict(scenario_id=sc, strategy=st, budget=B, N=N or cfg["N"], seed=cfg["seed"], decision_round=td)
            for sc in cfg["scenarios"] for td in decision_rounds(cfg)
            for st in cfg["strategies"] for B in cfg["budgets"]]
    return run_jobs(jobs, workers)
