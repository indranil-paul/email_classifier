<p align="center">
  <img src="assets/logo.png" alt="Email Classifier Logo" width="200" />
</p>

<h1 align="center">Email Classifier API</h1>

<p align="center">
  <strong>A hybrid rule-based & multilingual machine learning REST API for automated email subject classification and audit logging.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/FastAPI-0.115.2-009688?style=flat&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/LaBSE-Multilingual%20(109%20Languages)-blue?style=flat" alt="LaBSE" />
  <img src="https://img.shields.io/badge/scikit--learn-1.6.1-F7931E?style=flat&logo=scikitlearn&logoColor=white" alt="scikit-learn" />
  <img src="https://img.shields.io/badge/SQLite-SQLAlchemy%202.0-003B57?style=flat&logo=sqlite&logoColor=white" alt="SQLite" />
  <img src="https://img.shields.io/badge/Tests-Pytest-0A9EDC?style=flat&logo=pytest&logoColor=white" alt="Pytest" />
</p>

---

## Overview

**Email Classifier** is a modular FastAPI microservice that routes incoming business emails into predefined operational categories (e.g., *Account Creation*, *Approvals*, *Conversion*, *Deal Extension*). It combines a fast deterministic junk filter with a two-stage ML pipeline—**LaBSE** (Language-agnostic BERT Sentence Embeddings) paired with a scikit-learn **Logistic Regression** classifier—and persists every prediction to a SQLite database for auditing and observability.

### Key Features

