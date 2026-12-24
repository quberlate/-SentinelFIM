import json
from datetime import datetime, timezone
from pathlib import Path
from .baseline import load_baseline
from .integrity import calculate_sha256

def scan_folder(folder_path=None, baseline_path="data/baseline.json", history_path="data/scan_history.json"):
    baseline = load_baseline(baseline_path)
    root = Path(folder_path or baseline["root_folder"]).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"Monitored folder not found: {root}")
    if root != Path(baseline["root_folder"]).resolve():
        raise ValueError("Selected folder does not match the baseline folder.")
    baseline_files = baseline["files"]
    current_files = {}
    for path in sorted(root.rglob("*")):
        if path.is_file() and not path.is_symlink():
            current_files[path.relative_to(root).as_posix()] = calculate_sha256(path)
    results = []
    for name in sorted(set(baseline_files) | set(current_files)):
        old, new = baseline_files.get(name), current_files.get(name)
        if old is None:
            status = "NEW"
        elif new is None:
            status = "DELETED"
        elif old != new:
            status = "MODIFIED"
        else:
            status = "UNCHANGED"
        results.append({"file": name, "status": status, "baseline_sha256": old or "", "current_sha256": new or ""})
    report = {
        "scanned_at": datetime.now(timezone.utc).isoformat(),
        "root_folder": str(root),
        "total_files": len(current_files),
        "summary": {s: sum(1 for row in results if row["status"] == s) for s in ("UNCHANGED", "MODIFIED", "NEW", "DELETED")},
        "results": results,
    }
    save_scan_history(report, history_path)
    return report

def save_scan_history(report, history_path="data/scan_history.json"):
    path = Path(history_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        history = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        if not isinstance(history, list):
            history = []
    except (json.JSONDecodeError, OSError):
        history = []
    history.append(report)
    path.write_text(json.dumps(history, indent=2), encoding="utf-8")

def load_scan_history(history_path="data/scan_history.json"):
    path = Path(history_path)
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []
