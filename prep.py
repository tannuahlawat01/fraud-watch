import os
import pandas as pd

cols = ["step", "type", "amount", "nameDest", "isFraud"]
df = pd.read_csv("data.csv", usecols=cols)

df = df[df["type"].isin(["TRANSFER", "CASH_OUT"])]
df = df.sort_values("step", kind="stable")

df["is_tr"] = (df["type"] == "TRANSFER").astype(int)
df["hour"] = df["step"] % 24
# payments this account received before this one
df["rec_n"] = df.groupby("nameDest").cumcount()

# first ~80% of rows for training, the rest for testing
cut = df["step"].quantile(0.8)
feats = ["step", "amount", "is_tr", "hour", "rec_n", "isFraud"]
tr = df[df["step"] <= cut][feats]
te = df[df["step"] > cut][feats]

os.makedirs("data", exist_ok=True)
tr.to_csv("data/train.csv", index=False)
te.to_csv("data/test.csv", index=False)

for name, d in [("train", tr), ("test", te)]:
    print(name, d.shape, d["step"].min(), d["step"].max(), d["isFraud"].mean())