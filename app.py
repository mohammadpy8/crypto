import base64, inspect, json
from pathlib import Path
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from sklearn.metrics import roc_curve
from src.prediction import *
from src.models import candidates
from src import knn_from_scratch as toy

st.set_page_config("بیت‌کوین | شناسایی الگو", page_icon="₿", layout="wide")
font = base64.b64encode(
    Path("assets/fonts/Vazirmatn-Regular.ttf").read_bytes()
).decode()
st.markdown(
    """<style>@font-face{font-family:Vazir;src:url(data:font/ttf;base64,"""
    + font
    + """)}
.stApp{background:#f7f9ff}
[data-testid="stMainBlockContainer"]{padding:3rem 4% 2rem;max-width:1550px}
header[data-testid="stHeader"]{background:transparent}
h1,h2,h3,p,label,button,li,[data-baseweb="select"]{font-family:Vazir,Tahoma!important;direction:rtl;text-align:right}
h1{font-size:2rem!important} h3{font-size:1.28rem!important}
[data-testid=stMetric], [data-testid=stPlotlyChart]{background:white;padding:14px;border:1px solid #e6e9f5;border-radius:18px;box-shadow:0 6px 20px #33415508}
[data-testid=stMetricValue]{direction:ltr;color:#413aaa;font-size:1.7rem;font-weight:600}
[data-testid=stSidebar] button{justify-content:flex-end;min-height:44px;border:0}
pre,code,pre span{direction:ltr;text-align:left}
</style>""",
    unsafe_allow_html=True,
)
titles = [
    "داشبورد",
    "کاوش داده‌ها",
    "آزمایشگاه KNN",
    "مقایسه مدل‌ها",
    "پیش‌بینی",
    "آموزش الگوریتم‌ها",
    "درباره پروژه",
]
if "page" not in st.session_state:
    st.session_state.page = 0
with st.sidebar:
    st.title("₿  الگوی بیت‌کوین")
    st.caption("درس شناسایی الگو")
    for i, title in enumerate(titles):
        if st.button(
            title,
            key=str(i),
            width="stretch",
            type="primary" if i == st.session_state.page else "secondary",
        ):
            st.session_state.page = i
            st.rerun()
    st.divider()
    st.write("محمد سیف الهی")
    st.caption("دادهٔ آرشیوی • صرفاً آموزشی")
page = st.session_state.page
st.title(titles[page])
if not Path("results/metrics/test_regression.csv").exists():
    st.error("نتایج آماده نیست. مراحل آموزش راهنما را اجرا کنید.")
    st.stop()
d = load()
x = engineer(d)
train, v, test = split(x)
meta = json.loads(Path("data/metadata.json").read_text())


def metrics(task="regression", period="test"):
    return pd.read_csv(f"results/metrics/{period}_{task}.csv", index_col=0)


def graph(fig, h=345):
    fig.update_layout(
        height=h,
        margin=dict(t=28, l=14, r=14, b=10),
        template="plotly_white",
        font_family="Vazir",
        hovermode="closest",
        legend=dict(orientation="h"),
        colorway=[
            "#5347db",
            "#008876",
            "#de5671",
            "#e09021",
            "#486aa9",
            "#a150cb",
            "#334155",
        ],
    )
    st.plotly_chart(fig, width="stretch", config={"displaylogo": False})


def cards(**items):
    for col, (label, value) in zip(st.columns(len(items)), items.items()):
        col.metric(label.replace("_", " "), value)


def direction(a):
    return "صعود" if a == 1 else "نزول یا ثبات"


def task_choice():
    return st.radio(
        "مسئله",
        list(targets),
        key=f"task_{page}",
        format_func=lambda t: "قیمت" if t == "regression" else "جهت",
        horizontal=True,
    )


def chart(name):
    st.image(f"results/charts/{name}.png", width="stretch")


def date_choice(f):
    return pd.Timestamp(
        st.selectbox(
            "تاریخ مبنا به وقت جهانی",
            f.index.strftime("%Y-%m-%d")[::-1].tolist(),
        )
    )


