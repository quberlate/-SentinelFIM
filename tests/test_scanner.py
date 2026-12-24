from src.baseline import create_baseline
from src.scanner import scan_folder

def test_scan_detects_all_statuses(tmp_path):
    root = tmp_path / "monitored"
    root.mkdir()
    (root / "same.txt").write_text("same")
    (root / "change.txt").write_text("before")
    (root / "gone.txt").write_text("gone")
    baseline = tmp_path / "baseline.json"
    history = tmp_path / "history.json"
    create_baseline(root, baseline)
    (root / "change.txt").write_text("after")
    (root / "gone.txt").unlink()
    (root / "new.txt").write_text("new")
    report = scan_folder(root, baseline, history)
    statuses = {row["file"]: row["status"] for row in report["results"]}
    assert statuses == {"change.txt": "MODIFIED", "gone.txt": "DELETED", "new.txt": "NEW", "same.txt": "UNCHANGED"}