- **Multilingual Semantic Embeddings:** Powered by [LaBSE (`sentence-transformers/LaBSE`)](https://huggingface.co/sentence-transformers/LaBSE), mapping 109 languages into a shared 768-dimensional vector space.
- **Fast Two-Tier Classification:** Deterministic rule-based junk guard (`is_junk_email`) filters spam keywords, suspicious domains, and malformed subjects before invoking the ML model.
- **Decoupled Offline Training Pipeline:** Extracts raw `.eml` archives from ZIP files, maps folder names to class labels, trains Logistic Regression, and exports serialized artifacts (`joblib`, `pickle`, and evaluation metrics `json`).
- **Versioned REST API:** Clean FastAPI service mounted under `/api/v1` with Pydantic request/response validation, CORS middleware, Swagger UI, and graceful shutdown signal handling (`SIGINT`/`SIGTERM`).
- **Audit Logging & Model Observability:** Logs predictions with UTC timestamps to SQLite (`logs.db`) via SQLAlchemy ORM and exposes `/logs` and `/metrics` endpoints.
- **Automated Testing:** Integration test suite built with `pytest` and FastAPI `TestClient`.

---

## System Architecture

![Email Classifier Detailed System Architecture](assets/system_architecture.png)

<details>
<summary><strong>Deep-Dive Segment Diagrams (Click to Expand)</strong></summary>

<br />

### 1. Offline Training & ETL Pipeline (`email_preparator.py` & `email_classifier_trainer.py`)
Unpacks `data/Email Examples.zip`, uses folder names as ground-truth categories, filters junk emails, generates 768-dim LaBSE embeddings, trains Logistic Regression, and writes evaluation metrics.

![Offline Training Pipeline](assets/etl.png)

---

### 2. Model Artifacts & Asset Lifecycle (`output/`)
Decouples offline batch training from online serving via three persisted artifacts (`email_classifier.joblib`, `category_encoder.pkl`, `model_metrics.json`) over a shared frozen LaBSE backbone.

![Model Artifacts Lifecycle](assets/ml.png)

---

### 3. Online FastAPI Inference Service (`/api/v1`)
Handles request validation via Pydantic, short-circuits junk subjects, executes ML inference for clean inputs, persists `PredictionLog` entries to SQLite, and serves `/logs` and `/metrics`.

![Online FastAPI Inference Service](assets/api.png)

---

### 4. Inference & Junk-Filter Decision Workflow (`POST /api/v1/classify`)
Traces every validation, regex/keyword guardrail, ML inference, and fallback branch inside `classify_emails()`.

![Inference Decision Workflow](assets/inference_decision_workflow.png)

</details>

<details>
<summary><strong>Design, UML & Evolution Diagrams (Click to Expand)</strong></summary>

<br />

### Use Case Diagram
Maps the actors (`API Client`, `ML Engineer`, `Pytest`) and their interactions with the classification, logging, metrics, and training pipelines.

![Use Case Diagram](assets/use_case_diagram.png)

---

### Class & Data Model Diagram
Illustrates Pydantic DTOs (`Email`, `EmailResponse`), the SQLAlchemy ORM entity (`PredictionLog`), and core service classes.

![Class & Data Model Diagram](assets/class_diagram.png)

---

### Module & Dependency Graph
Shows the layered import structure across `app/api`, `app/services`, `app/db`, `app/models`, and `app/shared`.

![Module & Dependency Graph](assets/module_and_dependency_graph.png)

---

### Architecture Evolution Diagram (Current POC → Production Target)
Outlines the roadmap from the local POC to a horizontally scaled, production-ready architecture with ONNX/singleton model loading, Redis caching, message queues, and PostgreSQL.

![Architecture Evolution Diagram](assets/architecture_evolution_diagram.png)

</details>

---

## Project Structure

```text
.
├── app/
│   ├── api/
│   │   ├── api.py                      # Route handlers (/classify, /logs, /metrics)
│   │   └── urls.py                     # Centralized endpoint path constants
│   ├── db/
│   │   └── database.py                 # SQLite engine & request-scoped session dependency
│   ├── models/
│   │   ├── models.py                   # SQLAlchemy ORM model (PredictionLog)
│   │   └── schemas.py                  # Pydantic request/response schemas
│   ├── services/
│   │   ├── email_preparator.py         # ZIP extraction & .eml parsing ETL
│   │   ├── email_classifier_trainer.py # LaBSE embedding + LogisticRegression trainer
│   │   └── email_classifier.py         # Online inference & DB logging service
│   ├── shared/
│   │   ├── config.py                   # Centralized settings, paths, & junk rules
│   │   ├── logger.py                   # Structured application logger
│   │   └── utils.py                    # Junk filter, log fetcher, & shutdown handler
│   ├── utils/
│   │   └── redis.py                    # Scaffold for future Redis caching & rate limiting
│   ├── main.py                         # FastAPI app factory, CORS, & /api/v1 router
│   └── run.py                          # Uvicorn entrypoint with signal handlers
├── assets/
│   ├── logo.png                        # Project logo
│   ├── system_architecture.png         # High-level system architecture
│   ├── etl.png                         # Segment 1: Offline training & ETL pipeline
│   ├── ml.png                          # Segment 2: Model artifacts lifecycle
│   ├── api.png                         # Segment 3: Online FastAPI inference service
│   ├── inference_decision_workflow.png # Detailed junk-filter & classification flow
│   ├── use_case_diagram.png            # UML use case diagram
│   ├── class_diagram.png               # UML class & data model diagram
│   ├── module_and_dependency_graph.png # Module import & dependency graph
│   └── architecture_evolution_diagram.png # POC vs. production-ready roadmap
├── output/
│   ├── category_encoder.pkl            # Persisted LabelEncoder
│   ├── email_classifier.joblib         # Persisted LogisticRegression model
│   └── model_metrics.json              # Precision, recall, F1 evaluation report
├── tests/
│   ├── test.py                         # Pytest API integration tests
│   └── test_data.py                    # Sample valid, junk, and invalid payloads
└── requirements.txt
```

---

## Getting Started

### 1. Install Dependencies

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Train the Model (Optional if `output/` artifacts already exist)

Place your labeled archive at `data/Email Examples.zip` (organized with one folder per category containing `.eml` files), then run:

```bash
PYTHONPATH=.:app/services python app/services/email_classifier_trainer.py
```

This generates `data/extracted_emails.csv` along with `email_classifier.joblib`, `category_encoder.pkl`, and `model_metrics.json` inside `output/`.

### 3. Start the API Server

```bash
uvicorn app.main:application --host 0.0.0.0 --port 8000
```

Or launch via the entrypoint script (supports environment overrides):

```bash
cd app && python run.py
```

| Environment Variable | Default | Description |
| :--- | :--- | :--- |
| `APP_HOST` | `0.0.0.0` | Server bind host |
| `APP_PORT` | `8000` | Server bind port |
| `APP_RELOAD` | `false` | Enable Uvicorn auto-reload (`true`/`false`) |
| `APP_WORKERS` | `1` | Number of Uvicorn worker processes |

Interactive API documentation (Swagger UI) is available at:
```text
http://localhost:8000/docs
```

### 4. Run Tests

```bash
pytest tests/test.py -v
```

---

## API Reference

All endpoints are versioned under `/api/v1`.

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/v1/classify` | Classifies an email subject line and logs non-junk predictions to SQLite |
| `GET` | `/api/v1/logs` | Returns all logged predictions stored in `logs.db` |
| `GET` | `/api/v1/metrics` | Returns per-class precision, recall, F1-score, and support from the last training run |

### Example: Classify an Email Subject

```bash
curl -X POST "http://localhost:8000/api/v1/classify" \
  -H "Content-Type: application/json" \
  -d '{"subject": "Customer creation request"}'
```

**Response (`200 OK`):**
```json
{
  "category": "Account Creation"
}
```

### Example: Fetch Prediction Logs

```bash
curl -X GET "http://localhost:8000/api/v1/logs"
```

### Example: Fetch Model Evaluation Metrics

```bash
curl -X GET "http://localhost:8000/api/v1/metrics"
```

---

## Roadmap & Production Enhancements

- [ ] **Startup Singleton Loading:** Move `LaBSE` and `LogisticRegression` loading into FastAPI `lifespan` (`app.state`) to eliminate per-request model reload overhead.
- [ ] **Redis Caching & Rate Limiting:** Implement `app/utils/redis.py` to cache normalized subject predictions and enforce per-client rate limits.
- [ ] **Confidence Thresholding:** Use `predict_proba()` to route low-confidence predictions to `Uncategorized` for human-in-the-loop review.
- [ ] **Stratified Splits & Cross-Validation:** Add `stratify=y` during training splits and support larger labeled datasets.
- [ ] **Production Storage:** Migrate audit logs from SQLite to PostgreSQL with asynchronous background ingestion.