if page == 0:
    st.caption(
        f"بیت‌کوین به دلار آمریکا   /   BTC-USD   •   آرشیو از {meta['start']} تا {meta['end']}   •   {len(d):,} روز"
    )
    a, b = st.columns([1, 3])
    with a:
        model = st.selectbox("مدل قیمت", metrics().index)
    with b:
        cards(
            پایانی=f"${d.Close.iloc[-1]:,.2f}",
            تغییر=f"{x.Return.iloc[-1]:+.2%}",
            برآورد_فردا=f'${forecast(model,"regression",x.tail(1))[0]:,.2f}',
            MAE=f'${metrics().loc[model,"MAE"]:,.2f}',
        )
    st.subheader("قیمت پایانی و حجم معاملات نقدی")
    fig = px.area(d, y="Close", labels={"Close": "USD", "Date": ""})
    fig.update_traces(fillcolor="rgba(92,81,220,.10)", line_color="#564bd4")
    graph(fig, 325)
    graph(
        px.bar(d, y=d.Volume / 1e9, labels={"y": "USD bn", "Date": ""}), 190
    )
    st.caption(
        "برآورد برای روز بعد از آخرین تاریخ آرشیو است. خطا به دلار و مربوط به آزمون نهایی است."
    )
elif page == 1:
    span = st.date_input(
        "بازهٔ نمایش",
        (d.index[-90].date(), d.index[-1].date()),
        min_value=d.index[0].date(),
        max_value=d.index[-1].date(),
    )
    if len(span) != 2:
        st.stop()
    s = d.loc[str(span[0]) : str(span[1])]
    graph(
        go.Figure(
            go.Candlestick(
                x=s.index,
                open=s.Open,
                high=s.High,
                low=s.Low,
                close=s.Close,
            )
        ),
        420,
    )
    st.dataframe(s.sort_index(ascending=False), height=230, width="stretch")
    st.download_button("دریافت CSV", s.to_csv(), "BTC.csv")
    st.dataframe(s.describe().T.assign(Missing=s.isna().sum()))
    st.write("همبستگی ویژگی‌ها در آموزش")
    graph(
        px.imshow(
            train[features].corr(),
            text_auto=".2f",
            color_continuous_scale="RdBu",
            zmin=-1,
            zmax=1,
        ),
        530,
    )
    st.markdown(Path("docs/features.fa.md").read_text(encoding="utf8"))
elif page == 2:
    a, b, c, e, f = st.columns(5)
    k = a.selectbox("تعداد همسایه", [3, 1, 5, 7, 9, 11, 15, 21, 31])
    p = b.selectbox("فاصله", ["Euclidean", "Manhattan"])
    w = c.selectbox("وزن", ["uniform", "distance"])
    with e:
        task = task_choice()
    scaled = f.toggle("استانداردسازی", True)
    date = date_choice(v)
    table, price, vote, mae, ba = laboratory(
        train, v, date, k, 2 if p == "Euclidean" else 1, w, scaled
    )
    row = v.loc[date]
    cards(
        قیمت_فردا=f"${price:,.2f}",
        جهت=direction(vote),
        رأی_صعود=f"{int(table.Up.sum())} / {k}",
        اعتبارسنجی=(
            f"MAE  ${mae:,.1f}" if task == "regression" else f"BA  {ba:.2%}"
        ),
    )
    st.write(
        f'قیمت واقعی فردا {row.Tomorrow:,.2f} دلار، جهت واقعی {direction(row.Up)} و مجموع وزن صعود {table.loc[table.Up==1,"Weight"].sum():.1%} است.'
    )
    left, right = st.columns([1, 1.2])
    with left:
        fig = px.scatter(train, x="Return", y="Volatility", opacity=0.19)
        fig.add_scatter(
            x=table.Return,
            y=table.Volatility,
            mode="markers",
            name="KNN",
            text=table.index.astype(str),
            marker=dict(size=12, color="#e65f36"),
        )
        fig.add_scatter(
            x=[row.Return],
            y=[row.Volatility],
            mode="markers",
            name="Query",
            marker=dict(symbol="star", size=19, color="#142046"),
        )
        graph(fig, 365)
    with right:
        st.subheader("نزدیک‌ترین روزهای آموزش")
        st.dataframe(
            table.reset_index()
            .assign(Date=table.index.strftime("%Y-%m-%d"))
            .iloc[:, :5]
            .round(4),
            height=300,
            width="stretch",
            hide_index=True,
        )
    st.caption(
        "فاصله با هشت ویژگی محاسبه می‌شود. نمودار فقط بازده و نوسان را نمایش می‌دهد. معیار روی کل اعتبارسنجی است."
    )
