# fraud-watch

Transaction fraud monitoring using machine learning. **Status: data exploration.**

## Data
[PaySim](https://www.kaggle.com/datasets/ealaxi/paysim1), a synthetic mobile money dataset. Download it and save the CSV as `data.csv` in the project root.

## Findings
- 6,362,620 transactions, 8,213 fraud (0.13%), no missing values
- Fraud occurs only in TRANSFER and CASH_OUT
- Sender IDs rarely repeat; receiver IDs often do

## Modelling decisions
- Use only TRANSFER and CASH_OUT
- Exclude balance columns (leakage risk)
- Evaluate with precision, recall and PR-AUC, not accuracy

## Planned
XGBoost, FastAPI, PostgreSQL, React dashboard, SHAP explanations

## Run
```
pip install pandas
python explore.py
```