"""Build the editable Persian deck from the experiment and speaker script."""

from pathlib import Path
from textwrap import dedent
import subprocess, sys, re
from pptx import Presentation
from pptx.util import Inches as I, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.oxml.xmlchemy import OxmlElement
from PIL import Image
import pandas as pd
from pygments import lex
from pygments.lexers import PythonLexer
from pygments.token import Keyword, String, Number, Comment

out = Path("presentation")
rows = [
    line.split("|")
    for line in (out / "content.txt")
    .read_text(encoding="utf8")
    .splitlines()
]
prs = Presentation()
prs.slide_width, prs.slide_height = I(13.333), I(7.5)
navy = "172033"
violet = "5347C4"
rgb = RGBColor.from_string
notes = []


def text(
    s, x, y, w, h, size=21, rtl=True, color=navy, bold=False, code=False
):
    box = slide.shapes.add_textbox(I(x), I(y), I(w), I(h))
    f = box.text_frame
    f.word_wrap = True
    f.auto_size = None
    f.vertical_anchor = MSO_ANCHOR.MIDDLE
    f.margin_top = f.margin_bottom = f.margin_left = f.margin_right = 0
    p = f.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT if rtl else PP_ALIGN.LEFT
    p._p.get_or_add_pPr().set("rtl", "1" if rtl else "0")
    tokens = lex(s, PythonLexer()) if code else [(None, s)]
    for kind, value in tokens:
        r = p.add_run()
        r.text = value
        r.font.name = "Consolas" if code else "Tahoma"
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = rgb(
            violet
            if kind in Keyword
            else (
                "067B71"
                if kind in String
                else "BB4D29" if kind in Number else color
            )
        )
        cs = OxmlElement("a:cs")
        cs.set("typeface", "Tahoma")
        r._r.get_or_add_rPr().append(cs)
    return box


def pic(key, x, y, w, h):
    file = (
        "assets/cover.png"
        if key == "cover"
        else "results/"
        + (
            "screenshots/" + key[1:]
            if key.startswith("@")
            else "charts/" + key
        )
        + ".png"
    )
    a, b = Image.open(file).size
    scale = min(w / a, h / b)
    slide.shapes.add_picture(
        file,
        I(x + (w - a * scale) / 2),
        I(y + (h - b * scale) / 2),
        I(a * scale),
        I(b * scale),
    )


def table(data, x, y, w, h, sz=15):
    tb = slide.shapes.add_table(
        len(data), len(data[0]), I(x), I(y), I(w), I(h)
    ).table
    for i, row in enumerate(data):
        for j, s in enumerate(row):
            c = tb.cell(i, j)
            c.fill.solid()
            c.fill.fore_color.rgb = rgb(
                violet if not i else "EFEDFE" if i % 2 else "FFFFFF"
            )
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.margin_left = c.margin_right = I(0.045)
            c.text = str(s)
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            p.font.name = "Arial"
            p.font.size = Pt(sz)
            p.font.bold = not i
            p.font.color.rgb = rgb("FFFFFF" if not i else navy)


def snippet(file, start, count):
    lines = Path(file + ".py").read_text(encoding="utf8").splitlines()
    j = next(i for i, s in enumerate(lines) if s.strip().startswith(start))
    return dedent("\n".join(lines[j : j + count])).strip()


