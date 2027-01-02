# fraud-watch

Scores mobile money transactions for fraud risk and explains each alert.

**Live dashboard:** https://fraud-watch-sigma.vercel.app
The free API server sleeps when idle, so the first load may be slow.

![Alerts dashboard](docs/dashboard.png.png)

**Stack:** XGBoost, FastAPI, PostgreSQL (Neon), React, Render, Vercel

`Transaction → FastAPI → XGBoost → PostgreSQL → React dashboard`

## Data
[PaySim](https://www.kaggle.com/datasets/ealaxi/paysim1) (synthetic). Only TRANSFER and CASH_OUT are modelled, and balance columns are excluded to avoid leakage.

## Results (time-based split)
| Model | PR-AUC |
|---|---|
| Logistic regression | 0.12 |
| XGBoost | 0.54 |

| Alert rule | Precision | Recall |
|---|---|---|
| High (score ≥ 0.59) | 95% | 29% |
| All alerts (cost-based threshold) | 14% | 81% |

A replay of 500 test transactions gave 0 mismatches with offline scores. The live demo shows hand-picked alerts, not a representative sample.

## Run locally
Save the CSV as `data.csv` and create a PostgreSQL database named `fraud`. In PowerShell:

```
pip install -r requirements.txt
python prep.py
python train.py
python threshold.py
$env:DB_URL="postgresql://postgres@localhost:5432/fraud"
$env:PGPASSWORD=Read-Host "Postgres password"
python load.py
uvicorn api:app --port 8001
```

In a second window: `cd web`, `npm install`, `npm run dev`.

Tests (with both variables set): `python -m pytest -v`

## Limitations
- Synthetic data, so results may not carry over to real transactions
- Low-tier alerts are mostly false alarms
- One shared API key, a public alerts endpoint, no rate limiting or connection pooling