from pathlib import Path
import sys

# Add project root to Python path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
import pandas as pd

from src.baseline import create_baseline, load_baseline
from src.scanner import scan_folder, load_scan_history
from src.reports import report_to_csv, report_to_html


st.set_page_config(page_title="SentinelFIM", page_icon="🛡️", layout="wide")
st.markdown("""<style>
.stApp{background:#0b1220;color:#e7edf7}.block-container{padding-top:2rem}
[data-testid="stMetric"]{background:#121d30;border:1px solid #26364f;padding:16px;border-radius:12px}
</style>""", unsafe_allow_html=True)
st.title("🛡️ SentinelFIM")
st.caption("SHA-256 based File Integrity Monitoring | Local security portfolio project")

with st.sidebar:
    st.header("Navigation")
    page = st.radio("Go to", ["Dashboard", "Create Baseline", "File Scanner", "Scan History", "Reports"])
    st.divider()
    st.caption("Only scan folders you own or are authorized to monitor.")

BASELINE = "data/baseline.json"
HISTORY = "data/scan_history.json"

if page == "Dashboard":
    st.subheader("Security overview")
    try:
        baseline = load_baseline(BASELINE)
        history = load_scan_history(HISTORY)
        latest = history[-1] if history else None
        a,b,c = st.columns(3)
        a.metric("Baseline files", baseline.get("total_files", 0))
        b.metric("Scan records", len(history))
        c.metric("Last scan", "Available" if latest else "Not yet")
        st.write("**Monitored folder:**", baseline["root_folder"])
        if latest:
            st.subheader("Latest scan summary")
            cols = st.columns(4)
            for col, status in zip(cols, ["UNCHANGED","MODIFIED","NEW","DELETED"]):
                col.metric(status, latest["summary"].get(status, 0))
            st.dataframe(pd.DataFrame(latest["results"]), use_container_width=True, hide_index=True)
    except FileNotFoundError:
        st.info("No baseline yet. Open **Create Baseline** to begin.")

elif page == "Create Baseline":
    st.subheader("Create a trusted reference baseline")
    folder = st.text_input("Folder path", value=str(Path("sample_files").resolve()))
    st.warning("Baseline JSON is stored in the project data folder. Keep that folder outside the monitored folder.")
    if st.button("Create baseline", type="primary"):
        try:
            result = create_baseline(folder, BASELINE)
            st.success(f"Baseline created: {result['total_files']} files hashed.")
            st.json({"root_folder": result["root_folder"], "total_files": result["total_files"], "created_at": result["created_at"]})
        except Exception as exc:
            st.error(str(exc))

elif page == "File Scanner":
    st.subheader("Compare current files against baseline")
    if st.button("Run integrity scan", type="primary"):
        try:
            st.session_state["latest_report"] = scan_folder(baseline_path=BASELINE, history_path=HISTORY)
            st.success("Scan completed.")
        except Exception as exc:
            st.error(str(exc))
    report = st.session_state.get("latest_report")
    if report:
        cols = st.columns(4)
        for col, status in zip(cols, ["UNCHANGED","MODIFIED","NEW","DELETED"]):
            col.metric(status, report["summary"].get(status, 0))
        st.dataframe(pd.DataFrame(report["results"]), use_container_width=True, hide_index=True)

elif page == "Scan History":
    st.subheader("Previous scans")
    history = load_scan_history(HISTORY)
    if history:
        overview = [{"Scanned at": x.get("scanned_at"), "Folder": x.get("root_folder"), **x.get("summary", {})} for x in reversed(history)]
        st.dataframe(pd.DataFrame(overview), use_container_width=True, hide_index=True)
    else:
        st.info("No scan history available yet.")

elif page == "Reports":
    st.subheader("Export latest scan report")
    report = st.session_state.get("latest_report")
    history = load_scan_history(HISTORY)
    if not report and history:
        report = history[-1]
    if report:
        st.download_button("Download CSV", report_to_csv(report), "sentinelfim-report.csv", "text/csv")
        st.download_button("Download HTML", report_to_html(report), "sentinelfim-report.html", "text/html")
    else:
        st.info("Run a scan first to generate a report.")
