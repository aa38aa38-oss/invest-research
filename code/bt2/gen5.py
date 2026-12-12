import sys,math
B='/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/'
sys.path.insert(0,B+'bt2')
from lib import *
FAC=pickle.load(open(B+'bt2/fac.pkl','rb'));NH=FAC['NH'];ACC=FAC['ACC'];Y3=FAC['Y3']
OUT=B+'w2new/project/slides/'
NAVY,GOLD,GOLDD,TEAL,RED,SOFT,LINE='#13233A','#E0AE52','#8A5A10','#276C67','#A8322B','#4A5568','#CFC6B2'
FONT="font-family=\"'Noto Sans TC','Microsoft JhengHei',Arial,sans-serif\""
def T_(x,y,s,size=26,fill=SOFT,anchor='start',weight=400):
    return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {FONT}>{s}</text>'
def poly(pts,stroke,w=4):
    return f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" fill="none" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round"/>'
def write(id,html): open(OUT+id+'.html','w').write(html)
j=codes.index('3017'); t_=lambda y,m: ym.index((y,m))
pa=lambda y,m: PA[t_(y,m),j]; pu=lambda y,m: PU[t_(y,m),j]
def ret(a,b): ta,tb=t_(*a),t_(*b); return (PA[tb,j]/PA[ta,j]-1)*100,(I[tb]/I[ta]-1)*100
r1,i1=ret((2023,9),(2024,6)); r2,i2=ret((2024,8),(2026,6)); r3,i3=ret((2026,8),(2026,10)); r4,i4=ret((2026,11),(2026,12))
# revenue (千元 -> 億)
def revm(y,m): return REV[t_(*( (y,m+1) if m<12 else (y+1,1))),j]/1e5
rv24=sum(revm(2024,m) for m in range(1,13)); rv25=sum(revm(2025,m) for m in range(1,13))
rv26=sum(revm(2026,m) for m in range(1,12)); rv25p=sum(revm(2025,m) for m in range(1,12))
eps=lambda y: sum(QE[qi,j] for qi,(yy,k) in enumerate(qkeys) if yy==y)
e24,e25,e26q=eps(2024),eps(2025),eps(2026)
tl=T-1; C26,N27=C[tl,j],N[tl,j]; px=PU[tl,j]
pe26,pe27=px/C26,px/N27; g=(N27/C26-1)*100; peg=pe27/g
gm=lambda y,k: GM[qkeys.index((y,k)),j]
print(r1,i1,r2,i2,r3,i3,r4,i4,rv24,rv25,rv26,rv25p,e24,e25,e26q,C26,N27,pe26,pe27,g,peg,gm(2024,3),gm(2026,3))
f0=lambda v:f'{v:,.0f}'; sg=lambda v,d=0:('+' if v>=0 else '−')+f'{abs(v):,.{d}f}'
SRC_P='月底收盤價（最後一點為 2026/12/07）'

write('d-mtk',f'''<section id="d-mtk" class="dark" data-transition="fade">
<div class="chap">
<p class="no">06</p>
<h2>完整範例：奇鋐</h2>
<p class="lead">同一檔股票，用右側、左側、質化、估值各看一次。<br>重點是方法，不是奇鋐好不好。</p>
</div>
<aside>章節頁（約 20 秒）。用奇鋐把今天的架構完整走一遍：先認識公司，再看右側條件怎麼抓到 2024～2026 年的大段行情、也會有小賠；左側護欄在每次大跌時怎麼判斷；最後看質化和估值。案例僅供教學，不構成買賣建議。</aside>
</section>
''')

