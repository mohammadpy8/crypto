"""Regenerate all plots from frozen predictions and training samples."""

from pathlib import Path
import sys, joblib

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_curve
from sklearn.tree import plot_tree
from sklearn.neighbors import KNeighborsClassifier
from src.features import *
from src import knn_from_scratch as toy

blue, purple, green, red = "#3165DB", "#7145CB", "#008876", "#CD445B"
sns.set_theme(
    style="whitegrid",
    palette=[blue, purple, green, red, "#e39823", "#334155", "#99AABB"],
)
plt.rcParams.update(
    {
        "axes.spines.top": False,
        "axes.spines.right": False,
        "grid.alpha": 0.35,
        "figure.figsize": (10, 4.6),
    }
)


def save(name):
    plt.tight_layout()
    plt.savefig(
        "results/charts/" + name + ".png", dpi=215, bbox_inches="tight"
    )
    plt.close()


d = load()
x = engineer(d)
tr, v, t = split(x)
tr.describe().T.to_csv("results/metrics/summary.csv")
for name, s in [
    ("history", d.Close),
    ("volume", d.Volume / 1e9),
    ("volatility", tr.Volatility * 100),
]:
    plt.plot(s, lw=1.35)
    plt.ylabel(
        dict(
            history="BTC / USD",
            volume="Reported spot volume (USD billions)",
            volatility="14-day volatility (%) · train",
        )[name]
    )
    save(name)
for name, s in [("returns", tr.Return * 100), ("prices", tr.Close)]:
    plt.hist(s, bins=55, color=blue)
    plt.xlabel("Daily return (%)" if name == "returns" else "Close (USD)")
    plt.ylabel("Training days")
    save(name)
d.Close.groupby(d.index.year).mean().plot.bar(
    rot=0, ylabel="Mean close (USD)"
)
save("years")
p = d.tail(80)
colors = np.where(p.Close >= p.Open, green, red)
plt.vlines(p.index, p.Low, p.High, color=colors)
plt.bar(p.index, p.Close - p.Open, bottom=p.Open, color=colors)
plt.xticks(rotation=20)
plt.ylabel("BTC / USD")
save("candles")
d.Close.tail(365).plot(color="#94a3b8", label="Close")
for w in (7, 30):
    d.Close.rolling(w).mean().tail(365).plot(label=f"SMA {w}")
plt.legend()
plt.ylabel("USD")
save("means")
plt.figure(figsize=(9, 6))
sns.heatmap(
    tr[features].corr(),
    cmap="vlag",
    center=0,
    annot=True,
    fmt=".2f",
    vmin=-1,
    vmax=1,
)
save("corr")
for j, (a, b) in enumerate(
    folds(tr)
    + [(np.arange(len(tr)), np.arange(len(tr) + 1, len(tr) + 1 + len(v)))]
):
    plt.barh(j, len(a), color=blue, label="Train" if j == 0 else "")
    plt.barh(
        j,
        len(b),
        left=b[0],
        color=purple,
        label="Validation" if j == 0 else "",
    )
plt.barh(4, len(t), left=len(x) - 1 - len(t), color=green, label="Test")
plt.yticks(range(5), ["CV 1", "CV 2", "CV 3", "CV 4", "Final split"])
plt.gca().invert_yaxis()
plt.xlabel("Day index (one day purged at boundaries)")
plt.legend()
save("timeline")
toy.verify()
for name, ks in [
    ("neighbors", [3]),
    ("boundary", [1, 3, 5]),
    ("scaling", [3, 3]),
]:
    fig, axes = plt.subplots(
        1, len(ks), figsize=(4.8 * len(ks), 4.3), squeeze=False
    )
    for j, k in enumerate(ks):
        ax = axes[0, j]
        a, b = np.meshgrid(np.linspace(0, 8, 180), np.linspace(0, 10, 180))
        factor = [100, 1] if name == "scaling" and j == 0 else [1, 1]
        clf = KNeighborsClassifier(k).fit(toy.X * factor, toy.y)
        if name != "neighbors":
            y = clf.predict(np.c_[a.ravel(), b.ravel()] * factor).reshape(
                a.shape
            )
            ax.contourf(
                a,
                b,
                y,
                levels=[-0.5, 0.5, 1.5],
                colors=[red, blue],
                alpha=0.14,
            )
        ids = clf.kneighbors([toy.q * factor], return_distance=False)[0]
        for i in ids:
            ax.plot(*np.vstack([toy.q, toy.X[i]]).T, ls="--", color=purple)
        ax.scatter(*toy.X.T, c=np.where(toy.y, blue, red), s=95, zorder=3)
        ax.scatter(*toy.q, c="#f59e0b", marker="*", s=270, zorder=4)
        ax.set_title(
            f"Synthetic   K = {k}"
            + ("   x100 on X" if factor[0] > 1 else "")
        )
        ax.set(xlim=(0, 8), ylim=(0, 10))
    save(name)
