"""Package deliverables only. Never include the local environment."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

name = "Crypto-Pattern-Recognition-Mohammad-Seyfollahi"
files = [
    Path(f)
    for f in (
        "README.md",
        "README.fa.md",
        "requirements.txt",
        "app.py",
        "setup.bat",
        "run.bat",
        ".streamlit/config.toml",
    )
]
for folder in (
    "src",
    "scripts",
    "tests",
    "data",
    "assets",
    "models",
    "results",
    "docs",
    "notebooks",
    "presentation",
):
    files.extend(
        f
        for f in Path(folder).rglob("*")
        if f.is_file()
        and not any(
            p.startswith((".", "~", "__pycache__")) for p in f.parts
        )
        and f.suffix not in (".tmp", ".pyc", ".log")
    )
archive = Path(name + ".zip")
with ZipFile(archive, "w", compression=ZIP_DEFLATED) as z:
    for f in sorted(files):
        z.write(f, name + "/" + f.as_posix())
with ZipFile(archive) as z:
    assert z.testzip() is None
    assert len(z.namelist()) == len(set(z.namelist())) == len(files)
    print(len(files), "files", archive.stat().st_size, "bytes")
