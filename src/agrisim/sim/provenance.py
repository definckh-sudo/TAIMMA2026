"""Ghi nguồn gốc cho mọi file kết quả (Feedback 3 D16; Feedback 4 mục 4.2): model_version, parameter_version,
version kịch bản, seed, N, commit git (và cờ dirty nếu còn thay đổi chưa commit), lệnh chạy và thời điểm."""
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from .. import MODEL_VERSION, SCHEMA_VERSION
from ..config import ROOT, load_params, load_scenario

def git_commit():
    try:
        sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                             check=True).stdout.strip()
        dirty = bool(subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT,
                                    capture_output=True, text=True).stdout.strip())
        return sha, dirty
    except (OSError, subprocess.CalledProcessError):
        return "unknown", None

def run_metadata(experiment, cfg=None, **extra):
    sha, dirty = git_commit()
    scen = {s: load_scenario(s).scenario_version for s in (cfg or {}).get("scenarios", [])}
    return dict(experiment=experiment, model_version=MODEL_VERSION, schema_version=SCHEMA_VERSION,
                parameter_version=load_params()["parameter_version"], scenario_versions=scen,
                git_commit=sha, git_dirty=dirty, command=" ".join(sys.argv),
                created_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                config=cfg) | extra

def write_table(df, path, meta):
    """Ghi CSV kèm cột git_commit và file <tên>.meta.json bên cạnh."""
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    df = df.copy()
    df["git_commit"] = meta["git_commit"][:12]
    df.to_csv(path, index=False)
    write_meta(path, meta)
    return path

def write_meta(path, meta):
    Path(str(path) + ".meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2, default=str),
                                              encoding="utf-8")
