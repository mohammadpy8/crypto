"""All timestamps are UTC session starts. One row per calendar day."""

import pandas as pd
import numpy as np
from sklearn.model_selection import TimeSeriesSplit

features = [
    "Close",
    "Return",
    "Week",
    "Trend",
    "Volatility",
    "Range",
    "Body",
    "Activity",
]
targets = {"regression": "Tomorrow", "classification": "Up"}


def engineer(d):
    x = d.copy()
    c = x.Close
    x["Return"] = c.pct_change()
    x["Week"] = c.pct_change(7)
    x["Trend"] = c / c.rolling(30).mean() - 1
    x["Volatility"] = x.Return.rolling(14).std()
    x["Range"] = (x.High - x.Low) / c
    x["Body"] = (c - x.Open) / x.Open
    x["Activity"] = np.log1p(x.Volume).diff()
    x["Tomorrow"] = c.shift(-1)
    x["Up"] = (x.Tomorrow > c).astype(float)
    x.loc[x.Tomorrow.isna(), "Up"] = np.nan
    return x.dropna(subset=features)


def split(x):
    labeled = x.dropna(subset=list(targets.values()))
    a, b = int(0.70 * len(labeled)), int(0.85 * len(labeled))
    train = labeled.iloc[: a - 1]
    valid = labeled.iloc[a : b - 1]
    test = labeled.iloc[b:]
    check(train, valid)
    check(valid, test)
    return train, valid, test


def check(a, b):
    assert a.index.max() + pd.Timedelta(days=1) < b.index.min()


def folds(train):
    cv = list(TimeSeriesSplit(n_splits=4, gap=1).split(train))
    for i, j in cv:
        check(train.iloc[i], train.iloc[j])
    return cv


def load():
    return pd.read_csv(
        "data/processed/daily.csv", index_col="Date", parse_dates=True
    )
