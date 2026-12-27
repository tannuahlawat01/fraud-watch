import json
import os
from typing import Literal

import pandas as pd
import psycopg
from fastapi import FastAPI
from psycopg.rows import dict_row
from pydantic import BaseModel, Field
from xgboost import XGBClassifier

app = FastAPI(title="fraud-watch-db")
DB = os.environ["DB_URL"]

m = XGBClassifier()
m.load_model("models/xgb.json")
with open("models/th.json") as f:
    LOW = json.load(f)["th"]
HIGH = 0.5927


class Txn(BaseModel):
    step: int = Field(ge=1)
    type: Literal["TRANSFER", "CASH_OUT", "CASH_IN", "DEBIT", "PAYMENT"]
    amount: float = Field(ge=0)
    nameDest: str


@app.post("/score")
def score(x: Txn):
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

        con.execute(
            """INSERT INTO txns (step, type, amount, name_dest, risk, level)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (x.step, x.type, x.amount, x.nameDest, p, level),
        )

    return {"risk": round(p, 5), "level": level, "rec_n": n}


@app.get("/alerts")
def alerts():
    with psycopg.connect(DB, row_factory=dict_row) as con:
        return con.execute(
            "SELECT * FROM txns WHERE level <> 'ok' ORDER BY id DESC LIMIT 50"
        ).fetchall()