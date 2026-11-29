# AAVAIL Revenue Forecasting — End-to-End AI Workflow

Independent educational implementation. **All bundled revenue records and reported results are synthetic demonstrations, not IBM AAVAIL course data.** Replace them with authorized course JSON files before claiming course-specific results. No actual customer data is included.

## Business objective
Forecast daily revenue for a selected country or all markets, supporting planning and resource allocation. The demo covers 550 days and three markets. Missing/invalid dates, countries and revenue are rejected; negative revenue is excluded (review this assumption for real refunds). Missing calendar days are assumed to represent zero revenue; validate that assumption before real use.

## Run locally
```bash
pip install -r requirements.txt
python generate_demo.py
python train.py --data data/demo
python run_tests.py
uvicorn app:app --port 8000
```
Open http://localhost:8000/docs to try the interactive REST API. FastAPI is used instead of Flask; the JSON endpoint contract is equivalent. Example:
```bash
curl -X POST http://localhost:8000/predict -H 'Content-Type: application/json' -d '{"country":"Singapore","date":"2021-07-04"}'
curl -X POST http://localhost:8000/predict -H 'Content-Type: application/json' -d '{"country":"all","date":"2021-07-04"}'
curl http://localhost:8000/monitor
```
The demo ends 2021-07-03. Forecasts support the next 90 days using recursive daily predictions. Country names are case-sensitive. Use authorized JSON data with `country`, `revenue` (or `price`), and `date` (or `year`, `month`, `day`). Check that price means transaction revenue in the original schema. Each JSON file must contain a record or list of records.

## Evaluation
Chronological 80/20 split, seven-day seasonal naive baseline, Ridge, Random Forest and Gradient Boosting. Lag features use only earlier observations. The holdout is a rolling one-step evaluation with observed historical lags; it does not measure recursive 90-day forecast accuracy. Candidate selection uses this holdout, so scores are validation results, not independent final test estimates. The best learned model for each market is refitted on all observations.

![Daily revenue](reports/eda_revenue.png)

![Baseline comparison](reports/baseline_comparison.png)

See [metrics](reports/metrics.csv) and [test results](reports/test_results.txt). These are demo results only.

## Docker
```bash
docker build -t aavail-capstone .
docker run --rm -p 8000:8000 aavail-capstone
```
The Dockerfile generates demo data, trains models and runs tests at build time. Docker was unavailable in the authoring runtime, so the image has not been verified here. GitHub Actions is configured to build it and run tests. For persistent logs, mount a writable volume at /app/logs.

## Peer review checklist
| Criterion | Evidence |
|---|---|
| API unit tests | tests/test_all.py |
| Model unit tests | tests/test_all.py |
| Logging unit tests | tests/test_all.py |
| Single test runner | run_tests.py; nine passing local tests |
| Monitoring | /monitor, monitoring.py; errors, latency, observed MAE when actuals are supplied in log records |
| Isolated I/O | TemporaryDirectory for test data, models and logs |
| Country and all-market API | POST /predict |
| Automated ingestion | ingestion.py, train.py |
| Multiple models | model.py, reports/metrics.csv |
| EDA plots | reports/eda_revenue.png |
| Containerization | Dockerfile; build not yet verified |
| Baseline visualization | reports/baseline_comparison.png |

## Limitations and next steps
Real outcomes must be joined to logged predictions to monitor accuracy; this implementation exposes an MAE calculation for matched records but does not automate that join. The latency alert threshold is illustrative. Add authentication and deployment security before production. Validate real data assumptions, run independent rolling-origin multi-step evaluation, and confirm the Docker build before submission. Do not claim the synthetic results are from the original case study.
