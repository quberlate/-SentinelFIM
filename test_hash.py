"""Quick manual test for the SentinelFIM SHA-256 engine."""

from pathlib import Path
from src.integrity import calculate_sha256

file_path = Path("sample_files") / "hello.txt"

result = calculate_sha256(file_path)

print(f"File: {file_path}")
print(f"SHA-256: {result}")
print(f"Hash length: {len(result)}")

if len(result) == 64:
    print("SUCCESS: SHA-256 hash generated correctly.")
else:
    print("ERROR: Unexpected hash length.")
