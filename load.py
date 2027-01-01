import os
import pandas as pd
import psycopg

df = pd.read_csv("data.csv", usecols=["step", "type", "nameDest"])
df = df[df["type"].isin(["TRANSFER", "CASH_OUT"]) & (df["step"] <= 354)]
cnt = df.groupby("nameDest").size()

# running this again resets both tables
sql = """
DROP TABLE IF EXISTS receivers, txns;
CREATE TABLE receivers (name TEXT PRIMARY KEY, n INT NOT NULL);
CREATE TABLE txns (
    id SERIAL PRIMARY KEY,
    step INT, type TEXT, amount NUMERIC(18,2), name_dest TEXT,
    risk REAL, level TEXT, why TEXT,
    created_at TIMESTAMPTZ DEFAULT now()
);
"""

with psycopg.connect(os.environ["DB_URL"]) as con:
    con.execute(sql)
    with con.cursor().copy("COPY receivers (name, n) FROM STDIN") as cp:
        for name, n in cnt.items():
            cp.write_row((name, n))
    print(con.execute("SELECT COUNT(*), SUM(n) FROM receivers").fetchone())
    print(len(cnt), len(df))