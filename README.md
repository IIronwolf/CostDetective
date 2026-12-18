# CostDetective

**CostDetective** is an agentic AI system for automated cloud cost root-cause investigation. Instead of stopping at *what* spiked on a cloud bill, CostDetective correlates billing anomalies with Kubernetes cluster state, Terraform infrastructure diffs, Git commit history, and historical incident runbooks to identify *why* spend jumped.

* **Mentors:** Aman Nagpal, Lucky Verma, Pari Tibrewal
* **Mentees:** Ashutosh, Arav, Nancy, Akshaj, Darsh


---

## System Architecture & Roadmap

1. **Synthetic Data & Schema Foundations:** Deterministic cloud billing, Kubernetes, Terraform, and Git log generators modeled after real cloud APIs.
2. **Statistical Anomaly Detection:** Time-series analysis (`pandas`, rolling z-scores) exposed via REST APIs (`FastAPI`).
3. **Incident Knowledge Base (RAG):** Vector embeddings and PostgreSQL/`pgvector` retrieval over historical postmortems and runbooks.
4. **Evidence Investigation Tools:** Typed Python inspection tools covering Billing, Kubernetes, Terraform, and Git history.
5. **Autonomous Investigation Agent:** A `LangGraph` ReAct agent with confidence calibration and step guardrails.
6. **Evaluation & Dashboard:** Quantitative evaluation suite against a non-agentic baseline and a `React` investigation UI.

---

## Repository Structure

```text
costdetective/
├── data/                     # Generated synthetic datasets (e.g., billing.csv)
├── generators/               # Scenario-driven Python data generators
├── experiments/              # Local API & CLI schema probe scripts
├── docs/
│   ├── scenario_bible.md     # Master specs for SCN-01 through SCN-06
│   └── data_contract.md      # Raw API fields -> CostDetective schema contract
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Local Setup

### Prerequisites
* **Python 3.11+**
* **Git** & **VS Code**
* **Terraform CLI**

### Installation
```bash
git clone <YOUR_GITHUB_REPO_URL>
cd costdetective
python -m venv .venv

# Activate virtual environment:
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Windows CMD:        .venv\Scripts\activate.bat
# macOS / Linux:      source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt
```

---

## Git Branch & PR Workflow

All changes merge into `main` via Pull Requests reviewed by a mentor—never push directly to `main`.

```bash
git checkout main
git pull origin main
git checkout -b feat/<feature-name>

# Stage, commit, and push your branch:
git add .
git commit -m "feat: <concise description>"
git push -u origin feat/<feature-name>
```
