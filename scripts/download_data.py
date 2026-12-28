"""Pinned public snapshots. Run from repository root."""

import sys, json, subprocess
from pathlib import Path
import pandas as pd
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.features import engineer

sources = {
    "bitcoin.parquet": "https://huggingface.co/datasets/Farmaanaa/global_bitcoin_price_daily/resolve/bc3ba721e4690b4abbeeb765af595f72741093d8/bitcoin.parquet",
    "btc.csv": "https://raw.githubusercontent.com/coinmetrics/data/f1a36afb962731c387bb03982758ab0103063da5/csv/btc.csv",
}
raw = Path("data/raw")


def clean():
    price = pd.read_parquet(raw / "bitcoin.parquet").rename(
        columns={"date_greg": "Date"}
    )
    price = price.drop(columns="period").rename(columns=str.title)
    volume = pd.read_csv(
        raw / "btc.csv", usecols=["time", "volume_reported_spot_usd_1d"]
    )
    volume.columns = ["Date", "Volume"]
    duplicate = [int(f.Date.duplicated().sum()) for f in (price, volume)]
    for f in (price, volume):
        f.drop_duplicates("Date", inplace=True)
        f.set_index("Date", inplace=True)
        f.index = pd.to_datetime(f.index)
    end = min(
        price.index.max(),
        volume.Volume.last_valid_index(),
        pd.Timestamp.now("UTC").tz_localize(None).normalize()
        - pd.Timedelta(days=1),
    )
    d = price.join(volume, how="outer").sort_index().loc["2018-01-01":end]
    missing = pd.date_range("2018-01-01", end).difference(d.index)
    assert not len(missing) and np.isfinite(d).all().all(), d.isna().sum()
    assert (d.Volume >= 0).all() and (d.Low > 0).all()
    assert (d.High >= d[["Open", "Close"]].max(axis=1)).all()
    assert (d.Low <= d[["Open", "Close"]].min(axis=1)).all()
    return d, dict(
        sources=sources,
        raw_rows=[len(price), len(volume)],
        duplicate=duplicate,
        missing_dates=list(missing),
        missing=d.isna().sum().to_dict(),
        rows=len(d),
        start=str(d.index.min().date()),
        end=str(end.date()),
        convention="UTC daily, reported spot USD",
    )


if __name__ == "__main__":
    if "--offline" not in sys.argv:
        for name, url in sources.items():
            dest = raw / name
            subprocess.run(
                [
                    "curl",
                    "-fLsS",
                    "--retry",
                    "3",
                    url,
                    "-o",
                    str(dest) + ".part",
                ],
                check=True,
            )
            Path(str(dest) + ".part").replace(dest)
    d, meta = clean()
    file = Path("data/metadata.json")
    meta["download_utc"] = (
        json.loads(file.read_text())["download_utc"]
        if file.exists() and "--offline" in sys.argv
        else str(pd.Timestamp.now("UTC").date())
    )
    file.write_text(json.dumps(meta, indent=2))
    d.to_csv("data/processed/daily.csv")
    x = engineer(d)
    x.iloc[:-1].to_csv("data/processed/labeled.csv")
    x.tail(1).to_csv("data/processed/latest.csv")
    print(meta)
