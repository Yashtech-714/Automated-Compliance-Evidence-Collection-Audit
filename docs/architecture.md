# Compliance Evidence Platform — Architecture

## System Architecture Diagram

```mermaid
flowchart TD
    subgraph INPUT["📄 Data Sources"]
        PD["Policy Documents\npolicy_documents.txt"]
        EA["Evidence Artifacts\nevidence_artifacts.csv"]
        CT["AWS CloudTrail\ncloudtrail_connector.py"]
        AAD["Azure Active Directory\nazuread_connector.py"]
    end

    subgraph PARSE["🔍 Parsing & Ingestion"]
        PP["parse_policy.py\nExtract requirements"]
        LE["load_evidence.py\nNormalise evidence"]
    end

    subgraph STORE["💾 Storage"]
        REQCSV["requirements.csv"]
        EVCSV["evidence_artifacts.csv"]
        SQLITE["SQLite\ncompliance.db"]
    end

    subgraph MAP["🧠 AI Mapping Engine"]
        ST["SentenceTransformer\nall-MiniLM-L6-v2"]
        FAISS["FAISS Index\nVector similarity search"]
        TOPK["Top-K Evidence Mapper\nevidence_mapper.py\ntop_k=5"]
        LINKS["requirement_evidence_links.csv"]
    end

    subgraph ENGINE["⚙️ Compliance Engine"]
        CE["compliance_engine.py\nStatus + Confidence scoring"]
        GE["gap_engine.py\nMissing / Stale / Low-conf / Rejected"]
        FC["framework_coverage.py\nCoverage % per framework"]
        ME["metrics.py\nCoverage, Compliance, Freshness"]
        NG["narrative_generator.py\nGroq LLM (llama-3.1-8b)"]
    end

    subgraph REPORT["📊 Reporting"]
        RG["report_generator.py\nPDF + JSON"]
        FS["framework_summary.csv"]
    end

    subgraph API["🚀 FastAPI Backend :8000"]
        MAIN["api/main.py\nFastAPI + CORS"]
        DR["GET /api/dashboard/metrics\nGET /api/dashboard/charts\nGET /api/dashboard/risks"]
        RR["GET /api/requirements\nGET /api/requirements/{id}"]
        EVR["GET /api/evidence"]
        FWR["GET /api/frameworks"]
        GR["GET /api/gaps\nGET /api/gaps/summary"]
        RPR["GET /api/reports\nPOST /api/export/json\nPOST /api/export/pdf"]
    end

    subgraph FRONTEND["💻 React Frontend :5173"]
        DASH["Dashboard\nMetrics + Charts + Risks"]
        REQ["Requirements Page\nSortable table"]
        REQD["Requirement Detail\nTop-K evidence + Narrative + Timeline"]
        EV["Evidence Page\nFreshness badges"]
        FW["Frameworks Page\nCoverage by framework"]
        GA["Gap Analysis Page\nCategorised gaps"]
        RP["Reports Page\nExport PDF/JSON"]
    end

    PD --> PP --> REQCSV
    EA --> LE --> EVCSV
    CT --> LE
    AAD --> LE

    REQCSV --> SQLITE
    EVCSV --> SQLITE

    REQCSV --> ST
    EVCSV --> ST
    ST --> FAISS
    FAISS --> TOPK --> LINKS

    LINKS --> CE --> ENGINE
    CE --> GE
    CE --> FC --> FS
    CE --> ME
    CE --> NG

    ENGINE --> RG

    LINKS --> API
    REQCSV --> API
    EVCSV --> API
    ENGINE --> API

    MAIN --> DR
    MAIN --> RR
    MAIN --> EVR
    MAIN --> FWR
    MAIN --> GR
    MAIN --> RPR

    DR --> DASH
    RR --> REQ
    RR --> REQD
    EVR --> EV
    FWR --> FW
    GR --> GA
    RPR --> RP
```

## Component Summary

| Component | Location | Purpose |
|-----------|----------|---------|
| Policy Parser | `src/parser/parse_policy.py` | Extracts structured requirements from policy text |
| Evidence Loader | `src/ingestion/load_evidence.py` | Normalises evidence CSVs into standard schema |
| Evidence Mapper | `src/mapping/evidence_mapper.py` | SentenceTransformer + FAISS top-K semantic matching |
| Compliance Engine | `src/engine/compliance_engine.py` | Status + confidence scoring per requirement |
| Gap Engine | `src/engine/gap_engine.py` | Categorises missing/stale/low-conf/rejected evidence |
| Framework Coverage | `src/engine/framework_coverage.py` | Per-framework coverage % computation |
| Metrics | `src/engine/metrics.py` | Coverage %, Compliance %, Avg Confidence, Freshness % |
| Narrative Generator | `src/reporting/narrative_generator.py` | Groq LLM (llama-3.1-8b) auditor narratives with fallback |
| Report Generator | `src/reporting/report_generator.py` | PDF + JSON compliance reports via ReportLab |
| SQLite Store | `src/storage/sqlite_store.py` | Persistent storage for requirements, evidence, links |
| FastAPI Backend | `api/main.py` | REST API serving all compliance data |
| CloudTrail Connector | `connectors/cloudtrail_connector.py` | Mock AWS CloudTrail evidence generator |
| Azure AD Connector | `connectors/azuread_connector.py` | Mock Azure Active Directory evidence generator |
| React Frontend | `frontend/src/` | Full dashboard with 7 pages, Recharts visualisations |

## Data Flow

```
Policy Text → requirements.csv → SentenceTransformer embeddings
                                        ↓
Evidence CSV → normalised evidence → FAISS index
                                        ↓
                              top-K similarity links
                                        ↓
                           compliance_engine (COMPLIANT / NON-COMPLIANT / STALE)
                                        ↓
                     ┌──────────────────┴──────────────────┐
               gap_engine                         framework_coverage
                     ↓                                      ↓
              gaps API                             framework_summary.csv
                     └──────────────────┬──────────────────┘
                                   FastAPI /api
                                        ↓
                                React Dashboard
```

## Evaluation Metrics

| Metric | Formula | Target |
|--------|---------|--------|
| **Coverage %** | requirements_with_evidence / total_requirements | > 90% |
| **Compliance %** | compliant_requirements / total_requirements | > 80% |
| **Average Confidence** | mean(cosine_similarity) across top-K links | > 0.75 |
| **Evidence Freshness %** | evidence_age ≤ 30 days / total_evidence | > 85% |

## Freshness Bands

| Band | Age Threshold | Display |
|------|--------------|---------|
| 🟢 Fresh | 0 – 30 days | Green badge |
| 🟡 Warning | 31 – 90 days | Yellow badge |
| 🔴 Stale | > 90 days | Red badge |

## API Endpoints

```
GET  /api/health
GET  /api/dashboard/metrics
GET  /api/dashboard/charts
GET  /api/dashboard/risks
GET  /api/requirements
GET  /api/requirements/{id}
GET  /api/evidence
GET  /api/frameworks
GET  /api/gaps
GET  /api/gaps/summary
GET  /api/reports
POST /api/export/json
POST /api/export/pdf
```

## Starting the Platform

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Start the FastAPI backend (from project root)
uvicorn api.main:app --reload --port 8000

# 3. Start the React frontend (in a separate terminal)
cd frontend
npm install
npm run dev

# 4. Open: http://localhost:5173
# API docs: http://localhost:8000/docs
```
