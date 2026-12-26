import json
import numpy as np
import pandas as pd
from xgboost import XGBClassifier

df = pd.read_csv("data/train.csv")
te = pd.read_csv("data/test.csv")
va = df[df["step"] > df["step"].quantile(0.8)]

feats = ["amount", "is_tr", "hour", "rec_n"]
m = XGBClassifier()
m.load_model("models/xgb.json")

grid = np.logspace(-4, -0.01, 200)
FEE = 1000  # main assumption, fixed before seeing test results


def check(d, prob, th, fee):
    flag = prob >= th
    fraud = d["isFraud"] == 1
    missed = d.loc[fraud & ~flag, "amount"].sum()
    false = (flag & ~fraud).sum()
    return {
        "cost": missed + fee * false,
        "alerts": int(flag.sum()),
        "recall": (flag & fraud).sum() / fraud.sum(),
        "precision": (flag & fraud).sum() / max(flag.sum(), 1),
    }


pv = m.predict_proba(va[feats])[:, 1]
for fee in [100, 1000, 10000, 100000]:
    th = min(grid, key=lambda x: check(va, pv, x, fee)["cost"])
    print("fee", fee, "th", round(float(th), 5), check(va, pv, th, fee))

best = float(min(grid, key=lambda x: check(va, pv, x, FEE)["cost"]))
pt = m.predict_proba(te[feats])[:, 1]
print("TEST", best, check(te, pt, best, FEE))

with open("models/th.json", "w") as f:
    json.dump({"th": best, "fee": FEE}, f)