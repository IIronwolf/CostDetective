# Week 2: Detection and Incident Knowledge

## Goal
Build two independent modules: **statistical billing-anomaly detection** and **PostgreSQL/`pgvector` incident retrieval**. Week 3 owns the billing database loader, FastAPI service, and LangGraph agent.

---

## One-time foundation
The shared configuration is already committed. Do not edit `requirements.txt`, `.gitignore`, `.env.example`, `db/init.sql`, `docs/data_contract.md`, or `docs/scenario_bible.md` in either team PR.

1. Create a fresh environment and install dependencies:
   ```bash
   python -m venv .venv
   # activate .venv, then:
   python -m pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env`. Never commit `.env`.
3. Set up **Supabase**:
   * Create a project at [supabase.com](https://supabase.com).
   * Click **Connect → Connection string → Session pooler** and copy the URI for `DATABASE_URL` in your `.env` (replace `[YOUR-PASSWORD]`).
   * Run `db/init.sql` in the Supabase **SQL Editor**.
4. Verify your connection:
   ```bash
   python -c "import os, psycopg; from dotenv import load_dotenv; load_dotenv(); print(psycopg.connect(os.environ['DATABASE_URL']).execute(\"SELECT extversion FROM pg_extension WHERE extname = 'vector'\").fetchone())"
   ```

> **Note:** The first use of `all-MiniLM-L6-v2` downloads model files from Hugging Face. Download them before an offline work session; never commit model caches.

---

## Team boundaries

| Team | Branch | Owned paths |
| :--- | :--- | :--- |
| Data & anomaly detection | `feat/w2-data` | `experiments/week2_pandas.ipynb`, `generators/billing_generator.py`, `data/billing_*.csv`, `tools/anomaly.py`, `tests/test_anomaly.py`, `tests/test_adversarial.py` |
| Incident knowledge & RAG | `feat/w2-rag` | `data/incidents/`, `experiments/embedding_check.py`, `rag/` |

* Each team submits **one combined PR**. Inside your team, split files on Day 1 and always run `git pull origin <branch>` before starting work and before pushing.
* Start from current `main` with `git fetch origin`, `git checkout main`, `git merge origin/main`, then create or update the team branch.
* Before pushing, run `git fetch origin` and merge `origin/main` (do not use an `upstream` remote—this repository has only `origin`).

---

## Team 1: Data & anomaly detection (`feat/w2-data`)

1. Add `experiments/week2_pandas.ipynb`, loading `data/billing.csv`, calculating per-service 7-day rolling baseline mean/std, percent change, and z-score, and plotting one normal and one spike series.
2. Extend `generators/billing_generator.py` with deterministic `seed=42` generation of `data/billing_clean.csv` and `data/billing_scn_01.csv` through `data/billing_scn_05.csv`, using `docs/scenario_bible.md` and the exact CSV contract.
3. Implement only this public API in `tools/anomaly.py`:
   ```python
   def detect_anomalies(
       df: pd.DataFrame,
       window: int = 7,
       threshold: float = 3.0,
   ) -> list[dict]:
       ...
   ```
   Calculate each service baseline from the **previous 7 observations only** (exclude the current row). Do not evaluate a row until it has 7 prior observations. Use population standard deviation (`ddof=0`), flag only positive cost z-scores at or above `threshold`, and return finite values in ascending date/service order using the fields in `docs/data_contract.md`.
4. Add `tests/test_anomaly.py` and `tests/test_adversarial.py`. Required expectations:
   * **clean data:** no detections;
   * **SCN-01:** at least one EC2 detection in Feb 18–22;
   * **SCN-02:** at least one EC2 detection;
   * **SCN-03:** at least one NAT Gateway detection;
   * **SCN-04:** at least one S3 detection (ensure the ramp slope in `docs/scenario_bible.md` crosses `z >= 3.0`);
   * **SCN-05:** at least one EC2 or RDS statistical detection (it is legitimate business activity, but the detector has no business context—later stages decide whether it is actionable);
   * **edge cases:** flat zero-variance input and input shorter than 7 rows return `[]`, with no `NaN`, infinity, or division error.

**Verify:**
```bash
pytest tests/test_anomaly.py tests/test_adversarial.py -v
```

---

## Team 2: Incident knowledge & RAG (`feat/w2-rag`)

1. Create structured Markdown runbooks for `SCN-01` through `SCN-05` in `data/incidents/`. Each must contain: **Incident ID/title**, **affected services**, **symptoms**, **root cause**, **metrics to check**, and **remediation steps**.
2. `experiments/embedding_check.py` must load `sentence-transformers/all-MiniLM-L6-v2`, embed 3–5 related/unrelated query-snippet pairs, and print cosine similarities showing related pairs rank higher.
3. `rag/ingest.py` reads the runbooks, chunks them with `doc_id`, `source`, and `title`, embeds 384-dimension vectors, and writes to `incident_chunks` using `DATABASE_URL` loaded with `python-dotenv`.
   * Must be idempotent using `ON CONFLICT (doc_id, content) DO NOTHING`.
   * Before re-ingesting a changed document, delete that document's old chunks **in the same transaction**, then insert the newly generated chunks.
4. Implement exactly:
   ```python
   def search_incidents(query: str, k: int = 3) -> list[dict]:
       ...
   ```
   Uses `pgvector` cosine distance (`<=>`) and returns `doc_id`, `snippet`, and `score` (**cosine similarity = `1 - distance`, higher is better**), ordered best match first. Validate `k > 0` and return an empty list for an empty query.
5. `rag/retrieval_test.py` contains at least **10 realistic symptom queries** with expected document IDs; it prints the query, top 3 results, pass/fail, and overall top-3 hit rate. **Target: at least 70%.**

**Verify:**
```bash
python rag/ingest.py
python rag/retrieval_test.py
```

> If a shared Supabase database is used, use one project/schema per team branch or coordinate resets—do not delete another team's rows.