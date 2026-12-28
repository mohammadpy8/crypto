import unittest, json
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
from src.features import (
    engineer,
    targets,
    features,
    load,
    split,
    folds,
    check,
)
from src.prediction import laboratory
from src.evaluation import scores
from src.knn_from_scratch import verify
from scripts.download_data import clean


class Project(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = load()
        cls.x = engineer(cls.d)
        cls.a, cls.b, cls.c = split(cls.x)

    def test_quality(self):
        raw, meta = clean()
        pd.testing.assert_frame_equal(raw, self.d)
        assert meta["rows"] == 3065
        assert (
            self.d.index.is_monotonic_increasing and self.d.index.is_unique
        )
        assert not self.d.isna().any().any()

    def test_features(self):
        assert not set(targets.values()).intersection(features)
        assert self.x.iloc[-1][list(targets.values())].isna().all()
        assert self.x.Tomorrow.isna().sum() == 1
        np.testing.assert_allclose(
            self.x.Tomorrow.iloc[:-1], self.x.Close.iloc[1:]
        )
        np.testing.assert_array_equal(
            self.x.Up.iloc[:-1], np.diff(self.x.Close) > 0
        )
        for end in [90, 1000, 2500]:
            old = engineer(self.d.iloc[:end])
            pd.testing.assert_frame_equal(
                old[features], self.x.loc[old.index, features]
            )

    def test_folds(self):
        check(self.a, self.b)
        check(self.b, self.c)
        assert len(folds(self.a)) == 4
        assert list(map(len, (self.a, self.b, self.c))) == [2123, 454, 456]

    def test_neighbors(self):
        assert verify() == (1, 12)
        for k in [3, 15]:
            for p in (1, 2):
                for weight in ("uniform", "distance"):
                    for scaled in [True, False]:
                        date = self.b.index[0]
                        f, price, vote, *_ = laboratory(
                            self.a, self.b, date, k, p, weight, scaled
                        )
                        assert (
                            len(f) == k
                            and f.index.max() + pd.Timedelta(days=1) < date
                        )
                        assert f.Distance.is_monotonic_increasing
                        assert np.isclose(price, f.Weight @ f.Tomorrow)
                        assert vote == int(f.Weight @ f.Up > 0.5)

    def test_saved(self):
        for task, target in targets.items():
            for period, data in [("validation", self.b), ("test", self.c)]:
                base = Path("results/metrics") / f"{period}_{task}"
                metrics = pd.read_csv(base.with_suffix(".csv"), index_col=0)
                assert len(metrics) == 6
                for n, row in metrics.iterrows():
                    key = f"{period}_{task}_{n}"
                    m = joblib.load(f"models/{task}/{period}_{n}.joblib")
                    f = pd.read_csv(
                        f"results/predictions/{key}.csv",
                        index_col=0,
                        parse_dates=True,
                    )
                    assert f.index.equals(data.index)
                    np.testing.assert_allclose(f.actual, data[target])
                    np.testing.assert_allclose(
                        m.predict(data[features]), f.pred
                    )
                    if hasattr(m, "steps"):
                        ref = (
                            self.a
                            if period == "validation"
                            else self.x[
                                self.x.index
                                < self.c.index.min() - pd.Timedelta(days=1)
                            ]
                        )
                        np.testing.assert_allclose(
                            m.steps[0][1].mean_, ref[features].mean()
                        )
                    if task == "classification":
                        expected = (
                            m.decision_function(data[features])
                            if hasattr(m, "decision_function")
                            else m.predict_proba(data[features])[:, 1]
                        )
                        np.testing.assert_allclose(
                            expected, f.score, atol=1e-10
                        )
                    for key, value in scores(f, task).items():
                        self.assertAlmostEqual(row[key], value, delta=1e-6)

    def test_outputs(self):
        from pptx import Presentation
        import pymupdf as pdf
        from PIL import Image

        deck = Presentation("presentation/presentation.pptx")
        assert (
            len(deck.slides)
            == len(pdf.open("presentation/presentation.pdf"))
            == 47
        )
        assert len(pdf.open("docs/report.fa.pdf")) == 16
        for s in deck.slides:
            assert s.notes_slide.notes_text_frame.text
            for obj in s.shapes:
                assert (
                    obj.left >= 0
                    and obj.top >= 0
                    and obj.left + obj.width <= deck.slide_width + 10
                    and obj.top + obj.height <= deck.slide_height + 10
                )
        for number, task, col, fmt in [
            (26, "regression", "MAE", ",.2f"),
            (28, "classification", "Balanced", ".2%"),
        ]:
            t = next(
                s.table
                for s in deck.slides[number - 1].shapes
                if s.has_table
            )
            for j, period in enumerate(("validation", "test"), 1):
                m = pd.read_csv(
                    f"results/metrics/{period}_{task}.csv", index_col=0
                )
                for i, n in enumerate(m.index, 1):
                    assert t.cell(i, 0).text == n and t.cell(
                        i, j
                    ).text == format(m.loc[n, col], fmt)
        for folder, count in [("charts", 34), ("screenshots", 15)]:
            files = list(Path("results", folder).glob("*.png"))
            assert len(files) >= count
            for f in files:
                with Image.open(f) as im:
                    im.verify()
        nb = json.loads(
            Path("notebooks/crypto_pattern_recognition.ipynb").read_text(
                encoding="utf8"
            )
        )
        for cell in nb["cells"]:
            if cell["cell_type"] == "code":
                assert cell["execution_count"] and not any(
                    o["output_type"] == "error" for o in cell["outputs"]
                )