write('m-intro',f'''<section id="m-intro">
<p class="eye">奇鋐 ｜ 公司介紹</p>
<h2>奇鋐 3017：做散熱的電子零組件廠，AI 伺服器是主要動能</h2>
<div class="row">
<div class="card in" style="--i:0;flex:0.8"><p class="tag">產業與業務</p><p class="txt">電子零組件的散熱產業，位在產業鏈中游：把散熱零件、模組和機殼賣給伺服器、筆電的組裝廠和品牌。伺服器應用占營收 66%（2026 上半年，去年同期 48%）。</p></div>
<div style="flex:1.4">
<table>
<tr><th style="width:34%">產品（2026Q2）</th><th style="width:14%;text-align:right">占比</th><th style="width:52%">未來成長動能</th></tr>
<tr><td>散熱（氣冷模組、風扇、水冷冷板與分歧管）</td><td style="text-align:right">62%</td><td>AI 晶片功耗變高，散熱從氣冷轉水冷</td></tr>
<tr><td>機殼（伺服器機殼、機構件）</td><td style="text-align:right">21%</td><td>AI 伺服器出貨；上半年機殼營收年增 134%</td></tr>
<tr><td>系統組裝</td><td style="text-align:right">9%</td><td>跟著伺服器客戶的專案</td></tr>
<tr><td>轉軸（筆電、手機）</td><td style="text-align:right">8%</td><td>消費性電子需求</td></tr>
</table>
</div>
</div>
<div class="key"><p class="txt"><span class="b">營收：</span>2024 年 {f0(rv24)} 億 → 2025 年 {f0(rv25)} 億（{sg((rv25/rv24-1)*100)}%）；2026 年 1～11 月 {f0(rv26)} 億，比去年同期 {sg((rv26/rv25p-1)*100)}%。</p></div>
<p class="src">營收：公開資訊觀測站月營收。產品占比：元大投顧報告（2026/09/02，2026Q2）；伺服器占比、機殼年增：公司 2026/08/12 法說會。公司不單獨公布水冷占比。教學舉例，非買賣建議。</p>
<aside>約 2 分鐘。研究一檔股票，第一步先弄清楚它做什麼，這也是提示詞 1 一開始要 AI 回答的部分。奇鋐是散熱廠，產品從傳統的熱導管、均熱片、風扇，到 AI 伺服器用的水冷零件。AI 晶片功耗愈來愈高，氣冷不夠用，水冷的用量和單價都比較高，這是過去兩年營收倍增的主因。注意：公司不單獨公布水冷占比，因為一個水冷專案會同時包含冷板、分歧管、快接頭，甚至機殼和風扇；可以改看伺服器應用的占比，從去年上半年 48% 升到 66%。</aside>
</section>
''')

write('m-story',f'''<section id="m-story">
<p class="eye">奇鋐 ｜ 故事</p>
<h2>2024～2026：股價和 EPS 一起漲</h2>
<div class="row">
<div class="card in" style="--i:0"><p class="tag">股價</p><p class="big">{sg((px/pu(2024,8)-1)*100)}%</p><p class="txt">{f0(pu(2024,8))} 元（2024/08）→ {f0(px)} 元（2026/12/07）</p></div>
<div class="card in" style="--i:1"><p class="tag">EPS</p><p class="big">{sg((e25/e24-1)*100)}%</p><p class="txt">2024 年 {e24:.2f} 元 → 2025 年 {e25:.2f} 元；2026 年預估 {C26:.2f} 元（前三季 {e26q:.2f}）</p></div>
<div class="card hl in" style="--i:2"><p class="tag">營收</p><p class="big">{sg((rv25/rv24-1)*100)}%</p><p class="txt">2024 年 {f0(rv24)} 億 → 2025 年 {f0(rv25)} 億；2026 年 1～11 月 {sg((rv26/rv25p-1)*100)}%</p></div>
</div>
<div class="key"><p class="txt"><span class="b">跟聯發科不同：</span>奇鋐的營收、預估、股價幾乎一起變好，三個燈同時亮。這是右側條件最擅長抓的行情。</p></div>
<p class="src">股價為月底收盤（未還原）；EPS 為四季財報加總，2026 年預估為分析師共識中位數（和估值章節同一來源）；營收為公開資訊觀測站月營收。教學舉例，非買賣建議。</p>
<aside>約 2 分鐘。先看結果：2024 年 8 月到現在，奇鋐股價漲了 3 倍多，但這次不是只有故事，營收一年翻倍，EPS 從 21 元到 49 元，今年預估再翻倍。數字和股價一起走，右側的三個條件就會亮。接下來看條件實際怎麼進出。</aside>
</section>
''')

