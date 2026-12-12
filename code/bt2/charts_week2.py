import sys,math
B='/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/'
sys.path.insert(0,B+'bt2')
from lib import *
FAC=pickle.load(open(B+'bt2/fac.pkl','rb'));NH=FAC['NH']
OUT=B+'w2new/project/slides/'
NAVY,GOLD,GOLDD,TEAL,RED,SOFT,LINE,CARD='#13233A','#E0AE52','#8A5A10','#276C67','#A8322B','#4A5568','#CFC6B2','#FBF9F3'
FONT="font-family=\"'Noto Sans TC','Microsoft JhengHei',Arial,sans-serif\""
def T_(x,y,s,size=26,fill=SOFT,anchor='start',weight=400):
    return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {FONT}>{s}</text>'
def poly(pts,stroke,w=4,dash=''):
    d=' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)
    return f'<polyline points="{d}" fill="none" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {dash}/>'
def svg(w,h,body): return f'<svg viewBox="0 0 {w} {h}" width="100%" style="display:block">{body}</svg>'
def write(id,html): open(OUT+id+'.html','w').write(html)

# ---------- 1. U 型示意 ----------
W,H=1664,520
def ucurve(x):  # x 0..1 -> y
    return 60+330*math.sin(math.pi*min(max(x,0),1))**1.4 if True else 0
pts=[]
import random
random.seed(3)
for i in range(0,201):
    x=i/200; base=math.sin(math.pi*x)**1.5
    wig=8*math.sin(x*40)+6*math.sin(x*23)
    pts.append((90+x*1460, 150+290*base+wig*(0.6+0.4*base)))
b=[]
b.append(f'<rect x="90" y="10" width="560" height="470" rx="14" fill="{RED}" opacity=".07"/>')
b.append(f'<rect x="1000" y="10" width="550" height="470" rx="14" fill="{TEAL}" opacity=".08"/>')
b.append(f'<line x1="90" y1="480" x2="1580" y2="480" stroke="{NAVY}" stroke-width="3"/>')
b.append(f'<line x1="90" y1="480" x2="90" y2="10" stroke="{NAVY}" stroke-width="3"/>')
b.append(T_(1580,514,'時間 →',26,SOFT,'end'))
b.append(T_(78,40,'股價',26,SOFT,'end'))
b.append(poly(pts,NAVY,6))
def at(x): 
    i=round((x-90)/1460*200); return pts[i]
for x in (260,390,520,640):
    px,py=at(x); b.append(f'<path d="M{px-14},{py-36} l28,0 l-14,22 z" fill="{RED}"/>')
bx,by=at(820); b.append(f'<circle cx="{bx}" cy="{by}" r="10" fill="{GOLD}"/>')
b.append(T_(bx,by-60,'底部在哪？',28,GOLDD,'middle',700))
b.append(T_(bx,by-28,'事後才知道',26,GOLDD,'middle'))
for x in (1120,1250,1380):
    px,py=at(x); b.append(f'<path d="M{px-14},{py+36} l28,0 l-14,-22 z" fill="{TEAL}"/>')
