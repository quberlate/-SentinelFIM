# 🛡️ SentinelFIM – File Integrity Monitoring System

**A Python-based File Integrity Monitoring (FIM) application that detects unauthorized changes to files using SHA-256 cryptographic hashing.**

[🚀 Live Demo](https://sentinelfim-pratham.streamlit.app/) | [💻 GitHub Repository](https://github.com/quberlate/-SentinelFIM)

---

## 📌 Project Overview

SentinelFIM is a File Integrity Monitoring system developed using Python and Streamlit. It helps monitor files and detect unauthorized modifications by comparing their current SHA-256 hashes against a previously generated trusted baseline.

The application provides a simple web-based dashboard to create file baselines, perform integrity scans, view scan history, and export security reports.

## ✨ Features

- **SHA-256 Hashing:** Generates cryptographic hashes for monitored files.
- **Baseline Creation:** Creates a trusted reference of existing files.
- **File Integrity Scanning:** Compares current file hashes against the stored baseline.
- **Modification Detection:** Identifies modified files.
- **New File Detection:** Detects newly added files.
- **Deletion Detection:** Identifies deleted files.
- **Scan History:** Maintains records of previous integrity scans.
- **Security Dashboard:** Displays file monitoring statistics.
- **Report Generation:** Exports scan reports in CSV and HTML formats.
- **Web Interface:** Interactive dashboard built with Streamlit.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| SHA-256 | Cryptographic file hashing |
| Pandas | Data processing and tables |
| JSON | Baseline and scan history storage |
| HTML / CSS | Dashboard styling |

## ⚙️ How It Works

1. **Create Baseline:** The application scans the selected folder and generates SHA-256 hashes for its files.
2. **Store Reference:** File paths and hashes are stored in a baseline JSON file.
3. **Run Integrity Scan:** The scanner calculates current hashes and compares them with the baseline.
4. **Detect Changes:** Files are categorized as:
   - UNCHANGED
   - MODIFIED
   - NEW
   - DELETED
5. **Generate Reports:** Scan results can be exported as CSV or HTML reports.

## 📂 Project Structure

```text
SentinelFIM/
│
├── app.py
│
├── src/
│   ├── __init__.py
│   ├── baseline.py
│   ├── scanner.py
│   └── reports.py
│
├── data/
│   ├── baseline.json
│   └── scan_history.json
│
├── sample_files/
│
├── tests/
│
├── requirements.txt
│
└── README.md
```

## 🚀 Installation & Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPO_URL
```

### 2. Navigate to Project Directory

```bash
cd SentinelFIM
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser at:

```text
http://localhost:8501
```

## 📊 Application Modules

| Module | Description |
|---|---|
| Dashboard | Displays file integrity overview |
| Create Baseline | Creates trusted file hash references |
| File Scanner | Detects file changes |
| Scan History | Displays previous scan records |
| Reports | Downloads CSV and HTML reports |

## 🎯 Learning Outcomes

Through this project, I gained practical experience in:

- Understanding cryptographic hashing and SHA-256.
- Implementing file integrity monitoring.
- Working with Python file handling.
- Building interactive applications using Streamlit.
- Managing JSON-based data storage.
- Detecting file modifications and integrity violations.
- Generating security reports.

## 🔐 Security Note

SentinelFIM is an educational cybersecurity portfolio project. It is designed for monitoring files in folders that you own or are authorized to monitor.

The baseline JSON file should be protected against unauthorized modification. This project is not a replacement for enterprise-grade endpoint detection or security monitoring solutions.

## 👨‍💻 Developer

**Pratham Shinde**

Cybersecurity Analyst | Aspiring SOC Analyst

- GitHub: https://github.com/quberlate 
- LinkedIn: www.linkedin.com/in/pratham-shinde-1b98982ab

---

⭐ If you find this project interesting, feel free to explore the repository!