elif page == 3:
    task = task_choice()
    period = st.radio(
        "دوره",
        ["validation", "test"],
        format_func=lambda s: (
            "اعتبارسنجی" if s == "validation" else "آزمون نهایی"
        ),
        horizontal=True,
    )
    m = metrics(task, period)
    keys = st.multiselect(
        "مدل‌ها به ترتیب رتبهٔ اعتبارسنجی", m.index, default=list(m.index)
    )
    if not keys:
        st.stop()
    reg = task == "regression"
    st.dataframe(
        m.loc[keys].drop(columns="Params", errors="ignore").round(5),
        width="stretch",
    )
    graph(
        px.bar(
            m.loc[keys],
            y="MAE" if reg else "Balanced",
            color=m.loc[keys].index,
        ),
        260,
    )
    frames = {
        n: pd.read_csv(
            f"results/predictions/{period}_{task}_{n}.csv",
            index_col=0,
            parse_dates=True,
        )
        for n in keys
    }
    if reg:
        series = pd.DataFrame(
            {
                "Actual": frames[keys[0]].actual,
                **{n: f.pred for n, f in frames.items()},
            }
        )
        graph(px.line(series))
    else:
        a, b = st.columns(2)
        with a:
            n = st.selectbox("ماتریس خطا", keys)
            graph(
                px.imshow(
                    m.loc[n, ["TN", "FP", "FN", "TP"]]
                    .to_numpy(float)
                    .reshape(2, 2),
                    text_auto=True,
                    labels=dict(x="Predicted", y="Actual"),
                    color_continuous_scale="Purples",
                )
            )
        with b:
            fig = go.Figure()
            for n, f in frames.items():
                a1, b1, _ = roc_curve(f.actual, f.score)
                fig.add_scatter(x=a1, y=b1, name=n, mode="lines")
            graph(fig.update_layout(xaxis_title="FPR", yaxis_title="TPR"))
elif page == 4:
    task = task_choice()
    model = st.selectbox("الگوریتم", metrics(task).index)
    date = date_choice(pd.concat([test, x.tail(1)]))
    row = x.loc[date]
    reg = task == "regression"
    pred = forecast(model, task, x.loc[[date]])[0]
    unknown = "هنوز مشخص نشده"
    movement = direction(pred > row.Close if reg else pred)
    st.write(
        "جهت در حالت قیمت از مقایسهٔ برآورد با قیمت امروز به دست می‌آید. حالت جهت از طبقه‌بند مستقل استفاده می‌کند."
    )
    cards(
        امروز=f"${row.Close:,.2f}",
        جهت_مدل=movement,
        جهت_واقعی=unknown if pd.isna(row.Up) else direction(row.Up),
    )
    if reg:
        err = abs(pred - row.Tomorrow)
        cards(
            برآورد=f"${pred:,.2f}",
            واقعی=unknown if pd.isna(err) else f"${row.Tomorrow:,.2f}",
            خطا=unknown if pd.isna(err) else f"${err:,.2f}",
            درصد_خطا=unknown if pd.isna(err) else f"{err/row.Tomorrow:.2%}",
        )
    graph(px.line(d.loc[:date].tail(90), y="Close"))
elif page == 5:
    for name in ["Baseline", "Linear", "KNN", "Tree", "Forest", "SVM"]:
        with st.expander(name, expanded=name == "KNN"):
            st.markdown(
                Path("docs/algorithms.fa.md")
                .read_text(encoding="utf8")
                .split("## " + name + "\n")[1]
                .split("##")[0]
            )
            chart(
                dict(
                    Baseline="excess",
                    Linear="predicted",
                    KNN="boundary",
                    Tree="tree",
                    Forest="importance_classification",
                    SVM="roc",
                )[name]
            )
            st.code(
                inspect.getsource(
                    toy.predict if name == "KNN" else candidates
                )
            )
    st.markdown(Path("docs/formulas.fa.md").read_text(encoding="utf8"))
else:
    st.write("محمد سیف الهی، درس شناسایی الگو")
    st.write(
        "هدف، پیش‌بینی قیمت و جهت روز بعد با هشت ویژگی تاریخی است. اعتبارسنجی زمانی چهارمرحله‌ای و آزمون جداگانه با پایتون، سایکیت‌لرن، پلاتلی و استریم‌لیت اجرا شده‌اند."
    )
    st.write(
        "تغییر رفتار بازار و غیبت اخبار، تعمیم را محدود می‌کنند. این آزمایش آموزشی توصیهٔ سرمایه‌گذاری نیست."
    )
    st.markdown(Path("docs/sources.md").read_text(encoding="utf8"))
