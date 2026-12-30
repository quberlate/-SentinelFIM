
import hashlib

from src.integrity import calculate_sha256


def test_calculate_sha256(tmp_path):
    test_file = tmp_path / "sample.txt"
    test_file.write_text("Hello SentinelFIM", encoding="utf-8")

    expected = hashlib.sha256(
        b"Hello SentinelFIM"
    ).hexdigest()

    assert calculate_sha256(test_file) == expected