b.append(T_(110,58,'左側：下跌途中分批買',34,RED,'start',700))
b.append(T_(110,96,'相信公司會變好，越跌越買',26,SOFT))
b.append(T_(1530,58,'右側：數字轉好、股價起漲才買',34,TEAL,'end',700))
b.append(T_(1530,96,'營收創新高＋預估上修＋股價在漲',26,SOFT,'end'))
u=svg(W,H,''.join(b))
write('school-u',f'''<section id="school-u">
<p class="eye">兩大派別 ｜ 示意圖</p>
<h2>同一段 U 型走勢，兩派在不同位置買</h2>
{u}
<div class="row" style="margin-top:20px">
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:28px"><span class="b" style="color:{RED}">▼ 左側：</span>買得便宜，但不知道底在哪；判斷錯就越買越套。</p></div>
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:28px"><span class="b" style="color:{TEAL}">▲ 右側：</span>確認變好才買，買不到最低點，但避開「便宜其實是壞掉」。</p></div>
</div>
<p class="src">示意圖，非真實股價。紅色三角形＝左側買點，綠色三角形＝右側買點。</p>
<aside>約 1 分鐘。用一張圖看懂兩派。同一段先跌後漲的 U 型走勢：左側在下跌途中分批買，靠的是相信公司長期會變好，好處是成本低，風險是不知道底部在哪裡，如果公司真的變差，就會越買越套。右側等到營收、預估、股價都轉好，在右邊起漲時才買，買不到最低點，但比較不會買到壞掉的公司。底部在哪，只有事後才知道。下一頁用表格比較兩派。</aside>
</section>
''')

# ---------- 2. 累積報酬曲線 ----------
sel=lambda t:(NH[t]==1)&(R6[t]>=0.03)&(P6[t]>0)
per,idx,n,tc,ys=run(sel,COV)
a,bb,mdd=stats(per,idx)
eq=np.r_[1,np.cumprod(1+per)];ie=np.r_[1,np.cumprod(1+idx)]
dates=[ym[t] for t in range(36,36+3*len(per)+1,3)]
W,H=1664,470; L,R,TOP,BOT=110,1380,20,410
lo,hi=math.log(0.8),math.log(20)
X=lambda i:L+(R-L)*i/(len(eq)-1); Y=lambda v:BOT-(BOT-TOP)*(math.log(v)-lo)/(hi-lo)
b=[]
for v in (1,2,4,8,16):
    b.append(f'<line x1="{L}" y1="{Y(v):.0f}" x2="{R}" y2="{Y(v):.0f}" stroke="{LINE}" stroke-width="2"/>')
    b.append(T_(L-14,Y(v)+9,f'{v} 倍',26,SOFT,'end'))
for i,d in enumerate(dates):
    if d[1]==1: b.append(T_(X(i),BOT+40,str(d[0]),26,SOFT,'middle')); b.append(f'<line x1="{X(i):.0f}" y1="{BOT}" x2="{X(i):.0f}" y2="{BOT+8}" stroke="{NAVY}" stroke-width="2"/>')
b.append(f'<line x1="{L}" y1="{BOT}" x2="{R}" y2="{BOT}" stroke="{NAVY}" stroke-width="3"/>')
b.append(poly([(X(i),Y(v)) for i,v in enumerate(ie)],SOFT,5))
b.append(poly([(X(i),Y(v)) for i,v in enumerate(eq)],TEAL,7))
e,ii=eq[-1],ie[-1]
b.append(T_(R+18,Y(e)+10,f'右側策略 {e:.1f} 倍',30,TEAL,'start',700))
b.append(T_(R+18,Y(ii)+10,f'含息大盤 {ii:.1f} 倍',30,SOFT,'start',700))
c=svg(W,H,''.join(b))
end='%d/%02d'%dates[-1]
write('right-curve',f'''<section id="right-curve">
<p class="eye">兩大派別 ｜ 右側回測</p>
<h2>右側策略 vs 含息大盤：2020 年起投入 1 元</h2>
{c}
<div class="row" style="margin-top:12px">
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:28px"><span class="b">年化報酬：</span>策略 {a*100:.1f}%，含息大盤 {bb*100:.1f}%，每年多 {((a-bb)*100):.1f} 個百分點。</p></div>
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:28px"><span class="b">也會跌：</span>最大回撤約 {mdd*100:.0f}%（2025 年初）；2022 年也連跌 3 季。</p></div>
</div>
<p class="src">2020/01～{end}，條件與買賣方式同上一頁，扣 0.6% 換股成本。縱軸為倍數（對數刻度）。</p>
<aside>約 1 分鐘。上一頁說回測每年贏大盤約 25 個百分點，這張圖是同一個回測的累積結果。2020 年初投入 1 元，到 {end} 策略變成約 {e:.1f} 元，含息大盤約 {ii:.1f} 元。注意 2022 年策略也連跌 3 季，2025 年初最大回撤約 {abs(mdd)*100:.0f}%，好策略也會有難熬的時候。這是回測，不代表未來。</aside>
</section>
''')
print('curve',a,bb,mdd,e,ii,end)

