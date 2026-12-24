import hashlib
from pathlib import Path

def calculate_sha256(file_path, chunk_size=1024 * 1024):
    """Return the SHA-256 digest of a file, reading it in chunks."""
    digest = hashlib.sha256()
    with Path(file_path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()
