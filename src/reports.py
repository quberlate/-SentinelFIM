
import csv
import html
import io


def report_to_csv(report):
    output = io.StringIO()

    fields = [
        "file",
        "status",
        "baseline_sha256",
        "current_sha256"
    ]

    writer = csv.DictWriter(
        output,
        fieldnames=fields
    )

    writer.writeheader()
    writer.writerows(report.get("results", []))

    return output.getvalue()


def report_to_html(report):
    rows = []

    for item in report.get("results", []):
        cells = "".join(
            f"<td>{html.escape(str(item.get(key, '')))}</td>"
            for key in [
                "file",
                "status",
                "baseline_sha256",
                "current_sha256"
            ]
        )
        rows.append(f"<tr>{cells}</tr>")

    summary = report.get("summary", {})

    summary_html = "".join(
        f"<li>{html.escape(key)}: {value}</li>"
        for key, value in summary.items()
    )

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>SentinelFIM Security Report</title>
        <style>
            body {{
                background: #0b1220;
                color: #e7edf7;
                font-family: Arial, sans-serif;
                padding: 30px;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
            }}
            th, td {{
                border: 1px solid #334155;
                padding: 10px;
                text-align: left;
                overflow-wrap: anywhere;
            }}
            th {{ background: #1e293b; }}
        </style>
    </head>
    <body>
        <h1>SentinelFIM Security Report</h1>
        <p>Scanned at: {html.escape(str(report.get('scanned_at', '')))}</p>
        <h2>Scan Summary</h2>
        <ul>{summary_html}</ul>
        <h2>File Results</h2>
        <table>
            <tr>
                <th>File</th>
                <th>Status</th>
                <th>Baseline SHA-256</th>
                <th>Current SHA-256</th>
            </tr>
            {''.join(rows)}
        </table>
    </body>
    </html>
    """