scaler = StandardScaler().fit(tr[features])
pca = PCA(2).fit(scaler.transform(tr[features]))
for label, frame in [("train", tr), ("validation", v), ("test", t)]:
    xy = pca.transform(scaler.transform(frame[features]))
    for i, c in enumerate([red, blue]):
        plt.scatter(
            *xy[frame.Up == i].T,
            s=13,
            alpha=0.45,
            c=c,
            label=["Down / flat", "Up"][i],
        )
    plt.xlabel(f"PC1 ({pca.explained_variance_ratio_[0]:.1%})")
    plt.ylabel(f"PC2 ({pca.explained_variance_ratio_[1]:.1%})")
    plt.legend()
    save("pca_" + label)
plt.figure(figsize=(13, 5))
plot_tree(
    joblib.load("models/classification/validation_Tree.joblib"),
    feature_names=features,
    max_depth=2,
    filled=True,
    fontsize=10,
    impurity=False,
)
save("tree")
for task in targets:
    reg = task == "regression"
    metric = "MAE" if reg else "Balanced"
    root = Path("results/metrics")
    m = pd.read_csv(root / f"test_{task}.csv", index_col=0)
    val = pd.read_csv(root / f"validation_{task}.csv", index_col=0)
    chart = pd.DataFrame(
        {"Validation": val[metric], "Test": m[metric]}
    ).loc[val.index]
    chart.plot.bar(rot=0, ylabel=metric)
    if not reg:
        plt.axhline(0.5, ls=":", color=red)
    save(task)
    imp = pd.read_csv(root / f"importance_{task}.csv", index_col=0).iloc[
        :, 0
    ]
    imp.sort_values().plot.barh(
        xlabel=f"Validation loss in performance ({metric})"
    )
    save("importance_" + task)
    cv = pd.read_csv(root / f"cv_{task}_KNN.csv")
    cv.columns = [c.split("__")[-1] for c in cv.columns]
    for metric2 in (["MAE"] if reg else ["Accuracy", "F1", "Balanced"]):
        for (p, w), g in cv.groupby(["p", "weights"]):
            plt.plot(
                g.n_neighbors,
                g["mean_test_" + metric2] * (-1 if reg else 1),
                ".-",
                label=("L1" if p == 1 else "L2") + " " + w,
            )
        plt.legend(fontsize=9)
        plt.xlabel("K")
        plt.ylabel("Expanding CV " + metric2)
        save("k_" + metric2)
    for period in ["train", "test"]:
        plt.plot(
            cv.groupby("n_neighbors")[
                "mean_" + period + "_" + metric
            ].mean()
            * (-1 if reg else 1),
            ".-",
            label="Fit" if period == "train" else "CV validation",
        )
    plt.legend()
    plt.xlabel("K (averaged over distances and weights)")
    plt.ylabel(metric)
    save("fit_" + task)
    preds = {
        n: pd.read_csv(
            f"results/predictions/test_{task}_{n}.csv",
            index_col=0,
            parse_dates=True,
        )
        for n in m.index
    }
    if reg:
        for count, name in [(len(t), "predicted"), (30, "zoom")]:
            plt.figure(figsize=(12, 5))
            for n, f in preds.items():
                plt.plot(f.pred.tail(count), label=n, alpha=0.8)
            plt.plot(
                t.Tomorrow.tail(count), color="black", label="Actual", lw=1
            )
            plt.legend(ncol=4, fontsize=9)
            plt.ylabel("Next close (USD)")
            plt.xlabel("Forecast origin")
            plt.xticks(rotation=15)
            save(name)
        (m.MAE - m.loc["Baseline", "MAE"]).plot.bar(
            rot=0, ylabel="Excess test MAE vs persistence (USD)"
        )
        save("excess")
        errors = pd.DataFrame(
            {n: f.actual - f.pred for n, f in preds.items()}
        )
        errors.plot(lw=1, ylabel="Actual minus forecast (USD)")
        save("errors")
        errors.hist(bins=28, figsize=(12, 6), layout=(2, 3))
        save("residuals")
    else:
        fig, axes = plt.subplots(2, 3, figsize=(11, 6))
        for ax, (n, row) in zip(axes.flat, m.iterrows()):
            sns.heatmap(
                row[["TN", "FP", "FN", "TP"]].values.reshape(2, 2),
                annot=True,
                fmt=".0f",
                cmap="Purples",
                cbar=False,
                ax=ax,
            )
            ax.set(title=n, xlabel="Predicted", ylabel="Actual")
        save("confusion")
        for n, f in preds.items():
            a, b, _ = roc_curve(f.actual, f.score)
            plt.plot(a, b, label=f'{n}  {m.loc[n,"AUC"]:.3f}')
        plt.legend()
        plt.xlabel("False positive rate")
        plt.ylabel("True positive rate")
        save("roc")
