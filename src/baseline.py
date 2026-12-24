import json
from datetime import datetime, timezone
from pathlib import Path
from .integrity import calculate_sha256

def _is_inside(path, parent):
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False

def create_baseline(folder_path, baseline_path="data/baseline.json"):
    root = Path(folder_path).expanduser().resolve()
    target = Path(baseline_path).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"Folder not found: {root}")
    if _is_inside(target, root):
        raise ValueError("Baseline file must be outside the monitored folder.")
    files = {}
    for path in sorted(root.rglob("*")):
        if path.is_file() and not path.is_symlink():
            files[path.relative_to(root).as_posix()] = calculate_sha256(path)
    payload = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "root_folder": str(root),
        "total_files": len(files),
        "files": files,
    }
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload

def load_baseline(baseline_path="data/baseline.json"):
    path = Path(baseline_path)
    if not path.is_file():
        raise FileNotFoundError(f"Baseline not found: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload.get("files"), dict) or not payload.get("root_folder"):
        raise ValueError("Invalid baseline format.")
    return payload
