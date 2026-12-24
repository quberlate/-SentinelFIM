import csv
import html
import io

def report_to_csv(report):
    output = io.StringIO()
    fields = ["file", "status", "baseline_sha256", "current_sha256"]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    writer.writerows(report.get("results", []))
    return output.getvalue()

def report_to_html(report):
    rows = []
    for item in report.get("results", []):
        rows.append("<tr>" + "".join(f"<td>{html.escape(str(item.get(k, '')))}</td>" for k in ("file", "status", "baseline_sha256", "current_sha256")) + "</tr>")
    summary = report.get("summary", {})
    summary_html = "".join(f"<li>{html.escape(k)}: {int(v)}</li>" for k, v in summary.items())
    return """<!doctype html><html><head><meta charset="utf-8"><title>SentinelFIM Scan Report</title>
<style>body{font:14px Arial;margin:32px;color:#18212f}table{border-collapse:collapse;width:100%;font-size:12px}th,td{border:1px solid #ccd3dd;padding:8px;text-align:left;word-break:break-word}th{background:#edf1f6}</style></head><body>
<h1>SentinelFIM Scan Report</h1><p>Scanned at: """ + html.escape(str(report.get("scanned_at", ""))) + """</p><p>Folder: """ + html.escape(str(report.get("root_folder", ""))) + """</p><h2>Summary</h2><ul>""" + summary_html + """</ul><h2>File results</h2><table><thead><tr><th>File</th><th>Status</th><th>Baseline SHA-256</th><th>Current SHA-256</th></tr></thead><tbody>""" + "".join(rows) + """</tbody></table></body></html>"""
