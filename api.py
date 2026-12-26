import json
from threading import Lock
from typing import Literal

import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field
from xgboost import XGBClassifier

app = FastAPI(title="fraud-watch")

m = XGBClassifier()
m.load_model("models/xgb.json")
with open("models/th.json") as f:
    LOW = json.load(f)["th"]
HIGH = 0.5927

seen = {}  # receiver -> past payments (temporary, until PostgreSQL)
lock = Lock()


class Txn(BaseModel):
    step: int = Field(ge=1)
    type: Literal["TRANSFER", "CASH_OUT", "CASH_IN", "DEBIT", "PAYMENT"]
    amount: float = Field(ge=0)
    nameDest: str


@app.post("/score")
def score(x: Txn):
    if x.type not in ("TRANSFER", "CASH_OUT"):
        return {"risk": None, "level": "not_scored"}

    with lock:
        n = seen.get(x.nameDest, 0)
        seen[x.nameDest] = n + 1

    row = pd.DataFrame([{
        "amount": x.amount,
        "is_tr": int(x.type == "TRANSFER"),
        "hour": x.step % 24,
        "rec_n": n,
    }])
    p = float(m.predict_proba(row)[0, 1])

    level = "high" if p >= HIGH else "review" if p >= LOW else "ok"
    return {"risk": round(p, 5), "level": level, "rec_n": n}