# chart
ts=[t for t in range(T) if ym[t]>=(2023,1)]
W,H=1664,470; L,R,TOP,BOT=110,1450,20,400
lo,hi=math.log(100),math.log(5000)
X=lambda k:L+(R-L)*k/(len(ts)-1); Y=lambda v:BOT-(BOT-TOP)*(math.log(v)-lo)/(hi-lo)
K=lambda y,m:ts.index(t_(y,m))
b=[]
for v in (100,300,1000,3000):
    b.append(f'<line x1="{L}" y1="{Y(v):.0f}" x2="{R}" y2="{Y(v):.0f}" stroke="{LINE}" stroke-width="2"/>')
    b.append(T_(L-14,Y(v)+9,f'{v:,}',26,SOFT,'end'))
for k,t in enumerate(ts):
    if ym[t][1]==1: b.append(T_(X(k),BOT+40,str(ym[t][0]),26,SOFT,'middle'))
def band(a,c,col,op):
    x1,x2=X(K(*a)),X(K(*c)); b.append(f'<rect x="{x1:.0f}" y="{TOP}" width="{x2-x1:.0f}" height="{BOT-TOP}" fill="{col}" opacity="{op}"/>'); return (x1+x2)/2
m1=band((2023,9),(2024,6),TEAL,.13); m2=band((2024,8),(2026,6),TEAL,.13)
band((2026,8),(2026,10),RED,.12); band((2026,11),(2026,12),RED,.12)
b.append(f'<line x1="{L}" y1="{BOT}" x2="{R}" y2="{BOT}" stroke="{NAVY}" stroke-width="3"/>')
b.append(poly([(X(k),Y(PA[t,j])) for k,t in enumerate(ts)],NAVY,5))
def dot(y,m,col,txt,dy,anchor='middle',dx=0):
    t=t_(y,m); x,yy=X(ts.index(t)),Y(PA[t,j])
    b.append(f'<circle cx="{x:.0f}" cy="{yy:.0f}" r="11" fill="{col}" stroke="#fff" stroke-width="3"/>')
    b.append(T_(x+dx,yy+dy,txt,28,col,anchor,700))
dot(2023,9,TEAL,f'買 {f0(pa(2023,9))}',48)
dot(2024,6,TEAL,f'賣 {f0(pa(2024,6))}',-24,'end',-6)
dot(2024,8,TEAL,f'買 {f0(pa(2024,8))}',50,'start',8)
dot(2026,6,TEAL,f'賣 {f0(pa(2026,6))}',80,'end',-10)
b.append(T_(m1,TOP+40,f'{sg(r1)}%',30,TEAL,'middle',700))
b.append(T_(m2,TOP+40,f'{sg(r2)}%',30,TEAL,'middle',700))
b.append(T_(R,BOT-24,'兩次小賠',28,RED,'end',700))
mc=f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">{"".join(b)}</svg>'
write('m-chart',f'''<section id="m-chart">
<p class="eye">奇鋐 ｜ 走勢圖</p>
<h2>條件抓到兩大段，2026 下半年兩次小賠</h2>
{mc}
<div class="row" style="margin-top:12px">
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:28px"><span class="b" style="color:{TEAL}">兩大段：</span>{sg(r1)}%（同期大盤 {sg(i1)}%）、{sg(r2)}%（同期大盤 {sg(i2)}%）。</p></div>
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:28px"><span class="b" style="color:{RED}">兩次小賠：</span>{sg(r3,1)}%、{sg(r4,1)}%（第二次還在持有）。</p></div>
</div>
<p class="src">月底還原收盤價，對數刻度，最後一點為 2026/12/07。進場＝三個條件同時成立；出場＝營收連 2 月減速，或預估比 6 個月前下修超過 10%。大盤含息。</p>
<aside>約 1 分鐘。先看全貌，後兩頁看細節。綠色是兩次成功的交易：2023 年 9 月到 2024 年 6 月，以及 2024 年 8 月到 2026 年 6 月，第二段漲了 3 倍多，同期大盤約翻倍。紅色是 2026 年下半年兩次進場都小賠。右側就是這樣：抓到大段、接受小賠。</aside>
</section>
''')

