import hashlib
from src.integrity import calculate_sha256

def test_calculate_sha256(tmp_path):
    target = tmp_path / "sample.txt"
    target.write_text("SentinelFIM", encoding="utf-8")
    expected = hashlib.sha256(b"SentinelFIM").hexdigest()
    assert calculate_sha256(target) == expected
