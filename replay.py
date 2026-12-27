import pandas as pd
import requests
from xgboost import XGBClassifier

URL = "http://127.0.0.1:8001/score"
N = 500

cols = ["step", "type", "amount", "nameDest"]
df = pd.read_csv("data.csv", usecols=cols)
df = df[df["type"].isin(["TRANSFER", "CASH_OUT"])]
df = df.sort_values("step", kind="stable")

# offline features, same logic as prep.py
df["is_tr"] = (df["type"] == "TRANSFER").astype(int)
df["hour"] = df["step"] % 24
df["rec_n"] = df.groupby("nameDest").cumcount()
te = df[df["step"] > 354].head(N).copy()

m = XGBClassifier()
m.load_model("models/xgb.json")
te["risk"] = m.predict_proba(te[["amount", "is_tr", "hour", "rec_n"]])[:, 1]

bad = 0
with requests.Session() as s:
    for x in te.itertuples():
        body = {"step": x.step, "type": x.type,
                "amount": x.amount, "nameDest": x.nameDest}
        r = s.post(URL, json=body, timeout=30)
        r.raise_for_status()
        out = r.json()
        if out["rec_n"] != x.rec_n or abs(out["risk"] - x.risk) > 1e-4:
            bad += 1

print("sent", len(te), "mismatches", bad)