def row(cells,hl=False):
    al=['','right','center','right','right','right','right']
    out=''.join(f'<td style="text-align:{a}">{"<b>"+c+"</b>" if hl else c}</td>' if a else f'<td>{"<b>"+c+"</b>" if hl else c}</td>' for c,a in zip(cells,al))
    return f'<tr{" style=\"background:#F3E6C8\"" if hl else ""}>{out}</tr>'
def sig(y,m,note,hl=False,label=None):
    t=t_(y,m)
    return row([label or f'{y}/{m:02d}',f0(PA[t,j]),'是' if NH[t,j]==1 else '否',sg(R6[t,j]*100,1)+'%',sg(P6[t,j]*100)+'%',sg(ACC[t,j]*100,1),note],hl)
HEAD='<tr><th style="width:12%">月份</th><th style="width:11%;text-align:right">還原股價</th><th style="width:13%;text-align:center">營收 2 年新高</th><th style="width:12%;text-align:right">預估上修</th><th style="width:13%;text-align:right">股價 vs 6 月前</th><th style="width:11%;text-align:right">營收加速</th><th style="width:28%;text-align:right">結果</th></tr>'
write('m-right1',f'''<section id="m-right1">
<p class="eye">奇鋐 ｜ 右側（一）</p>
<h2>2024/08～2026/06：條件抓到 {sg(r2)}%</h2>
<table>
{HEAD}
{sig(2024,7,'不符：營收未新高')}
{sig(2024,8,'三個都符合：買進',True)}
{sig(2025,3,'股價跌，營收加速：續抱')}
{sig(2026,5,'營收減速第 1 個月')}
{sig(2026,6,'連 2 月減速：賣出',True)}
</table>
<div class="row" style="margin-top:20px">
<div class="key" style="flex:1;margin-top:0"><p class="txt"><span class="b">這一段：</span>{f0(pa(2024,8))} → {f0(pa(2026,6))} 元，<b>{sg(r2)}%</b>；同期含息大盤 {sg(i2)}%。</p></div>
<div class="key" style="flex:1;margin-top:0"><p class="txt"><span class="b">之後：</span>2026/09 漲到 {f0(pa(2026,9))}，2026/12/07 跌到 {f0(px)}。</p></div>
</div>
<p class="src">月底還原收盤價。營收加速＝近 3 月營收年增率 − 近 12 月年增率（百分點），＜ 0 為減速。賣出規則第 3 週詳細說明。</p>
<aside>約 2 分鐘。2024 年 7 月預估和股價都符合，但營收還沒創新高；8 月三個條件同時成立，買進。2025 年 3 月股價比 6 個月前跌了兩成多，但營收在加速，賣出條件沒有出現，所以續抱，之後股價大漲。2026 年 5、6 月營收連續兩個月減速，在 6 月底出場。出場後股價還漲到 3,435，現在回到 2,570：條件不會賣在最高點，但能抓到大段，也避開了後面的回檔。</aside>
</section>
''')
write('m-right2',f'''<section id="m-right2">
<p class="eye">奇鋐 ｜ 右側（二）</p>
<h2>2026 下半年：營收在減速時進場，兩次小賠</h2>
<table>
{HEAD}
{sig(2026,8,'三個都符合：買進')}
{sig(2026,9,'減速第 1 個月')}
{sig(2026,10,f'連 2 月減速：賣出（{sg(r3,1)}%）',True)}
{sig(2026,11,'又符合：買進')}
{sig(2026,12,f'持有中（{sg(r4,1)}%）',True,'2026/12/07')}
</table>
<div class="key"><p class="txt"><span class="b">條件的缺點：</span>三個條件都看「創新高、有上修、有上漲」，沒有看營收是不是還在加速。進場時已經在減速，很快就碰到賣出條件。兩次小賠，是抓到前面 {sg(r2)}% 的成本。</p></div>
<p class="src">月底還原收盤價；2026/12/07 用 11 月營收。若 12 月營收仍減速，就是連 2 月減速，要賣出。教學舉例，非買賣建議。</p>
<aside>約 2 分鐘。同一檔股票，條件也會出錯。2026 年 8 月三個條件又成立，但營收加速已經是負的，也就是成長在變慢。進場後兩個月就碰到賣出條件，小賠約一成。11 月又成立再買，到 12 月初又跌了一成五。右側交易一定會有這種小賠，重點是賣出規則讓虧損不會變大，用小賠換大段。</aside>
</section>
''')
def lrow(y,m,res,hl=False,label=None):
    t=t_(y,m); a,bb=Y3[t,j]*100,R6[t,j]*100
    g='通過' if a>=0 and bb>=0 else ('不通過' if a<0 and bb<0 else '警示')
    h=min(12,T-1-t); ex=((PA[t+h,j]/PA[t,j])-(I[t+h]/I[t]))*100
    out=res if res else f'{sg(ex,1)}'
    cls='' if res else (' class="pos"' if ex>=0 else ' class="neg"')
    w=lambda s:'<b>'+s+'</b>' if hl else s
    return f'<tr{" style=\"background:#F3E6C8\"" if hl else ""}><td>{w(label or f"{y}/{m:02d}")}</td><td style="text-align:right">{w(sg(a,1)+"%")}</td><td style="text-align:right">{w(sg(bb,1)+"%")}</td><td style="text-align:center">{w(g)}</td><td style="text-align:right"{cls}>{w(out)}</td></tr>'
