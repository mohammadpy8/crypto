from pathlib import Path
import nbformat as nb
from nbclient import NotebookClient

book = nb.v4.new_notebook()


def part(title, body, code=None):
    book.cells.append(
        nb.v4.new_markdown_cell(
            f'<div dir="rtl">\n\n## {title}\n\n{body}\n\n</div>'
        )
    )
    if code:
        book.cells.append(nb.v4.new_code_cell(code))


def read(name):
    return Path("docs/" + name).read_text(encoding="utf8")


part(
    "۱. شناسایی الگو در بیت‌کوین",
    "محمد سیف الهی، درس شناسایی الگو. از تاریخچهٔ روزانه می‌پرسیم آیا روزهای مشابه نتیجهٔ مشابه دارند؟",
)
part(
    "۲. تعریف مسئله",
    "در پایان روز، یک عدد برای قیمت فردا و یک برچسب مستقل برای افزایش قیمت می‌خواهیم. تغییر صفر برچسب صفر دارد.",
)
part(
    "۳. کتابخانه‌ها",
    "از پوشهٔ اصلی یا نوت‌بوک اجرا کنید. کد آموزش و برنامه مشترک است.",
    """import os,sys,inspect,json
from pathlib import Path
if Path.cwd().name=='notebooks': os.chdir('..')
sys.path.insert(0,str(Path.cwd()))
from IPython.display import display,Image
from src.prediction import *
from src.models import candidates
from src.evaluation import scores
from src import knn_from_scratch as toy
from scripts.download_data import clean
from scripts.train_models import run
from sklearn.decomposition import PCA
def show(name): display(Image('results/charts/'+name+'.png',width=850))
def results(task,period='test'): return pd.read_csv(f'results/metrics/{period}_{task}.csv',index_col=0)
""",
)
part(
    "۴. خواندن داده",
    "نسخه‌های ثابت دو منبع و تاریخ دریافت را کنترل می‌کنیم.",
    """d=load()
print(json.loads(Path('data/metadata.json').read_text()))
display(d.head(),d.dtypes)""",
)
part(
    "۵. شناخت داده",
    "این مرور کل تاریخچه صرفاً توصیفی است. رشد مقیاس قیمت در سال‌های پایانی، تعمیم میانگین‌های قدیمی را دشوار می‌کند.",
    """display(d.describe())
for chart in ['history','volume','years','candles','means']:show(chart)""",
)
part(
    "۶. پاک‌سازی",
    "پاک‌سازی را از فایل‌های خام تکرار می‌کنیم. پر کردن رو به عقب ممنوع است.",
    """raw,meta=clean()
pd.testing.assert_frame_equal(raw,d)
print(meta['duplicate'],meta['missing'],meta['missing_dates'])""",
)
part(
    "۷. استخراج ویژگی",
    read("features.fa.md"),
    """x=engineer(d)
print(inspect.getsource(engineer))
display(x[features].tail())""",
)
part(
    "۸. ساخت هدف",
    "آخرین سطر را فقط برای استنتاج نگه می‌داریم. آخرین قیمت معلوم، هدف روز قبل است.",
    """assert x.iloc[-1][['Up','Tomorrow']].isna().all()
display(x[['Close','Tomorrow','Up']].tail())""",
)
part(
    "۹. جداسازی زمانی",
    "درهم‌ریزی به مدل امکان یادگیری از روزهای آینده می‌دهد. هر مرز یک روز فاصله دارد. بازده و بدنه در آموزش تقریباً تکراری‌اند. چگالی بازده‌ها پیرامون صفر بیشتر است و نوسان دوره‌هایی از افزایش شدید دارد.",
    """a,b,c=split(x)
for s in (a,b,c):print(len(s),s.index.min(),s.index.max())
display(a.describe().T)
for chart in ['timeline','corr','returns','prices','volatility']:show(chart)""",
)
part(
    "۱۰. مقیاس",
    "پارامترهای تبدیل فقط از آموزش می‌آیند. مثال مصنوعی نشان می‌دهد اگر یک محور صد برابر شود ترتیب همسایه‌ها ممکن است عوض شود.",
    """scale=StandardScaler().fit(a[features])
print(scale.transform(b[features])[:2])
show('scaling')""",
)
part(
    "۱۱. ریاضیات همسایگی",
    read("algorithms.fa.md").split("## KNN")[1].split("## Tree")[0],
    """print(toy.neighbors(toy.X,toy.q,8))
show('neighbors')
show('boundary')""",
)
part(
    "۱۲. پیاده‌سازی از صفر",
    "ترتیب پایدار و انتخاب کلاس کوچک‌تر هنگام تساوی. در مرزهای انتخاب‌شده تساوی فاصله نداریم.",
    """print(inspect.getsource(toy.neighbors),inspect.getsource(toy.predict))
print(toy.verify())""",
)
part(
    "۱۳. طبقه‌بندی",
    "سه همسایهٔ آخرین تاریخ اعتبارسنجی را بررسی می‌کنیم.",
    """table,price,vote,mae,ba=laboratory(a,b,b.index[-1])
display(table)
print(vote,ba)""",
)
part(
    "۱۴. رگرسیون",
    "همان تاریخ با ۱۵ همسایه، میانگین متفاوتی دارد.",
    """print(price,mae,b.Tomorrow.iloc[-1])
print(laboratory(a,b,b.index[-1],15)[1:3])""",
)
part(
    "۱۵. الگوریتم‌های دیگر",
    "درخت آستانه می‌سازد و جنگل چند درخت را ترکیب می‌کند. مدل خطی و بردار پشتیبان دو راه دیگر برای ساخت تابع تصمیم هستند.",
    """print(inspect.getsource(candidates))
show('tree')""",
)
part(
    "۱۶. تنظیم پارامتر",
    "شبکهٔ کامل با چهار دور رو به گسترش اجرا شده است. برای آموزش مجدد گزینه را فعال کنید. در حالت معمول خروجی ذخیره‌شده را می‌خوانیم.",
    """retrain=False
if retrain: run()
print([(len(i),len(j)) for i,j in folds(a)])
for task in targets: display(results(task,'validation')[['CV','Params']])
for chart in ['k_MAE','k_F1','k_Accuracy','k_Balanced','fit_classification']:show(chart)""",
)
part(
    "۱۷. کاهش بعد",
    "دو محور عمود بر هم، بیشترین واریانس ممکن را نگه می‌دارند. اختلاط رنگ‌ها در تصویر دوبعدی، جدایی در هشت بعد را رد نمی‌کند.",
    """pca=PCA(2).fit(scale.transform(a[features]))
print(pca.explained_variance_ratio_)
for sample in (b,c):print(pca.transform(scale.transform(sample[features])).shape)
show('pca_train')""",
)
part(
    "۱۸. ارزیابی",
    read("formulas.fa.md"),
    """for task in targets:
    for name in results(task).index:
        f=pd.read_csv(f'results/predictions/test_{task}_{name}.csv')
        values=scores(f,task)
        np.testing.assert_allclose(list(values.values()),results(task).loc[name,list(values)].astype(float))
show('confusion')
show('roc')""",
)
part(
    "۱۹. مقایسه",
    "ترتیب ردیف‌ها تابع اعتبارسنجی است. اعداد آزمون صرفاً برای گزارش نهایی‌اند.",
    """for task in targets:
    display(results(task,'validation'),results(task))
    show(task)
show('zoom')""",
)
part(
    "۲۰. پیش‌بینی انتهای آرشیو",
    "از مدل ثابت آزمون استفاده می‌کنیم. پاسخ فردای آخرین روز در آرشیو وجود ندارد.",
    """for task in targets:
    name=results(task,'validation').index[0]
    print(x.index[-1],task,name,forecast(name,task,x.tail(1)))""",
)
part(
    "۲۱. بحث",
    "رگرسیون همسایگی در قیمت‌های خارج از محدودهٔ آموزش محدود است. سطح قیمت در دو روز متوالی نزدیک است و همین موضوع ضریب تعیین پایه را بالا می‌برد.",
    """show('errors')
show('excess')
show('importance_classification')""",
)
part(
    "۲۲. نتیجه",
    "ماندگاری کمترین خطای مطلق را داشت. دقت متوازن طبقه‌بند منتخب از ۵۳٫۶۰ به ۴۹٫۳۷ درصد رسید. شواهدی برای مزیت پایدار نداریم. پروژه توصیهٔ سرمایه‌گذاری نیست.",
)
part("۲۳. مراجع", read("sources.md"))
NotebookClient(book, timeout=300, kernel_name="python3").execute()
nb.write(book, "notebooks/crypto_pattern_recognition.ipynb")