# ---------- 3. 三條件示意 ----------
W,H=1664,560; L,R=300,1600
b=[]
# price line schematic
pp=[]
for i in range(0,101):
    x=i/100
    y=330-210*(1/(1+math.exp(-(x-0.45)*9))) + 14*math.sin(x*30) + (60*max(0,x-0.82)/0.18)**1.0
    pp.append((L+(R-L)*x,y))
b.append(T_(L-20,150,'股價',30,NAVY,'end',700))
rows=[('營收創新高',0.30,0.86),('預估上修',0.38,0.92),('股價在漲',0.44,0.80)]
X=lambda x:L+(R-L)*x
inx,outx=max(r[1] for r in rows),min(r[2] for r in rows)
b.append(f'<rect x="{X(inx):.0f}" y="40" width="{X(outx)-X(inx):.0f}" height="{500-40}" fill="{GOLD}" opacity=".18"/>')
b.append(poly(pp,NAVY,6))
for k,(nm,s,e) in enumerate(rows):
    y=380+k*44
    b.append(T_(L-20,y+26,nm,28,NAVY,'end',700))
    b.append(f'<rect x="{L}" y="{y+4}" width="{R-L}" height="30" rx="6" fill="#E9E2D2"/>')
    b.append(f'<rect x="{X(s):.0f}" y="{y+4}" width="{X(e)-X(s):.0f}" height="30" rx="6" fill="{TEAL}"/>')
b.append(T_(X(inx),34,'三個都亮 → 進場',30,GOLDD,'middle',700))
b.append(T_(X(outx),34,'有條件熄燈 → 賣出（第 3 週）',30,RED,'middle',700))
for xx,col in ((inx,GOLDD),(outx,RED)):
    b.append(f'<line x1="{X(xx):.0f}" y1="44" x2="{X(xx):.0f}" y2="512" stroke="{col}" stroke-width="3" stroke-dasharray="10 8"/>')
b.append(T_(R,552,'時間 →',26,SOFT,'end'))
s3=svg(W,H,''.join(b))
write('scr-pic',f'''<section id="scr-pic">
<p class="eye">選股 ｜ 示意圖</p>
<h2>三個燈同時亮，才買；有燈熄了，就準備賣</h2>
{s3}
<div class="key" style="margin-top:8px"><p class="txt" style="font-size:28px"><span class="b">重點：</span>只亮一兩個燈不買；三個都亮才進候選名單，之後任何一個熄了，就檢查要不要賣。</p></div>
<p class="src">示意圖，非真實股價。綠色＝條件成立的期間。三個條件的精確定義見下一頁。</p>
<aside>約 1 分鐘。把三個條件想成三個燈：營收創新高、預估上修、股價在漲。三個燈通常不會同時亮，先亮的可能是營收，接著分析師上修，最後股價開始漲。三個都亮的那一刻，才放進候選名單。之後只要有一個燈熄掉，例如股價轉弱，就要準備賣，賣出規則下週講。</aside>
</section>
''')

# ---------- 4. 聯發科本益比河流圖 ----------
j=codes.index('2454')
ttm=np.full(T,np.nan)
for t in range(T):
    q=QIDX[t]
    if q>=3: ttm[t]=QE[q-3:q+1,j].sum()
