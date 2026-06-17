# Hospital Readmission Penalty Pipeline

**Which hospital characteristics predict CMS readmission penalties?**

Since 2012, CMS (Centers for Medicare & Medicaid Services) penalizes hospitals that have too many patients returning within 30 days of their discharge for the same condition. If a hospital's readmission rate exceeds what is expected given their number of patients, they lose up to 3% of Medicare reimbursements. This totals over $500M in penalties across ~2,500 hospitals. The goal here was to attempt to figure out what kind of characteristics a hospital may have that contribute to a higher readmission rate. To achieve this, I built an ELT pipeline using public CMS data and analyzed penalty patterns across ~3,000 hospitals.

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python&logoColor=white)
![Airflow](https://img.shields.io/badge/Airflow-2.7-017CEE?logo=apacheairflow&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-yellow?logo=duckdb&logoColor=black)
![AWS S3](https://img.shields.io/badge/AWS_S3-569A31?logo=amazons3&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

---

## Architecture

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   CMS APIs   │────▶│    S3/Raw    │────▶│  S3/Staged   │────▶│   S3/Mart    │
│  (4 sources) │     │  (Parquet)   │     │  (Parquet)   │     │  (Parquet)   │
└──────────────┘     └──────────────┘     └──────────────┘     └──────────────┘
                                                                      │
                                                                      ▼
                                                               ┌──────────────┐
                                                               │  Streamlit   │
                                                               │  Dashboard   │
                                                               └──────────────┘
```

**Orchestrated by Apache Airflow:**

![Airflow DAG](assets/dag_screenshot.png)

---

## Key Findings

The dashboard breaks down penalty patterns to see if certain hospital characteristics correlate with higher readmission rates:
- Does ownership matter? (for-profit vs non-profit)
- Does the location play a role? (rural vs urban)  
- Does the bed count of a hospital have any effect?
- Are some states just worse than others?

![Dashboard](assets/dashboard_screenshot.png)

---

## Quick Start

**Prerequisites:** Docker Desktop, AWS account with S3 bucket

```bash
git clone https://github.com/leefilo/hospital-readmission-pipeline.git
cd hospital-readmission-pipeline
```

Create a `.env` file with your AWS credentials:
```
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
AWS_DEFAULT_REGION=us-east-2
S3_BUCKET=your-bucket-name
```

Start the pipeline:
```bash
docker compose build
docker compose up -d
```

Access Airflow at http://localhost:8080 (admin/admin). Trigger the `hospital_pipeline` DAG.

**Run the dashboard:**
```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

---

## Data Sources

| Dataset | Source | Description |
|---------|--------|-------------|
| HRRP | CMS API | Excess readmission ratios, penalty status |
| Hospital Info | CMS API | Ownership, type, overall ratings |
| Complications | CMS API | Mortality rates, PSI-90 safety scores |
| Cost Reports | CMS | Beds, staffing, revenue, rural/urban |

---

## Project Structure

```
hospital-readmission-pipeline/
├── dags/
│   └── hospital_pipeline.py      # Airflow DAG definition
├── src/
│   ├── ingestion/
│   │   ├── ingest.py             # CMS API ingestion
│   │   └── ingest_cost.py        # Cost report ingestion
│   ├── transformation/
│   │   ├── staging/              # Clean + type each source
│   │   └── marts/                # Join into analytical table
│   └── utils.py                  # S3 path resolution
├── dashboard/
│   └── app.py                    # Streamlit dashboard
├── docker-compose.yaml
├── Dockerfile
└── requirements.txt
```

---

## Pipeline DAG

```
ingest ──────────┬──▶ stg_hrrp ──────────┐
                 │                       │
ingest_cost ─────┼──▶ stg_info ──────────┼──▶ hospital_performance_mart
                 │                       │
                 ├──▶ stg_complications ─┤
                 │                       │
                 └──▶ stg_costs ─────────┘
```

---

## Tech Decisions

**DuckDB over Postgres:** I didn't necessarily need a running database server. DuckDB happened to fill my needs by being able to read and write Parquet directly and kept everything relatively simple.
**S3 over local storage:** I wanted to integrate some kind of cloud usage as a way to practice and to familiarize myself more with AWS.

---

## What I Learned

- Designing using a raw -> staged -> mart architecture
- DuckDB usage through Python
- Airflow task dependencies and BashOperator patterns
- Docker main principles