write('m-left',f'''<section id="m-left">
<p class="eye">奇鋐 ｜ 左側</p>
<h2>把奇鋐當核心持股：每次大跌，護欄都沒擋掉機會</h2>
<table>
<tr><th style="width:16%">跌 20% 時</th><th style="width:20%;text-align:right">近 3 月營收年增</th><th style="width:20%;text-align:right">EPS 預估 vs 6 月前</th><th style="width:16%;text-align:center">護欄</th><th style="width:28%;text-align:right">之後 12 個月贏大盤</th></tr>
{lrow(2020,2,None)}
{lrow(2022,6,None)}
{lrow(2024,8,None)}
{lrow(2026,12,'現在，結果未知',True,'2026/12/07')}
</table>
<div class="key"><p class="txt"><span class="b">讀法：</span>前三次都沒有「不通過」，之後 12 個月都贏大盤；兩次「警示」是只有一項變差，可以少量加碼。現在又跌 25%、護欄通過，正是左側要靠質化做決定的時刻。</p></div>
<p class="src">第一次從 12 個月高點跌 20% 的月份（月底還原收盤）。護欄依提示詞 5：兩項都沒壞＝通過、一項壞＝警示、兩項都壞＝不通過。超額＝12 個月報酬 − 含息大盤，百分點。</p>
<aside>約 3 分鐘。如果把奇鋐當核心持股，每次從高點跌 20% 都檢查護欄。2020 年 2 月疫情，營收還在成長，但預估下修，是警示；2022 年 6 月營收小幅衰退、預估還在上修，也是警示；2024 年 8 月兩項都好，通過。三次之後一年都大幅贏大盤。現在股價從 9 月高點跌了 25%，營收和預估都還沒壞，護欄通過。但營收已經在減速，下一頁用質化把要追蹤的里程碑寫下來。</aside>
</section>
''')
write('m-qual',f'''<section id="m-qual">
<p class="eye">奇鋐 ｜ 質化</p>
<h2>質化的重點：把故事拆成可以檢查的里程碑</h2>
<div class="row">
<div class="card in" style="--i:0"><p class="tag">第 1 題：成長原因</p><p class="txt">AI 晶片功耗變高，散熱從氣冷轉水冷，用量和單價都提高。屬於結構性成長，但跟雲端業者的 AI 資本支出連動，也有景氣成分。</p></div>
<div class="card in" style="--i:1"><p class="tag">里程碑</p><p class="txt">伺服器營收占比是否續升（上半年 66.1%，去年同期 48.4%）；毛利率能否守住 30%（{gm(2024,3):.1f}% → {gm(2026,3):.1f}%）；營收減速何時結束。</p></div>
</div>
<div class="row" style="margin-top:24px">
<div class="card hl in" style="--i:2"><p class="tag">第 5 題：看好的理由</p><p class="txt">水冷滲透率持續提高，毛利率維持 30% 以上，2027 年 EPS 預估維持上修。</p></div>
<div class="card hl in" style="--i:3"><p class="tag">第 5 題：理由消失的數字</p><p class="txt">月營收年增率連 2 月轉負；毛利率連 2 季下滑；2027 年 EPS 預估比 6 個月前下修。</p></div>
</div>
<p class="src">毛利率為公司季報（2024Q3、2026Q3）；伺服器占比為公司 2026/08/12 法說會。公司不單獨公布水冷占比。理由消失的數字是教學示範，請依自己的研究調整。</p>
<aside>約 2 分鐘。質化不是聽故事，而是把故事拆成可以檢查的里程碑。奇鋐的故事是水冷：要看伺服器營收占比有沒有繼續提高（公司不單獨公布水冷占比）、毛利率能不能守住、營收減速什麼時候結束。寫下看好的理由，也寫下「什麼數字出現代表理由消失」。下週講賣出時，這就是出場條件之一。</aside>
</section>
''')
def vrow(d,p,lab,pe,hl=False):
    w=lambda s:'<b>'+s+'</b>' if hl else s
    return f'<tr{" style=\"background:#F3E6C8\"" if hl else ""}><td>{w(d)}</td><td style="text-align:right">{w(p)}</td><td style="text-align:right">{w(lab)}</td><td style="text-align:right">{w(pe)}</td></tr>'
