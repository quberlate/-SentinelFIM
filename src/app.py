
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
import pandas as pd

from src.baseline import create_baseline, load_baseline
from src.scanner import scan_folder, load_scan_history
from src.integrity import calculate_sha256
from src.reports import report_to_csv, report_to_html


# ---------------- CONFIGURATION ----------------

st.set_page_config(
    page_title="SentinelFIM",
    page_icon="🛡️",
    layout="wide"
)

DATA_DIR = ROOT_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploaded_files"

BASELINE = DATA_DIR / "baseline.json"
HISTORY = DATA_DIR / "scan_history.json"

UPLOAD_BASELINE = DATA_DIR / "upload_baseline.json"
UPLOAD_HISTORY = DATA_DIR / "upload_scan_history.json"

DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
.stApp {
    background: #0b1220;
    color: #e7edf7;
}

.block-container {
    padding-top: 2rem;
}

[data-testid="stMetric"] {
    background: #121d30;
    border: 1px solid #26364f;
    padding: 16px;
    border-radius: 12px;
}

.upload-box {
    padding: 20px;
    border: 1px dashed #3985e8;
    border-radius: 12px;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.title("🛡️ SentinelFIM")

st.caption(
    "SHA-256 Based File Integrity Monitoring | Security Dashboard"
)


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.header("🛡️ Navigation")

    page = st.radio(
        "Go to",
        [
            "Dashboard",
            "Create Baseline",
            "File Scanner",
            "Upload & Scan",
            "Scan History",
            "Reports"
        ]
    )

    st.divider()

    st.caption(
        "Monitor only files you own or are authorized to scan."
    )


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.subheader("Security Overview")

    try:
        baseline = load_baseline(BASELINE)
        history = load_scan_history(HISTORY)

        latest = history[-1] if history else None

        a, b, c = st.columns(3)

        a.metric(
            "Baseline Files",
            baseline.get("total_files", 0)
        )

        b.metric(
            "Scan Records",
            len(history)
        )

        c.metric(
            "Last Scan",
            "Available" if latest else "Not yet"
        )

        st.write(
            "**Monitored folder:**",
            baseline["root_folder"]
        )

        if latest:

            st.subheader("Latest Scan Summary")

            cols = st.columns(4)

            for col, status in zip(
                cols,
                ["UNCHANGED", "MODIFIED", "NEW", "DELETED"]
            ):
                col.metric(
                    status,
                    latest["summary"].get(status, 0)
                )

            st.dataframe(
                pd.DataFrame(latest["results"]),
                use_container_width=True,
                hide_index=True
            )

    except FileNotFoundError:

        st.info(
            "No baseline available. Open Create Baseline to begin."
        )


# ---------------- CREATE BASELINE ----------------

elif page == "Create Baseline":

    st.subheader("Create Trusted Reference Baseline")

    folder = st.text_input(
        "Folder path",
        value=str((ROOT_DIR / "sample_files").resolve())
    )

    st.warning(
        "Keep the baseline JSON outside the monitored folder."
    )

    if st.button("Create Baseline", type="primary"):

        try:

            result = create_baseline(
                folder,
                str(BASELINE)
            )

            st.success(
                f"Baseline created: {result['total_files']} files hashed."
            )

            st.json({
                "root_folder": result["root_folder"],
                "total_files": result["total_files"],
                "created_at": result["created_at"]
            })

        except Exception as exc:

            st.error(str(exc))


# ---------------- FILE SCANNER ----------------

elif page == "File Scanner":

    st.subheader("Compare Files Against Baseline")

    st.info(
        "This scanner monitors folders accessible to the machine "
        "running the Streamlit application. On Streamlit Cloud, "
        "it cannot directly access your personal PC folders."
    )

    if st.button("Run Integrity Scan", type="primary"):

        try:

            report = scan_folder(
                baseline_path=str(BASELINE),
                history_path=str(HISTORY)
            )

            st.session_state["latest_report"] = report

            st.success("Integrity scan completed!")

        except Exception as exc:

            st.error(str(exc))

    report = st.session_state.get("latest_report")

    if report:

        cols = st.columns(4)

        for col, status in zip(
            cols,
            ["UNCHANGED", "MODIFIED", "NEW", "DELETED"]
        ):

            col.metric(
                status,
                report["summary"].get(status, 0)
            )

        st.dataframe(
            pd.DataFrame(report["results"]),
            use_container_width=True,
            hide_index=True
        )


# ---------------- UPLOAD & SCAN ----------------

elif page == "Upload & Scan":

    st.subheader("📂 Upload Files for Integrity Monitoring")

    st.write(
        "Drag and drop files from your PC into the upload area."
    )

    st.info(
        "Uploaded files are stored on the application server. "
        "This feature scans uploaded files, not your entire PC."
    )

    uploaded_files = st.file_uploader(
        "Drag and drop files here",
        accept_multiple_files=True,
        help="Choose one or multiple files."
    )

    if uploaded_files:

        if st.button("Upload Files", type="primary"):

            saved = 0

            for uploaded in uploaded_files:

                safe_name = Path(uploaded.name).name

                if not safe_name:
                    continue

                target = UPLOAD_DIR / safe_name

                try:

                    target.write_bytes(
                        uploaded.getvalue()
                    )

                    saved += 1

                except Exception as exc:

                    st.error(
                        f"Could not save {safe_name}: {exc}"
                    )

            if saved:
                st.success(
                    f"{saved} file(s) uploaded successfully."
                )

    st.divider()

    st.subheader("Uploaded Files")

    stored_files = sorted(
        file for file in UPLOAD_DIR.iterdir()
        if file.is_file()
    )

    if stored_files:

        for file in stored_files:

            st.write(
                f"📄 {file.name} — {file.stat().st_size} bytes"
            )

        # Delete selected uploaded files
        delete_names = st.multiselect(
            "Select files to delete",
            [file.name for file in stored_files]
        )

        if st.button("Delete Selected Files"):

            if delete_names:

                for name in delete_names:

                    target = UPLOAD_DIR / Path(name).name

                    if target.is_file():
                        target.unlink()

                st.success("Selected files deleted.")

                st.rerun()

            else:
                st.warning("Select at least one file.")

    else:

        st.info("No files uploaded yet.")

    st.divider()

    st.subheader("Integrity Monitoring")

    if st.button(
        "Create Upload Baseline",
        type="primary"
    ):

        try:

            result = create_baseline(
                str(UPLOAD_DIR),
                str(UPLOAD_BASELINE)
            )

            st.success(
                f"Baseline created for {result['total_files']} files."
            )

        except Exception as exc:

            st.error(str(exc))

    if st.button("Scan Uploaded Files"):

        try:

            if not UPLOAD_BASELINE.exists():

                st.warning(
                    "Create an upload baseline first."
                )

            else:

                report = scan_folder(
                    folder_path=str(UPLOAD_DIR),
                    baseline_path=str(UPLOAD_BASELINE),
                    history_path=str(UPLOAD_HISTORY)
                )

                st.session_state["latest_upload_report"] = report

                st.success("Upload integrity scan completed!")

        except Exception as exc:

            st.error(str(exc))

    report = st.session_state.get("latest_upload_report")

    if report:

        st.subheader("Upload Scan Results")

        cols = st.columns(4)

        for col, status in zip(
            cols,
            ["UNCHANGED", "MODIFIED", "NEW", "DELETED"]
        ):

            col.metric(
                status,
                report["summary"].get(status, 0)
            )

        st.dataframe(
            pd.DataFrame(report["results"]),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Upload CSV Report",
            report_to_csv(report),
            "sentinelfim-upload-report.csv",
            "text/csv"
        )

        st.download_button(
            "Download Upload HTML Report",
            report_to_html(report),
            "sentinelfim-upload-report.html",
            "text/html"
        )


# ---------------- SCAN HISTORY ----------------

elif page == "Scan History":

    st.subheader("Previous Scans")

    history = load_scan_history(HISTORY)

    if history:

        overview = [
            {
                "Scanned at": item.get("scanned_at"),
                "Folder": item.get("root_folder"),
                **item.get("summary", {})
            }
            for item in reversed(history)
        ]

        st.dataframe(
            pd.DataFrame(overview),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No scan history available yet.")

    st.divider()

    st.subheader("Uploaded File Scan History")

    upload_history = load_scan_history(UPLOAD_HISTORY)

    if upload_history:

        upload_overview = [
            {
                "Scanned at": item.get("scanned_at"),
                "Folder": item.get("root_folder"),
                **item.get("summary", {})
            }
            for item in reversed(upload_history)
        ]

        st.dataframe(
            pd.DataFrame(upload_overview),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No uploaded file scan history available.")


# ---------------- REPORTS ----------------

elif page == "Reports":

    st.subheader("Export Latest Scan Report")

    report_type = st.radio(
        "Select report",
        ["Normal Folder Scan", "Uploaded Files Scan"]
    )

    history_path = (
        HISTORY
        if report_type == "Normal Folder Scan"
        else UPLOAD_HISTORY
    )

    report_key = (
        "latest_report"
        if report_type == "Normal Folder Scan"
        else "latest_upload_report"
    )

    report = st.session_state.get(report_key)

    history = load_scan_history(history_path)

    if not report and history:
        report = history[-1]

    if report:

        st.download_button(
            "Download CSV",
            report_to_csv(report),
            "sentinelfim-report.csv",
            "text/csv"
        )

        st.download_button(
            "Download HTML",
            report_to_html(report),
            "sentinelfim-report.html",
            "text/html"
        )

    else:

        st.info("Run a scan first to generate a report.")
