import sys, platform, json, joblib, sklearn
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from sklearn.model_selection import GridSearchCV
from sklearn.base import clone
from sklearn.inspection import permutation_importance
from threadpoolctl import threadpool_limits
from src.features import *
from src.models import candidates
from src.evaluation import scores

out = Path("results/metrics")


def evaluate(model, name, task, period, train, sample):
    target = targets[task]
    start = perf_counter()
    model.fit(train[features], train[target])
    mid = perf_counter()
    pred = model.predict(sample[features])
    end = perf_counter()
    f = pd.DataFrame(
        dict(actual=sample[target], pred=pred, Close=sample.Close)
    )
    if task == "classification":
        f["score"] = (
            model.decision_function(sample[features])
            if hasattr(model, "decision_function")
            else model.predict_proba(sample[features])[:, 1]
        )
    f.to_csv(f"results/predictions/{period}_{task}_{name}.csv")
    joblib.dump(model, f"models/{task}/{period}_{name}.joblib", compress=3)
    return dict(
        Model=name,
        Fit_s=mid - start,
        Predict_s=end - mid,
        **scores(f, task),
    )


def run():
    x = engineer(load())
    train, val, test = split(x)
    dev = x.loc[x.index < test.index.min() - pd.Timedelta(days=1)]
    check(dev, test)
    for task, target in targets.items():
        Path("models", task).mkdir(exist_ok=True)
        reg = task == "regression"
        primary = "MAE" if reg else "Balanced"
        scoring = (
            {"MAE": "neg_mean_absolute_error"}
            if reg
            else {
                "Balanced": "balanced_accuracy",
                "Accuracy": "accuracy",
                "F1": "f1",
            }
        )
        selected = {}
        rows = []
        for name, est, params in candidates(task):
            print(task, name, flush=True)
            prefix = (
                est.steps[-1][0] + "__" if hasattr(est, "steps") else ""
            )
            grid = {prefix + k: v for k, v in params.items()}
            search = GridSearchCV(
                est,
                grid,
                cv=folds(train),
                scoring=scoring,
                refit=primary,
                return_train_score=True,
                error_score="raise",
            )
            search.fit(train[features], train[target])
            model = search.best_estimator_
            selected[name] = clone(model)
            pd.DataFrame(search.cv_results_).to_csv(
                out / f"cv_{task}_{name}.csv", index=False
            )
            row = evaluate(model, name, task, "validation", train, val)
            row.update(
                CV=abs(search.best_score_) if reg else search.best_score_,
                Params=str(
                    {
                        k.removeprefix(prefix): v
                        for k, v in search.best_params_.items()
                    }
                ),
            )
            rows.append(row)
            if name == "Forest":
                imp = permutation_importance(
                    model,
                    val[features],
                    val[target],
                    n_repeats=5,
                    random_state=42,
                    scoring=scoring[primary],
                )
                pd.Series(imp.importances_mean, index=features).to_csv(
                    out / f"importance_{task}.csv"
                )
        v = pd.DataFrame(rows).sort_values(
            primary, ascending=reg, kind="stable"
        )
        print(v[["Model", primary]], flush=True)
        t = pd.DataFrame(
            [
                evaluate(selected[n], n, task, "test", dev, test)
                for n in v.Model
            ]
        )
        for period, df in [("validation", v), ("test", t)]:
            file = out / f"{period}_{task}"
            df.to_csv(file.with_suffix(".csv"), index=False)
            df.to_json(
                file.with_suffix(".json"),
                orient="records",
                indent=2,
                double_precision=14,
            )
    (out / "environment.json").write_text(
        json.dumps(
            dict(
                system=platform.platform(),
                cpu=platform.processor(),
                python=platform.python_version(),
                sklearn=sklearn.__version__,
            )
        )
    )


if __name__ == "__main__":
    with threadpool_limits(1):
        run()