a=t_(2025,6); c=t_(2026,6)
write('m-val',f'''<section id="m-val">
<p class="eye">奇鋐 ｜ 估值</p>
<h2>股價漲了，預估漲更多：本益比沒有變貴</h2>
<table>
<tr><th style="width:24%">時間</th><th style="width:20%;text-align:right">股價</th><th style="width:30%;text-align:right">用哪年 EPS（共識）</th><th style="width:26%;text-align:right">本益比</th></tr>
{vrow('2025/06/30',f0(PU[a,j]),f'2026 預估 {N[a,j]:.2f}',f'{PU[a,j]/N[a,j]:.1f} 倍')}
{vrow('2026/06/30',f0(PU[c,j]),f'2027 預估 {N[c,j]:.2f}',f'{PU[c,j]/N[c,j]:.1f} 倍')}
{vrow('2026/12/07',f0(px),f'2026 預估 {C26:.2f}',f'{pe26:.1f} 倍')}
{vrow('2026/12/07',f0(px),f'2027 預估 {N27:.2f}',f'{pe27:.1f} 倍',True)}
</table>
<div class="row" style="margin-top:20px">
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:calc(28px * var(--f))"><span class="b">上修是燃料：</span>2025/06 時 2026 年預估 {N[a,j]:.0f} 元，現在 {C26:.0f} 元。PEG＝{pe27:.1f} ÷ {g:.0f}＝{peg:.2f}。</p></div>
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:calc(28px * var(--f))"><span class="b">風險：</span>營收已在減速；2027 年預估若下修，EPS 和本益比會一起降，就是雙殺。</p></div>
</div>
<p class="src">月底（最後一列為 12/07）收盤價；EPS 預估為分析師共識中位數，和估值章節（P38）同一來源。PEG＝2027 年預估本益比 ÷ 2027 年預估成長率（%）。教學舉例，非買賣建議。</p>
<aside>約 2 分鐘。奇鋐股價兩年漲了好幾倍，但用明年預估 EPS 算的本益比，一直在 15 到 19 倍之間，現在是 15 倍。原因是分析師一直上修：一年半前預估 2026 年 EPS 只有 44 元，現在是 107 元。右側抓的就是這種上修。風險是營收已經在減速，如果 2027 年預估開始下修，EPS 和本益比會一起往下，就是雙殺。</aside>
</section>
''')
