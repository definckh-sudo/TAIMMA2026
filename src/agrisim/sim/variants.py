"""Biến thể tham số cho E3 (độ vững). Không sửa file config gốc: tạo bản sao params/scenario đã ghi đè,
và gắn nhãn parameter_version "v1.0+<khóa>=<giá trị>" để mọi dòng kết quả ghi rõ nó đến từ biến thể nào
(Feedback 3 mục 2: đổi tham số thì phải đổi version).

Khóa ghi đè hỗ trợ:
  "params.<mục>.<khóa>"         vd. "params.quality.s_min", "params.quality.salvage", "params.npc.alpha"
  "scenario.phase<k>.<trường>"  vd. "scenario.phase2.ship_mult"
  "scenario.phaseD.<trường>"    giai đoạn khởi hành của t_d (phase chứa vòng quyết định)
  "scenario.port.delta_port"    số vòng trễ mỗi port event
  "scenario.sigma_mult"         nhân σ của mọi giai đoạn
  "scenario.T_convention"       quy ước làm tròn T_base = conv(T0 × T_mult) – xem T_CONVENTIONS
"""
import copy
import math
from dataclasses import replace

T_CONVENTIONS = {"ceil": math.ceil, "floor": math.floor,
                 "round": lambda x: math.floor(x + 0.5)}          # làm tròn nửa lên (không dùng round() kiểu banker)

def t_base_series(T0, mults, convention):
    """Proposal A4: thời gian vận chuyển = T0 × hệ số giai đoạn; trả T_base nguyên cho từng giai đoạn."""
    f = T_CONVENTIONS[convention]
    return [int(f(round(T0 * m, 9))) for m in mults]

def _phase_index(scenario, key, t_d):
    tag = key.split(".")[1]                     # "phase2" hoặc "phaseD"
    if tag == "phaseD":
        return scenario.phase_of(t_d).phase - 1
    return int(tag[len("phase"):]) - 1

def apply_overrides(params, scenario, overrides, t_d=5, t_convention_cfg=None):
    """overrides: dict khóa -> giá trị. Trả (params_mới, scenario_mới); bản gốc không đổi."""
    p = copy.deepcopy(params)
    phases = list(scenario.phases)
    port = dict(scenario.port_events or {})
    labels = []
    for key, val in sorted(overrides.items()):
        labels.append(f"{key.split('.', 1)[1]}={val}")
        if key.startswith("params."):
            _, sect, name = key.split(".")
            p[sect][name] = val
        elif key == "scenario.port.delta_port":
            if port:                                  # kịch bản không có port event thì không có gì để trễ
                port["delta_port"] = val
        elif key == "scenario.sigma_mult":
            phases = [replace(ph, sigma=ph.sigma * val) for ph in phases]
        elif key == "scenario.T_convention":
            if val != "v1.0" and t_convention_cfg and scenario.scenario_id in t_convention_cfg["scenarios"]:
                series = t_base_series(t_convention_cfg["T0"], t_convention_cfg["T_mult"], val)
                phases = [replace(ph, T_base=t) for ph, t in zip(phases, series)]
        elif key.startswith("scenario.phase"):
            i = _phase_index(scenario, key, t_d)
            phases[i] = replace(phases[i], **{key.split(".")[2]: val})
        else:
            raise KeyError(f"khóa ghi đè lạ: {key}")
    if labels:
        p["parameter_version"] = f"{params.get('parameter_version', 'v?')}+" + ";".join(labels)
    return p, replace(scenario, phases=tuple(phases), port_events=port)