pe=PU[:,j]/ttm
ts=[t for t in range(T) if ym[t]>=(2021,1)]
hist=[t for t in ts if ym[t]<=(2025,12)]
plo,pmd,phi=np.nanpercentile(pe[hist],[10,50,90])
W,H=1664,450; L,R,TOP,BOT=110,1390,20,390
vmax=5500
X=lambda k:L+(R-L)*k/(len(ts)-1); Y=lambda v:BOT-(BOT-TOP)*v/vmax
b=[]
for v in range(0,5001,1000):
    b.append(f'<line x1="{L}" y1="{Y(v):.0f}" x2="{R}" y2="{Y(v):.0f}" stroke="{LINE}" stroke-width="2"/>')
    b.append(T_(L-14,Y(v)+9,f'{v:,}',26,SOFT,'end'))
for k,t in enumerate(ts):
    if ym[t][1]==1: b.append(T_(X(k),BOT+40,str(ym[t][0]),26,SOFT,'middle'))
hiL=[(X(k),Y(ttm[t]*phi)) for k,t in enumerate(ts)]; loL=[(X(k),Y(ttm[t]*plo)) for k,t in enumerate(ts)]
d='M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in hiL)+' L'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in reversed(loL))+' Z'
b.append(f'<path d="{d}" fill="{GOLD}" opacity=".22"/>')
b.append(poly(hiL,GOLDD,3,'stroke-dasharray="10 8"'))
b.append(poly([(X(k),Y(ttm[t]*pmd)) for k,t in enumerate(ts)],GOLDD,3))
b.append(poly(loL,GOLDD,3,'stroke-dasharray="10 8"'))
b.append(f'<line x1="{L}" y1="{BOT}" x2="{R}" y2="{BOT}" stroke="{NAVY}" stroke-width="3"/>')
b.append(poly([(X(k),Y(PU[t,j])) for k,t in enumerate(ts)],NAVY,6))
tl=ts[-1]
b.append(T_(R+16,Y(PU[tl,j])+10,f'股價 {PU[tl,j]:,.0f}',28,NAVY,'start',700))
b.append(T_(R+16,Y(ttm[tl]*phi)+0,f'{phi:.0f} 倍（高）',28,GOLDD,'start',700))
b.append(T_(R+16,Y(ttm[tl]*pmd)+26,f'{pmd:.0f} 倍（中）',28,GOLDD,'start',700))
b.append(T_(R+16,Y(ttm[tl]*plo)+22,f'{plo:.0f} 倍（低）',28,GOLDD,'start',700))
rv=svg(W,H,''.join(b))
last='%d/%02d'%ym[tl]
write('v-river',f'''<section id="v-river">
<p class="eye">估值 ｜ 跟自己的歷史比</p>
<h2>本益比河流圖：聯發科股價落在哪一條線？</h2>
{rv}
<div class="row" style="margin-top:12px">
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:28px"><span class="b">怎麼讀：</span>三條線＝近 4 季 EPS × 歷史本益比（低、中、高）。股價在帶子裡算正常。</p></div>
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:28px"><span class="b">2026 年：</span>股價衝出高檔線，本益比約 {pe[tl]:.0f} 倍，市場在用 2027 年的獲利定價。</p></div>
</div>
<p class="src">月底收盤價（未還原），最後一點為 2026/12/07；近 4 季 EPS 只用當時已公布的財報；高、中、低＝2021～2025 年每月本益比的 90%、50%、10% 位置。</p>
<aside>約 2 分鐘。這是第一把尺「跟自己的歷史比」最常見的畫法。三條金色線，是把近 4 季 EPS 乘上聯發科過去 5 年的本益比低、中、高，股價在帶子裡算正常範圍。2022 年股價接近低檔線，2026 年股價衝出高檔線很多，本益比約 {pe[tl]:.0f} 倍，代表市場不是用過去的獲利，而是用 2027 年 AI ASIC 的預估在定價。這時候就要問：2027 年的預估可靠嗎？</aside>
</section>
''')
print('river',plo,pmd,phi,pe[tl],last)

