"""Synthetic teaching example only. Stable distance order, lower class on tie."""

import numpy as np
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor

X = np.array(
    [[1, 2], [3, 3], [2, 4], [5, 2], [1, 6], [6, 5], [7, 6], [2, 9]]
)
q = np.array([2, 2])
y = np.array([1, 0, 1, 0, 1, 0, 0, 1])
z = np.array([10, 14, 12, 8, 15, 9, 7, 17])


def neighbors(points, query, k, p=2):
    if not 1 <= k <= len(points) or p < 1:
        raise ValueError("Invalid k or p")
    distance = (abs(points - query) ** p).sum(axis=1) ** (1 / p)
    ids = np.argsort(distance, kind="stable")[:k]
    return ids, distance[ids]


def predict(points, query, labels, values, k):
    ids, d = neighbors(points, query, k)
    vote = np.bincount(labels[ids]).argmax()
    return vote, values[ids].mean()


def verify():
    for k in (1, 3, 5):
        a, b = predict(X, q, y, z, k)
        assert a == KNeighborsClassifier(k).fit(X, y).predict([q])[0]
        assert np.isclose(
            b, KNeighborsRegressor(k).fit(X, z).predict([q])[0]
        )
    return predict(X, q, y, z, 3)
