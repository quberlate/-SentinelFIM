# SentinelFIM

A Python + Streamlit file integrity monitoring (FIM) dashboard using SHA-256 hashes.

## Features
- Create a JSON baseline of files in a selected folder.
- Compare current files against the baseline.
- Detect `UNCHANGED`, `MODIFIED`, `NEW`, and `DELETED` files.
- Keep local scan history.
- Export scan results as CSV or HTML.
- Unit tests with pytest.

## Run locally (Windows PowerShell)
```powershell
py -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m streamlit run src/app.py
```
Open the local URL shown by Streamlit (normally http://localhost:8501).

## Run tests
```powershell
.\venv\Scripts\python.exe -m pytest -q
```

## Quick demo
1. Launch the app.
2. Open **Create Baseline** and select the included `sample_files` folder.
3. Run a scan in **File Scanner**.
4. Edit `sample_files/hello.txt`, then scan again to see `MODIFIED`.
5. Add or delete a file in that folder and scan again to see `NEW` or `DELETED`.

## Important limitations
- Scans are point-in-time; this project does not run a real-time filesystem watcher.
- The baseline is a normal JSON file. It is not tamper-proof; protect it and keep backups.
- SHA-256 checks file content, not ownership, permissions, or all filesystem metadata.
- Only monitor folders you own or are authorized to inspect.
- A hosted Streamlit Community Cloud app cannot access a visitor's personal computer folders. Use sample/demo data or a deliberately designed upload workflow for a hosted demo.
- Do not expose a local Streamlit instance publicly without appropriate authentication and network security.

## Project structure
```text
SentinelFIM/
├── src/                 # app and FIM modules
├── tests/               # automated tests
├── sample_files/        # safe demo files
├── data/                # local baseline and scan history (git-ignored)
├── requirements.txt
└── README.md
```

## GitHub description
Python file integrity monitor using SHA-256 hashing, baseline comparison, scan history, and CSV/HTML reporting.
