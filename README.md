# fraud-watch
![Alerts dashboard](docs/dashboard.png.png)
Scores mobile money transactions for fraud risk and lists alerts on a dashboard.

**Stack:** XGBoost, FastAPI, PostgreSQL, React

`Transaction → FastAPI → XGBoost → PostgreSQL → React dashboard`

## Data
[PaySim](https://www.kaggle.com/datasets/ealaxi/paysim1) (synthetic). Save the CSV as `data.csv` in the project root. Only TRANSFER and CASH_OUT are modelled, and balance columns are excluded to avoid leakage.

## Results (time-based split)
| Model | PR-AUC |
|---|---|
| Logistic regression | 0.12 |
| XGBoost | 0.54 |

| Alert rule | Precision | Recall |
|---|---|---|
| High (score ≥ 0.59) | 95% | 29% |
| All alerts (cost-based threshold) | 14% | 81% |

A replay of 500 test transactions through the API gave 0 mismatches with offline scores.

## Run
Create a PostgreSQL database named `fraud`, then in PowerShell:

```
pip install pandas scikit-learn xgboost fastapi uvicorn "psycopg[binary]" requests
python prep.py
python train.py
python threshold.py
$env:DB_URL="postgresql://postgres@localhost:5432/fraud"
$env:PGPASSWORD=Read-Host "Postgres password"
python load.py
uvicorn api:app --port 8001
```

Dashboard, in a second window:

```
cd web
npm install
npm run dev
```

Replay test, in a third window: set both variables, run `python load.py` (this resets the tables), then `python replay.py`.

## Limitations
- Synthetic data, so results may not carry over to real transactions
- Low-tier alerts are mostly false alarms
- No authentication, connection pooling or deployment yet