from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.svm import SVC, SVR
from sklearn.dummy import DummyClassifier
from sklearn.base import BaseEstimator, RegressorMixin


class Persistence(RegressorMixin, BaseEstimator):
    def fit(self, X, y):
        self.fitted_ = True
        return self

    def predict(self, X):
        return X.Close.to_numpy()


def candidates(task):
    reg = task == "regression"
    yield "Baseline", (
        Persistence() if reg else DummyClassifier(strategy="most_frequent")
    ), {}
    linear = (
        LinearRegression() if reg else LogisticRegression(max_iter=1000)
    )
    yield "Linear" if reg else "Logistic", make_pipeline(
        StandardScaler(), linear
    ), {}
    knn = KNeighborsRegressor() if reg else KNeighborsClassifier()
    grid = dict(
        n_neighbors=[1, 3, 5, 7, 9, 11, 15, 21, 31],
        p=[1, 2],
        weights=["uniform", "distance"],
    )
    yield "KNN", make_pipeline(StandardScaler(), knn), grid
    tree = DecisionTreeRegressor if reg else DecisionTreeClassifier
    yield "Tree", tree(random_state=42), dict(
        max_depth=[3, 8], min_samples_split=[2, 18]
    )
    forest = RandomForestRegressor if reg else RandomForestClassifier
    yield "Forest", forest(random_state=42, n_jobs=2), dict(
        n_estimators=[40, 80], max_depth=[5, 12]
    )
    svm = SVR() if reg else SVC()
    params = dict(
        C=[100, 1000] if reg else [0.1, 1],
        kernel=["linear", "rbf"],
        gamma=["scale", 0.03],
    )
    yield "SVR" if reg else "SVM", make_pipeline(
        StandardScaler(), svm
    ), params
