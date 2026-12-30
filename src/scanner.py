
import json
from datetime import datetime, timezone
from pathlib import Path

from .baseline import load_baseline
from .integrity import calculate_sha256


def scan_folder(
    folder_path=None,
    baseline_path="data/baseline.json",
    history_path="data/scan_history.json"
):
    baseline = load_baseline(baseline_path)

    root = Path(
        folder_path or baseline["root_folder"]
    ).expanduser().resolve()

    if not root.is_dir():
        raise NotADirectoryError(
            f"Monitored folder not found: {root}"
        )

    if root != Path(baseline["root_folder"]).resolve():
        raise ValueError(
            "Selected folder does not match baseline folder."
        )

    baseline_files = baseline["files"]
    current_files = {}

    for path in sorted(root.rglob("*")):
        if path.is_file() and not path.is_symlink():
            name = path.relative_to(root).as_posix()
            current_files[name] = calculate_sha256(path)

    results = []

    for name in sorted(set(baseline_files) | set(current_files)):
        old_hash = baseline_files.get(name)
        new_hash = current_files.get(name)

        if old_hash is None:
            status = "NEW"
        elif new_hash is None:
            status = "DELETED"
        elif old_hash != new_hash:
            status = "MODIFIED"
        else:
            status = "UNCHANGED"

        results.append({
            "file": name,
            "status": status,
            "baseline_sha256": old_hash or "",
            "current_sha256": new_hash or ""
        })

    summary = {
        status: sum(
            1 for item in results
            if item["status"] == status
        )
        for status in ["UNCHANGED", "MODIFIED", "NEW", "DELETED"]
    }

    report = {
        "scanned_at": datetime.now(timezone.utc).isoformat(),
        "root_folder": str(root),
        "total_files": len(current_files),
        "summary": summary,
        "results": results
    }

    history = load_scan_history(history_path)
    history.append(report)

    history_file = Path(history_path)
    history_file.parent.mkdir(parents=True, exist_ok=True)
    history_file.write_text(
        json.dumps(history, indent=4),
        encoding="utf-8"
    )

    return report


def load_scan_history(history_path="data/scan_history.json"):
    path = Path(history_path)

    if not path.exists():
        return []

    return json.loads(path.read_text(encoding="utf-8"))
