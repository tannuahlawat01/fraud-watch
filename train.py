import os
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_recall_curve, precision_score, recall_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

df = pd.read_csv("data/train.csv")
te = pd.read_csv("data/test.csv")

# last part of train becomes validation
cut = df["step"].quantile(0.8)
tr = df[df["step"] <= cut]
va = df[df["step"] > cut]

feats = ["amount", "is_tr", "hour", "rec_n"]

models = {
    "logreg": make_pipeline(
        StandardScaler(),
        LogisticRegression(class_weight="balanced", max_iter=1000),
    ),
    "xgb": XGBClassifier(n_estimators=200, max_depth=5, learning_rate=0.1),
}

for name, m in models.items():
    m.fit(tr[feats], tr["isFraud"])

    # threshold with best F1 on validation
    p, r, t = precision_recall_curve(va["isFraud"], m.predict_proba(va[feats])[:, 1])
    f1 = 2 * p * r / (p + r + 1e-9)
    th = t[f1[:-1].argmax()]

    prob = m.predict_proba(te[feats])[:, 1]
    pred = prob >= th
    print(name)
    print("  pr-auc   ", average_precision_score(te["isFraud"], prob))
    print("  precision", precision_score(te["isFraud"], pred, zero_division=0))
    print("  recall   ", recall_score(te["isFraud"], pred))
    print("  threshold", th)

os.makedirs("models", exist_ok=True)
models["xgb"].save_model("models/xgb.json")