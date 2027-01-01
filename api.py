import json
import os
import secrets
from typing import Literal

import pandas as pd
import psycopg
import xgboost as xgb
from fastapi import FastAPI, Header, HTTPException
from psycopg.rows import dict_row
from pydantic import BaseModel, Field

app = FastAPI(title="fraud-watch-db")
DB = os.environ["DB_URL"]
KEY = os.getenv("API_KEY")  # set on the server; unset locally

m = xgb.XGBClassifier()
m.load_model("models/xgb.json")
with open("models/th.json") as f:
    LOW = json.load(f)["th"]
HIGH = 0.5927

NAMES = {
    "amount": "amount",
    "is_tr": "transaction type",
    "hour": "hour",
    "rec_n": "receiver history",
}


class Txn(BaseModel):
    step: int = Field(ge=1)
    type: Literal["TRANSFER", "CASH_OUT", "CASH_IN", "DEBIT", "PAYMENT"]
    amount: float = Field(ge=0)
    nameDest: str


def explain(row):
    # last value is the base score, so drop it
    vals = m.get_booster().predict(xgb.DMatrix(row), pred_contribs=True)[0][:-1]
    top = sorted(zip(row.columns, vals), key=lambda v: v[1], reverse=True)
    return ", ".join(f"{NAMES[k]} (+{v:.2f})" for k, v in top[:2] if v > 0)


@app.post("/score")
def score(x: Txn, x_key: str = Header("")):
    if KEY and not secrets.compare_digest(x_key.encode(), KEY.encode()):
        raise HTTPException(401, "bad key")

    if x.type not in ("TRANSFER", "CASH_OUT"):
        return {"risk": None, "level": "not_scored"}

    with psycopg.connect(DB) as con:
        n = con.execute(
            """INSERT INTO receivers (name, n) VALUES (%s, 1)
               ON CONFLICT (name) DO UPDATE SET n = receivers.n + 1
               RETURNING n - 1""",
            (x.nameDest,),
        ).fetchone()[0]

        row = pd.DataFrame([{
            "amount": x.amount,
            "is_tr": int(x.type == "TRANSFER"),
            "hour": x.step % 24,
            "rec_n": n,
        }])
        p = float(m.predict_proba(row)[0, 1])
        level = "high" if p >= HIGH else "review" if p >= LOW else "ok"
        why = explain(row) if level != "ok" else None

        con.execute(
            """INSERT INTO txns (step, type, amount, name_dest, risk, level, why)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (x.step, x.type, x.amount, x.nameDest, p, level, why),
        )

    return {"risk": round(p, 5), "level": level, "rec_n": n, "why": why}


@app.get("/alerts")
def alerts():
    with psycopg.connect(DB, row_factory=dict_row) as con:
        return con.execute(
            "SELECT * FROM txns WHERE level <> 'ok' ORDER BY id DESC LIMIT 50"
        ).fetchall()