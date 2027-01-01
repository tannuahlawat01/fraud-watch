import os
import uuid

import pandas as pd
import psycopg
import pytest
from fastapi.testclient import TestClient

from api import app, m

c = TestClient(app)


@pytest.fixture
def name():
    x = "TEST" + uuid.uuid4().hex
    yield x
    with psycopg.connect(os.environ["DB_URL"]) as con:
        con.execute("DELETE FROM txns WHERE name_dest = %s", (x,))
        con.execute("DELETE FROM receivers WHERE name = %s", (x,))


def send(name, kind="TRANSFER", amount=5000):
    body = {"step": 400, "type": kind, "amount": amount, "nameDest": name}
    return c.post("/score", json=body)


def test_history_counts_up(name):
    assert [send(name).json()["rec_n"] for _ in range(3)] == [0, 1, 2]


@pytest.mark.parametrize("kind,is_tr", [("TRANSFER", 1), ("CASH_OUT", 0)])
def test_features(name, kind, is_tr):
    row = pd.DataFrame([{"amount": 5000, "is_tr": is_tr, "hour": 400 % 24, "rec_n": 0}])
    p = float(m.predict_proba(row)[0, 1])
    assert send(name, kind).json()["risk"] == pytest.approx(p, abs=1e-4)


def test_other_type_not_scored(name):
    assert send(name, "PAYMENT").json()["level"] == "not_scored"


def test_negative_amount_rejected(name):
    assert send(name, amount=-1).status_code == 422