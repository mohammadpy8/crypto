const $=id=>document.getElementById(id), main=document.querySelector('main');
const tabs=['داشبورد','کاوش داده‌ها','آزمایشگاه KNN','مقایسه مدل‌ها','پیش‌بینی','آموزش الگوریتم‌ها','درباره پروژه'];
const fmt=(n,d=2)=>Number(n).toLocaleString('en-US',{maximumFractionDigits:d,minimumFractionDigits:d});
const usd=n=>'$'+fmt(n), pct=n=>fmt(100*n)+'%', dir=n=>n?'صعود':'نزول یا ثبات';
const card=(a,b)=>'<article><small>'+a+'</small><strong>'+b+'</strong></article>';
const cards=items=>'<div class="grid">'+items.map(pair=>card(...pair)).join('')+'</div>';
const table=(heads,rows)=>'<div class="scroll"><table><thead><tr>'+heads.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const pick=(label,id,opts)=>'<label>'+label+'<select id="'+id+'">'+opts.map(o=>'<option>'+o+'</option>').join('')+'</select></label>';
const dates=(data,id='date')=>pick('تاریخ مبنا · UTC',id,data.map(r=>r[0]).reverse());
const task=()=>pick('مسئله','task',['قیمت','جهت']);
const panel=(title,id)=>'<article><h2>'+title+'</h2><div class="plot" id="'+id+'"></div></article>';
function plot(id,data,extra={}){
  Plotly.newPlot(id,data,{height:345,margin:{t:15,r:18,l:64,b:56},font:{family:'V',color:'#455477'},colorway:['#5044cf','#ef922b','#098971','#d94564','#2690ed','#455477','#9142c1'],hovermode:'x unified',legend:{orientation:'h'},xaxis:{gridcolor:'#edf0f8'},yaxis:{gridcolor:'#edf0f8'},...extra},{responsive:true,displaylogo:false,displayModeBar:false});
}
let D;
function screen(title,controls,render){
  main.innerHTML='<h1>'+title+'</h1><div class="controls">'+controls+'</div><div id="output"></div>';
  main.onchange=render;
  render();
}
function dashboard(){
  const data=D.daily,last=data.at(-1), change=last[4]/data.at(-2)[4]-1;
  screen('بیت‌کوین به دلار آمریکا',pick('مدل قیمت','model',Object.keys(D.latest.regression))+pick('بازهٔ نمودار','span',['کل تاریخچه','۹۰ روز','یک سال']),()=>{
    const m=$('model').value, series=data.slice(-[data.length,90,365][$('span').selectedIndex]);
    $('output').innerHTML='<small>آرشیو ۳٬۰۶۵ روزه از ۲۰۱۸/۰۱/۰۱ تا ۲۰۲۶/۰۵/۲۳ · قیمت‌ها به دلار آمریکا</small>'+
    cards([['آخرین قیمت پایانی',usd(last[4])],['تغییر روزانه',(change>0?'+':'')+pct(change)],['برآورد ۲۴ مهٔ ۲۰۲۶',usd(D.latest.regression[m])],['خطای مطلق میانگین آزمون',usd(D.metrics.test_regression.find(r=>r.Model===m).MAE)]])+
    panel('قیمت پایانی','price')+panel('حجم نقدی گزارش‌شده به میلیارد دلار','volume');
    const x=series.map(r=>r[0]);
    plot('price',[{x,y:series.map(r=>r[4]),type:'scatter',mode:'lines',fill:'tozeroy',fillcolor:'#5148d414',name:'USD'}]);
    plot('volume',[{x,y:series.map(r=>r[5]/1e9),type:'bar',name:'USD bn',marker:{color:'#178d92'}}],{height:310});
  })
}
function dataset(){
  const input=(id,label,r)=>'<label>'+label+'<input type="date" id="'+id+'" min="'+D.daily[0][0]+'" max="'+D.daily.at(-1)[0]+'" value="'+r[0]+'"></label>';
  screen('کاوش داده‌های روزانه',input('start','از',D.daily.at(-90))+input('end','تا',D.daily.at(-1))+'<a href="data/processed/daily.csv" download>دریافت کل داده‌ها ↓</a>',()=>{
    const s=D.daily.filter(r=>r[0]>=$('start').value&&r[0]<=$('end').value),y=s.map(r=>r[4]);
    if(!s.length){$('output').textContent='بازهٔ تاریخ را اصلاح کنید.';return}
    $('output').innerHTML=cards([['تعداد روزها',s.length],['کمترین پایانی',usd(Math.min(...y))],['بیشترین پایانی',usd(Math.max(...y))],['میانگین',usd(y.reduce((a,b)=>a+b)/s.length)]])+panel('شمع روزانه · بدون دادهٔ گمشده','candle')+table(['Date','Open','High','Low','Close','Volume USD'],s.slice().reverse().map(r=>[r[0],...r.slice(1).map(n=>fmt(n))]))+panel('همبستگی ویژگی‌ها در آموزش','corr');
    const [x,open,high,low,close]=[0,1,2,3,4].map(i=>s.map(r=>r[i]));
    plot('candle',[{x,open,high,low,close,type:'candlestick',name:'BTC'}],{xaxis:{rangeslider:{visible:false}}});
    plot('corr',[{type:'heatmap',x:D.features,y:D.features,z:D.correlation,colorscale:'RdBu',zmin:-1,zmax:1}],{hovermode:'closest',height:460,margin:{l:95,b:85,t:12,r:12}});
  })
}
function lab(){
  screen('آزمایشگاه نزدیک‌ترین همسایگان',dates(D.validation)+pick('تعداد همسایه','k',[3,1,5,7,9,11,15,21,31])+pick('فاصله','distance',['اقلیدسی','منهتن'])+pick('وزن','weight',['یکسان','معکوس فاصله'])+pick('استانداردسازی','scale',['روشن','خام'])+task(),()=>{
    const query=D.validation.find(r=>r[0]===$('date').value),k=+$('k').value,p=$('distance').selectedIndex?1:2;
    const matches=D.train.map(row=>{
      let d=0;
      for(let j=1;j<=8;j++){
        const delta=Math.abs(row[j]-query[j])/($('scale').selectedIndex?1:D.scale[j-1]);
        d+=p===1?delta:delta*delta;
      }
      return {row,d:p===1?d:Math.sqrt(d)}
    }).sort((a,b)=>a.d-b.d).slice(0,k);
    let sum=0,price=0,vote=0,count=0;
    for(const n of matches){
      n.w=$('weight').selectedIndex?(matches[0].d===0?Number(n.d===0):1/n.d):1;
      sum+=n.w;price+=n.w*n.row[9];vote+=n.w*n.row[10];count+=n.row[10];
    }
    const cls=vote>sum/2,reg=!$('task').selectedIndex;
    $('output').innerHTML='<p>فقط روزهای آموزش در جست‌وجو شرکت می‌کنند. فاصله بر اساس هشت ویژگی است و نمودار دو ویژگی را نشان می‌دهد.</p>'+
    cards([['برآورد فردا',usd(price/sum)],['جهت مدل',dir(cls)],['رأی صعود',count+' / '+k],[reg?'خطای این روز':'نتیجهٔ این روز',reg?usd(Math.abs(price/sum-query[9])):Number(cls)===query[10]?'درست':'نادرست']])+
    '<p>قیمت واقعی فردا <bdi>'+usd(query[9])+'</bdi>، جهت واقعی '+dir(query[10])+' و سهم وزنی صعود <bdi>'+pct(vote/sum)+'</bdi> است.</p>'+
    table(['Date','Distance','Weight','Close','Tomorrow','Up'],matches.map(n=>[n.row[0],fmt(n.d,5),pct(n.w/sum),usd(n.row[1]),usd(n.row[9]),n.row[10]]))+
    panel('بازده روزانه و نوسان ۱۴ روزه','space');
    plot('space',[D.train,matches.map(n=>n.row),[query]].map((s,i)=>({x:s.map(r=>r[2]),y:s.map(r=>r[5]),text:s.map(r=>r[0]),mode:'markers',name:['آموزش','همسایه‌ها','روز انتخابی'][i],marker:{size:[5,12,17][i],opacity:i?1:.22,symbol:i===2?'star':'circle'}})),{hovermode:'closest'});
  })
}
function comparison(){
  screen('مقایسهٔ مدل‌ها',task()+pick('دوره','period',['اعتبارسنجی','آزمون نهایی']),()=>{
    const reg=!$('task').selectedIndex, period=$('period').selectedIndex?'test':'validation',key=period+'_'+(reg?'regression':'classification');
    const metrics=D.metrics[key],cols=reg?['MAE','RMSE','MSE','R2','MAPE']:['Balanced','Accuracy','F1','Precision','Recall','AUC'];
    $('output').innerHTML='<p>ترتیب مدل‌ها بر اساس اعتبارسنجی است. معیار اصلی '+(reg?'میانگین خطای مطلق به دلار است و مقدار کمتر بهتر است.':'دقت متوازن است و مقدار بیشتر بهتر است.')+'</p>'+
    table(['Model',...cols,'Fit (s)','Predict (s)'],metrics.map(r=>[r.Model,...cols.map(c=>reg?fmt(r[c],c==='R2'?4:2):pct(r[c])),fmt(r.Fit_s,4),fmt(r.Predict_s,4)]))+
    panel(reg?'میانگین خطای مطلق':'دقت متوازن','score')+(reg?panel('قیمت واقعی در برابر پیش‌بینی‌ها','actual'):'<h2>ماتریس خطا برای هر مدل</h2>'+table(['Model','TN','FP','FN','TP'],metrics.map(r=>[r.Model,r.TN,r.FP,r.FN,r.TP]))+(period==='test'?'<article><img src="results/charts/roc.png" alt="ROC"></article>':''));
    plot('score',[{type:'bar',x:metrics.map(r=>r.Model),y:metrics.map(r=>r[cols[0]]),name:cols[0]}]);
    if(reg){
      const x=D[period].map(r=>r[0]);
      plot('actual',Object.entries({...D.pred[key],Actual:D[period].map(r=>r[9])}).map(([name,y])=>({x,y,name,type:'scatter',mode:'lines'})));
    }
  })
}
function prediction(){
  const data=[...D.test,D.daily.at(-1)];
  screen('پیش‌بینی روز بعد',task()+'<span id="models"></span>'+dates(data),()=>{
    const reg=!$('task').selectedIndex,mode=reg?'regression':'classification';
    if($('models').dataset.mode!==mode){
      $('models').innerHTML=pick('مدل','model',Object.keys(D.latest[mode]));
      $('models').dataset.mode=mode;
    }
    const model=$('model').value, idx=data.findIndex(r=>r[0]===$('date').value),r=data[idx],last=idx===D.test.length;
    const value=last?D.latest[mode][model]:D.pred['test_'+mode][model][idx],close=last?r[4]:r[1],unknown='هنوز مشخص نشده';
    $('output').innerHTML=cards([['پایان امروز',usd(close)],['جهت برآوردی',dir(reg?value>close:value)],['جهت واقعی',last?unknown:dir(r[10])]])+
      (reg?cards([['قیمت برآوردی',usd(value)],['قیمت واقعی',last?unknown:usd(r[9])],['خطای مطلق',last?unknown:usd(Math.abs(r[9]-value))],['درصد خطا',last?unknown:pct(Math.abs(r[9]-value)/r[9])]]):'')+
      '<p>در حالت قیمت، جهت از مقایسه با قیمت فعلی محاسبه می‌شود. در حالت جهت از طبقه‌بند مستقل استفاده شده است. پاسخ آخرین روز در آرشیو وجود ندارد.</p>'+panel('۹۰ روز منتهی به تاریخ انتخابی','trend');
    const s=D.daily.filter(day=>day[0]<=r[0]).slice(-90);
    plot('trend',[{x:s.map(a=>a[0]),y:s.map(a=>a[4]),mode:'lines',name:'USD'}]);
  })
}
function education(){
  const diagrams=['excess','predicted','boundary','tree','importance_classification','roc'];
  main.innerHTML='<h1>آموزش الگوریتم‌ها</h1>'+D.education.split('## ').slice(1).map((text,i)=>{
    const [name,...lines]=text.trim().split('\n');
    return '<details '+(i===2?'open':'')+'><summary>'+name+'</summary><p>'+lines.join('<br>')+'</p><img alt="'+name+'" src="results/charts/'+diagrams[i]+'.png"></details>'
  }).join('')
}
function about(){
  main.innerHTML='<h1>پیش‌بینی قیمت و جهت حرکت بیت‌کوین</h1><article><h2>محمد سیف الهی · درس شناسایی الگو</h2><p>هدف پژوهش سنجش ارزش شباهت الگوهای گذشته برای پیش‌بینی روز بعد است. چهار دور اعتبارسنجی زمانی داخل آموزش و یک بازهٔ جداگانه برای انتخاب مدل در نظر گرفتیم. در آزمون ۴۵۶ روزه، ماندگاری کمترین خطای مطلق قیمت را داشت. دقت متوازن طبقه‌بند منتخب از ۵۳٫۶۰٪ به ۴۹٫۳۷٪ رسید.</p><p>آزمایشگاه همسایگی در مرورگر محاسبه می‌شود. سایر پیش‌بینی‌ها از اجرای ذخیره‌شدهٔ پایتون هستند. اطلاعات قیمت و حجم آرشیوی‌اند و این مطالعه توصیهٔ سرمایه‌گذاری نیست.</p><div class="controls"><a href="presentation/presentation.pdf">اسلایدهای ارائه ↗</a><a href="docs/report.fa.pdf">گزارش پژوهش ↗</a><a href="https://github.com/mohammadpy8/crypto">کد و نتایج در گیت‌هاب ↗</a></div></article><article><img alt="تفکیک زمانی داده‌ها" src="results/charts/timeline.png"></article>'
}
const pages=[dashboard,dataset,lab,comparison,prediction,education,about];
function navigate(){
  const index=Number(location.hash.slice(1))||0;
  const i=Object.hasOwn(pages,index)?index:0;
  document.querySelectorAll('nav button').forEach((b,j)=>b.classList.toggle('active',i===j));
  main.onchange=null;
  pages[i]();
  window.scrollTo(0,0);
}
fetch('study.json').then(r=>r.json()).then(data=>{
  D=data;
  tabs.forEach((name,i)=>{
    const b=document.createElement('button');b.textContent=name;b.onclick=()=>location.hash=i;
    document.querySelector('nav').append(b);
  });
  window.onhashchange=navigate;
  navigate();
}).catch(e=>{main.textContent='بارگذاری داده‌ها انجام نشد. صفحه را دوباره باز کنید.';console.error(e)});
