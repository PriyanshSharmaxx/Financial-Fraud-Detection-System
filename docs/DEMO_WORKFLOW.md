# Demo Workflow

Use this flow for a portfolio walkthrough, GitHub README screenshots, or a short screen recording.

## 1. Start the Dashboard

```bash
python3 run_dashboard.py
```

Open `http://localhost:8501`.

## 2. Review Executive Overview

- Confirm model status in the sidebar.
- Review KPI cards: transactions, frauds detected, fraud rate, confidence, and value at risk.
- Inspect portfolio trend and fraud distribution charts.

## 3. Run a Real-Time Prediction

- Open `Real-Time Prediction`.
- Select a transaction preset or enter custom values.
- Score the transaction.
- Capture the fraud probability gauge, confidence score, and recommended action.

## 4. Upload a CSV

- Open `CSV Upload Prediction`.
- Upload a CSV with `Time`, `V1`-`V28`, and `Amount`.
- Confirm the detected feature mapping.
- Run batch prediction.
- Filter by fraud-only or risk level.
- Download the full predicted CSV and fraud-only CSV.

## 5. Explore Advanced Analytics

- Open `Advanced Analytics`.
- Adjust date, risk, fraud type, and channel filters.
- Capture the trend chart, heatmap, segmentation treemap, and correlation heatmap.

## Screenshot Placeholders

Replace the placeholder files in `docs/screenshots/` with real captures:

- `dashboard-overview.png`
- `csv-upload-predictions.png`
- `advanced-analytics.png`
- `api-docs.png`