# ---------- 5. 聯發科訊號走勢 ----------
ts=[t for t in range(T) if ym[t]>=(2019,1)]
W,H=1664,520; L,R,TOP,BOT=110,1450,20,450
lo,hi=math.log(150),math.log(7000)
X=lambda k:L+(R-L)*k/(len(ts)-1); Y=lambda v:BOT-(BOT-TOP)*(math.log(v)-lo)/(hi-lo)
K=lambda y,m:ts.index(ym.index((y,m)))
b=[]
for v in (200,500,1000,2000,5000):
    b.append(f'<line x1="{L}" y1="{Y(v):.0f}" x2="{R}" y2="{Y(v):.0f}" stroke="{LINE}" stroke-width="2"/>')
    b.append(T_(L-14,Y(v)+9,f'{v:,}',26,SOFT,'end'))
for k,t in enumerate(ts):
    if ym[t][1]==1: b.append(T_(X(k),BOT+40,str(ym[t][0]),26,SOFT,'middle'))
x1,x2=X(K(2020,8)),X(K(2021,10))
b.append(f'<rect x="{x1:.0f}" y="{TOP}" width="{x2-x1:.0f}" height="{BOT-TOP}" fill="{TEAL}" opacity=".13"/>')
x3,x4=X(K(2026,1)),X(K(2026,8))
b.append(f'<rect x="{x3:.0f}" y="{TOP}" width="{x4-x3:.0f}" height="{BOT-TOP}" fill="{RED}" opacity=".08"/>')
b.append(f'<line x1="{L}" y1="{BOT}" x2="{R}" y2="{BOT}" stroke="{NAVY}" stroke-width="3"/>')
b.append(poly([(X(k),Y(PA[t,j])) for k,t in enumerate(ts)],NAVY,5))
def dot(y,m,col,txt,dy,anchor='middle'):
    t=ym.index((y,m)); x,yy=X(ts.index(t)),Y(PA[t,j])
    b.append(f'<circle cx="{x:.0f}" cy="{yy:.0f}" r="11" fill="{col}" stroke="#fff" stroke-width="3"/>')
    b.append(T_(x,yy+dy,txt,28,col,anchor,700))
dot(2020,8,TEAL,'買 392',50)
dot(2021,10,TEAL,'賣 670',50)
dot(2026,9,GOLDD,'條件成立 4,920',-26,'end')
b.append(T_((x1+x2)/2,TOP+40,'條件抓到 +71%',30,TEAL,'middle',700))
b.append(T_((x3+x4)/2,BOT-24,'股價先跑，條件沒亮',28,RED,'middle',700))
mc=svg(W,H,''.join(b))
write('m-chart',f'''<section id="m-chart">
<p class="eye">聯發科 ｜ 走勢圖</p>
<h2>同一檔股票，條件一次抓到、一次太慢</h2>
{mc}
<div class="row" style="margin-top:12px">
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:28px"><span class="b" style="color:{TEAL}">2020～2021：</span>條件成立買進，營收連 2 月減速賣出，抓到一大段。</p></div>
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:28px"><span class="b" style="color:{RED}">2026：</span>股價跟著故事先漲，條件到 9 月才成立，已漲 3 倍。</p></div>
</div>
<p class="src">月底還原收盤價，縱軸為對數刻度；2026 年還原與未還原價差不到 1%；最後一點為 2026/12/07。各點的條件數字見後兩頁。教學舉例，非買賣建議。</p>
<aside>約 1 分鐘。先看全貌，後兩頁再看細節。綠色區間是 2020 年 8 月三個條件成立買進、2021 年 10 月營收連續減速賣出，從 392 到 670。紅色區間是 2026 年上半年，股價跟著 AI ASIC 的故事先漲，但營收和今年預估還沒轉好，條件沒有亮；等到 9 月成立時，股價已經漲了 3 倍。</aside>
</section>
''')
print('ok')