S = "src/"
D = "scripts/"
codes = {
    "scale": (S + "prediction", "check(train", 7),
    "features": (S + "features", 'x["Return"]', 7),
    "target": (S + "features", 'x["Activity"]', 5),
    "linear": (S + "models", "linear =", 6),
    "svm": (S + "models", "svm =", 9),
    "knn": (S + "knn_from_scratch", "def neighbors", 12),
    "grid": (S + "models", "knn =", 7),
    "forest": (S + "models", "tree =", 8),
    "load": (D + "download_data", "price = pd", 12),
    "split": (S + "features", "def split", 9),
    "pca": (D + "generate_results", "scaler = Standard", 4),
    "search": (D + "train_models", "search = Grid", 10),
    "score": (S + "evaluation", "def scores", 10),
    "predict": (S + "prediction", "def forecast", 3),
}
for i, (title, body, media, note) in enumerate(rows, 1):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = rgb("F8F9FF" if i % 2 else "F4F2FF")
    if i == 1:
        pic("cover", 0, 0, 7.5, 7.5)
        text(
            "پروژهٔ درس شناسایی الگو", 7.8, 0.52, 5, 0.55, 17, color=violet
        )
        text(title, 7.84, 1.22, 5, 3.8, 28, bold=True)
        text(
            "محمد سیف الهی",
            7.9,
            5.25,
            4.94,
            0.6,
            23,
            color=violet,
            bold=True,
        )
        text("دانشگاه  ………………     استاد  ………………", 7.7, 6.12, 5.15, 0.62, 16)
    else:
        text(
            str(i).zfill(2), 0.47, 6.95, 0.7, 0.32, 13, False, violet, True
        )
        text(
            "شناسایی الگو در بیت‌کوین" if i <= 37 else "پیوست فنی",
            7,
            6.91,
            5.78,
            0.37,
            12,
            color=violet,
        )
        text(
            title,
            0.55,
            0.18,
            12.2,
            1.05,
            24 if len(title) > 62 else 29,
            bold=True,
        )
        text(body, 0.6, 1.28, 12.1, 0.98, 18, color="3D4565")
        if media.startswith("#"):
            file, start, n = codes[media[1:]]
            content = snippet(file, start, n)
            if media == "#predict":
                content += "\n\n" + snippet(S + "features", "def load", 4)
            text(file + ".py", 0.8, 2.4, 11.8, 0.4, 15, False, violet)
            lines = content.splitlines()
            size = min(
                19, int(1390 / max(map(len, lines))), int(206 / len(lines))
            )
            text(content, 0.85, 2.9, 11.9, 3.9, size, False, code=True)
        elif media.startswith("="):
            for j, line in enumerate(media[1:].split("~")):
                text(line, 1, 2.5 + j, 11.4, 0.84, 25, False, violet, True)
        elif media == "refs":
            for j, line in enumerate(
                [
                    "Farmaanaa  /  global_bitcoin_price_daily     (CC BY 4.0)",
                    "Coin Metrics  /  Community Data     (CC BY-NC 4.0)",
                    "scikit-learn  /  Nearest Neighbors, TimeSeriesSplit, PCA",
                    "An Introduction to Statistical Learning     (statlearning.com)",
                ]
            ):
                text(line, 0.9, 2.5 + j, 11.6, 0.7, 20, False, violet)
        elif media == "data":
            data = pd.read_csv("data/processed/daily.csv").head(4)
            data.Volume /= 1e9
            table(
                [["Date", "Open", "High", "Low", "Close", "USD bn"]]
                + data.round(2).values.tolist(),
                0.7,
                2.75,
                11.9,
                3.35,
                17,
            )
        elif media == "example":
            table(
                [
                    ["Point", "L2", "Class", "Value"],
                    ["(1,2)", "1", "1", "10"],
                    ["(3,3)", "1.414", "0", "14"],
                    ["(2,4)", "2", "1", "12"],
                    ["(5,2)", "3", "0", "8"],
                    ["(1,6)", "4.123", "1", "15"],
                    ["(6,5)", "5", "0", "9"],
                    ["(7,6)", "6.403", "0", "7"],
                    ["(2,9)", "7", "1", "17"],
                ],
                0.55,
                2.45,
                6.2,
                4.25,
                14,
            )
            pic("neighbors", 7, 2.4, 5.65, 4.35)
        elif media in ("classification", "regression"):
            metric = "MAE" if media == "regression" else "Balanced"
            val, test = [
                pd.read_csv(
                    "results/metrics/" + s + "_" + media + ".csv",
                    index_col=0,
                )
                for s in ("validation", "test")
            ]
            fmt = ",.2f" if metric == "MAE" else ".2%"
            table(
                [["Model", "Val. " + metric, "Test " + metric]]
                + [
                    [
                        n,
                        format(val.loc[n, metric], fmt),
                        format(test.loc[n, metric], fmt),
                    ]
                    for n in val.index
                ],
                0.42,
                2.65,
                5.52,
                3.85,
                14,
            )
            pic(media, 6.1, 2.4, 6.85, 4.4)
        elif " " in media:
            l, r = media.split()
            pic(l, 0.32, 2.3, 6.2, 4.45)
            pic(r, 6.74, 2.3, 6.2, 4.45)
        else:
            pic(media, 0.45, 2.35, 12.4, 4.46)
    duration = 240 if i == 33 else 32 if i < 36 else 12 if i <= 37 else 0
    nextline = (
        "در ادامه به این موضوع می‌رسیم «" + rows[i][0] + "»."
        if i < 36
        else ""
    )
    speech = (
        (
            f"{duration} ثانیه"
            if duration
            else "پیوست اختیاری، حدود ۲۰ ثانیه"
        )
        + "\n"
        + note
        + "\n"
        + nextline
    )
    if i == 36:
        speech += "\n" + Path("docs/sources.md").read_text(encoding="utf8")
    slide.notes_slide.notes_text_frame.text = speech
    notes.append(f"## {i}. {title}\n\n{speech}")
(out / "speaker_notes.fa.md").write_text(
    "\n\n".join(notes), encoding="utf8"
)
prs.save(out / "presentation.pptx")
if "--pdf" in sys.argv:
    subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            Path("scripts/export.ps1").read_text(),
        ],
        check=True,
    )
