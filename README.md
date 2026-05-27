# AI Financial Fraud Detection System

Enterprise-style fraud analytics platform with a Streamlit command center, FastAPI prediction service, CSV batch scoring, and interactive Plotly analytics.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.128+-009688.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.50+-ff4b4b.svg)
![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Analytics-3f4f75.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## Highlights

- Real-time fraud scoring with probability, confidence, risk level, and recommended action.
- CSV upload prediction with smart feature mapping, missing value handling, chunked processing, filtering, and export.
- Advanced fraud analytics: trends, heatmaps, segmentation, amount analysis, confidence analysis, and feature correlation.
- FastAPI service with health checks, single prediction, batch prediction, CSV prediction, and model metadata endpoints.
- Production-minded structure with shared preprocessing, logging, tests, Docker files, CI, security docs, and contribution templates.

## Screenshots

Replace these placeholders with real captures before publishing:

| View | Placeholder |
| --- | --- |
| Dashboard Overview | `docs/screenshots/dashboard-overview.png` |
| CSV Upload Prediction | `docs/screenshots/csv-upload-predictions.png` |
| Advanced Analytics | `docs/screenshots/advanced-analytics.png` |
| API Docs | `docs/screenshots/api-docs.png` |

See [docs/screenshots/README.md](docs/screenshots/README.md).

## Project Structure

```text
.
├── api/                    # FastAPI app, routes, and Pydantic schemas
├── dashboard/              # Streamlit dashboard and UI utilities
├── src/                    # Core model loading, prediction, config, batch processing
├── tests/                  # Unit and integration tests
├── notebooks/              # Exploration, training, API, and deployment walkthroughs
├── docs/                   # Architecture, workflow, roadmap, screenshot placeholders
├── examples/               # Example CSV template for upload workflows
├── assets/                 # Static assets and SQL schema
├── fraud_model.pkl         # Model artifact used by local app/API
├── scaler.pkl              # Feature scaler artifact used by local app/API
├── requirements.txt
├── pyproject.toml
├── docker-compose.yml
├── Dockerfile
└── Dockerfile.dashboard
```

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
```

On macOS, XGBoost model artifacts may require OpenMP:

```bash
brew install libomp
```

Run the dashboard:

```bash
python3 run_dashboard.py
```

Open:

```text
http://localhost:8501
```

Run the API:

```bash
python3 run_api.py
```

Open:

```text
http://localhost:8000/api/docs
```

## Dashboard Modules

- **Executive Overview**: portfolio KPIs, fraud distribution, risk trends, high-risk transactions.
- **Real-Time Prediction**: manual transaction scoring with risk gauge and confidence explanation.
- **CSV Upload Prediction**: upload, validate, map features, score rows, filter results, and download CSVs.
- **Fraud Analytics**: confidence distribution, amount distribution, and channel risk matrix.
- **Advanced Analytics**: date/risk/fraud-type/channel filters, heatmap, trend analysis, segmentation, correlation, and insight panels.
- **Prediction History**: session predictions and portfolio monitoring stream.
- **Model Intelligence**: artifact status, feature order, confidence threshold, and feature importance.

If native model dependencies are unavailable, the dashboard and CSV workflow can use demo scoring so the product experience remains explorable. Production deployments should install all model runtime dependencies and validate artifact loading during startup.

## API Overview

Base URL: `http://localhost:8000/api/v1`

| Endpoint | Method | Purpose |
| --- | --- | --- |
| `/health` | GET | Service and model health |
| `/ready` | GET | Readiness probe |
| `/predict` | POST | Single transaction prediction |
| `/predict-proba` | POST | Fraud and legitimate probabilities |
| `/predict-batch` | POST | JSON batch prediction |
| `/predict-csv` | POST | Multipart CSV upload prediction |
| `/model/info` | GET | Model metadata |
| `/model/reload` | POST | Reload model/scaler artifacts |
| `/metrics` | GET | Basic service metadata |

Expected feature order:

```text
Time, V1, V2, ..., V28, Amount
```

## CSV Upload Format

Use `examples/sample_transactions.template` as a starting point. The upload pipeline maps common aliases such as `transaction_amount`, `time_seconds`, and `v_1` to the model feature schema.

Generated output columns:

- `Prediction`
- `Fraud Probability`
- `Risk Level`
- `Confidence`
- `Confidence Explanation`
- `Recommended Action`

## Development

```bash
make install
make test
make lint
make type-check
```

Format code:

```bash
make format
```

Run tests directly:

```bash
python3 -m pytest tests/
```

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Demo Workflow](docs/DEMO_WORKFLOW.md)
- [Roadmap](docs/ROADMAP.md)
- [Security Policy](SECURITY.md)
- [Contributing](CONTRIBUTING.md)

## Production Notes

- Replace demo scoring with validated production artifact loading.
- Restrict CORS origins and add authentication before exposing the API.
- Enforce upload size limits and file validation at the proxy or gateway.
- Store model artifacts in an artifact registry or object storage.
- Add centralized logs, audit trails, rate limiting, and monitoring.
- Never commit customer data, private transaction exports, or secrets.

## License

MIT License. See [LICENSE](LICENSE).
