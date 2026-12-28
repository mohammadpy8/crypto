from src.features import *
import joblib
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import balanced_accuracy_score, mean_absolute_error


def forecast(model, task, sample):
    estimator = joblib.load(f"models/{task}/test_{model}.joblib")
    return estimator.predict(sample[features])


def laboratory(
    train, valid, date, k=3, p=2, weights="uniform", scaled=True
):
    check(train, valid)
    a, b = train[features], valid[features]
    if scaled:
        scaler = StandardScaler().fit(a)
        a, b = scaler.transform(a), scaler.transform(b)
    else:
        a, b = a.to_numpy(), b.to_numpy()
    c = KNeighborsClassifier(k, p=p, weights=weights).fit(a, train.Up)
    r = KNeighborsRegressor(k, p=p, weights=weights).fit(a, train.Tomorrow)
    votes, prices = c.predict(b), r.predict(b)
    j = valid.index.get_loc(date)
    dist, idx = c.kneighbors(b[[j]])
    table = train.iloc[idx[0]][
        ["Close", "Tomorrow", "Up", "Return", "Volatility"]
    ].copy()
    table.insert(0, "Distance", dist[0])
    table["Weight"] = 1.0
    if weights == "distance":
        table["Weight"] = (
            (table.Distance == 0).astype(float)
            if 0 in dist
            else 1 / table.Distance
        )
    table.Weight /= table.Weight.sum()
    return (
        table,
        prices[j],
        votes[j],
        mean_absolute_error(valid.Tomorrow, prices),
        balanced_accuracy_score(valid.Up, votes),
    )
