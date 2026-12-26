import pandas as pd

df = pd.read_csv("data.csv")

print(df.shape)
print(df.head())
print(df.isna().sum())

# how rare is fraud?
print(df["isFraud"].value_counts())
print(df["isFraud"].mean() * 100)

# which types contain fraud?
print(df.groupby("type")["isFraud"].agg(["count", "sum", "mean"]))

# do senders and receivers repeat? (matters for graph features)
print(df["nameOrig"].duplicated().sum())
print(df["nameDest"].duplicated().sum())