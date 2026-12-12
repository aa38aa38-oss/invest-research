import sys,math
B='/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/'
sys.path.insert(0,B+'bt2'); sys.path.insert(0,B+'charts')
from lib import *
FAC=pickle.load(open(B+'bt2/fac.pkl','rb'));NH=FAC['NH']
OUT=B+'w2new/project/slides/'
NAVY,GOLD,GOLDD,TEAL,RED,SOFT,LINE,CARD,PAPER2='#13233A','#E0AE52','#8A5A10','#276C67','#A8322B','#4A5568','#CFC6B2','#FBF9F3','#E9E2D2'
FONT="font-family=\"'Noto Sans TC','Microsoft JhengHei',Arial,sans-serif\""
def T_(x,y,s,size=26,fill=SOFT,anchor='start',weight=400):
    return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {FONT}>{s}</text>'
def svg(w,h,body,style='display:block'): return f'<svg viewBox="0 0 {w} {h}" width="100%" style="{style}">{body}</svg>'
def write(id,html): open(OUT+id+'.html','w').write(html)

# ---------- P16 scr-pic：三燈＋單一條件回測 ----------
res=[]
for nm,sel in [('全部追蹤股票都買',lambda t:np.ones(S,bool)),('只看「股價在漲」',lambda t:P6[t]>0),('只看「分析師上修」',lambda t:R6[t]>=0.03),('只看「營收創新高」',lambda t:NH[t]==1),('三個條件都要',lambda t:(NH[t]==1)&(R6[t]>=0.03)&(P6[t]>0))]:
    per,idx,n,tc,ys=run(sel,COV);a,b,m=stats(per,idx); res.append((nm,(a-b)*100,n.mean()))
W,H=1000,360; L0=330; sc=(W-100-L0-40)/32.9; zero=L0+40+8.1*sc
b=[]
for i,(nm,v,n) in enumerate(res):
    y=6+i*70; last=i==len(res)-1
    col=GOLD if last else (RED if v<0 else TEAL)
    x0=zero+min(0,v)*sc; w=abs(v)*sc
    b.append(T_(L0-10,y+38,nm,28,NAVY,'end',700 if last else 400))
    b.append(T_(L0-10,y+66,f'平均約 {n:.0f} 檔',24,SOFT,'end'))
    b.append(f'<rect x="{x0:.0f}" y="{y+10}" width="{max(w,3):.0f}" height="46" rx="4" fill="{col}"/>')
    tx=(zero+v*sc+12) if v>=0 else (zero+12)
    b.append(T_(tx,y+44,f'{v:+.1f}',30,NAVY if last else (RED if v<0 else TEAL),'start',700))
b.append(f'<line x1="{zero}" y1="20" x2="{zero}" y2="{H-10}" stroke="{NAVY}" stroke-width="3"/>')
bar=svg(W,H,''.join(b))
# lights diagram
L=[]
for i,(nm,sub) in enumerate([('營收創新高','近 3 月營收創 2 年新高'),('分析師上修','預估 EPS 比 6 個月前 ≥ +3%'),('股價在漲','比 26 週前高')]):
    y=14+i*92
    L.append(f'<circle cx="50" cy="{y+30}" r="30" fill="{TEAL}"/><text x="50" y="{y+41}" font-size="30" fill="#fff" text-anchor="middle" font-weight="700" {FONT}>✓</text>')
    L.append(T_(100,y+28,nm,32,NAVY,'start',700)); L.append(T_(100,y+64,sub,24,SOFT))
L.append(f'<path d="M30,300 L530,300" stroke="{NAVY}" stroke-width="3"/>')
L.append(T_(280,345,'三個都成立 → 進候選名單',30,GOLDD,'middle',700))
lights=svg(560,360,''.join(L))
v3=res[-1][1]
write('scr-pic',f'''<section id="scr-pic" style="--f:1.14">
<p class="eye">選股 ｜ 三個燈</p>
<h2>三個燈都亮才買：只看一個燈，效果差很多</h2>
<div style="display:flex;gap:40px;align-items:flex-start">
<div style="flex:0 0 34%">{lights}</div>
<div style="flex:1"><p style="font-size:28px;font-weight:700;color:{GOLDD};margin:0 0 4px">每年贏大盤（百分點）</p>{bar}</div>
</div>
<div class="key" style="margin-top:12px"><p class="txt" style="font-size:28px"><span class="b">怎麼算：</span>2020 年起每季（1、4、7、10 月底）檢查，條件成立的股票每檔等金額買進，抱到下一季檢查日，仍符合續抱、不符合賣出。每年贏大盤＝年化報酬 − 同期含息大盤年化報酬。</p></div>
<p class="src">有分析師追蹤的股票，還原股價（含股息），扣 0.6% 換股成本；符合的少於 3 檔時該季改持有大盤。條件定義見下一頁。</p>
<aside>約 2 分鐘。三個條件要同時成立，不是看到一個就買。用同一套回測比較：只看營收創新高，每年贏大盤約 {res[3][1]:.0f} 個百分點；只看分析師上修，只贏約 {res[2][1]:.1f}；只看股價在漲，反而輸大盤；三個都要，每年贏約 {v3:.0f}。單一條件會選到太多股票，其中很多是假訊號；三個條件互相確認，才把真正變好、市場也認同的公司挑出來。回測方法：2020 年起每季檢查一次，符合就買、等金額，下一季不符合就賣，和同期含息大盤比，扣換股成本。</aside>
</section>
''')
print(res)

# ---------- P24 後：聯發科 EPS 案例 ----------
# TWSE OpenAPI t187ap06_L_ci，2026 年前三季累計（千元）
rev,cogs,gp,opex,op,nonop,pre,tax,ni,nip,eps=469390909,252179552,217211357,144350518,72860839,15693240,88554079,11373860,77180219,76371063,47.94
yi=lambda v:v/1e5  # 千元→億元
steps=[('營收',0,yi(rev),NAVY),('營業成本',yi(gp),yi(rev),RED),('毛利',0,yi(gp),TEAL),('營業費用',yi(op),yi(gp),RED),('營業利益',0,yi(op),TEAL),('業外',yi(op),yi(pre),GOLD),('所得稅',yi(ni),yi(pre),RED),('稅後淨利',0,yi(ni),TEAL)]
W,H=1664,380; L,TOP,BOT=40,46,310; cw=(W-L-40)/len(steps); sc=(BOT-TOP)/yi(rev)
b=[]
for i,(nm,lo,hi,col) in enumerate(steps):
    x=L+i*cw+cw*0.15; w=cw*0.7
    b.append(f'<rect x="{x:.0f}" y="{BOT-hi*sc:.0f}" width="{w:.0f}" height="{max((hi-lo)*sc,3):.0f}" rx="4" fill="{col}"/>')
    val=hi-lo; sign='−' if col==RED else ('+' if col==GOLD else '')
    b.append(T_(x+w/2,BOT-hi*sc-12,f'{sign}{val:,.0f}',28,NAVY,'middle',700))
    b.append(T_(x+w/2,BOT+40,nm,28,NAVY,'middle',700))
    if i<len(steps)-1:
        nx=L+(i+1)*cw+cw*0.15
        yline=BOT-(lo if col==RED else hi)*sc if nm not in('營業成本','營業費用','所得稅') else BOT-lo*sc
        b.append(f'<line x1="{x+w:.0f}" y1="{yline:.0f}" x2="{nx:.0f}" y2="{yline:.0f}" stroke="{SOFT}" stroke-width="2" stroke-dasharray="6 6"/>')
b.append(f'<line x1="{L}" y1="{BOT}" x2="{W-40}" y2="{BOT}" stroke="{NAVY}" stroke-width="3"/>')
pct=lambda a:a/rev*100
b.append(T_(L+2*cw+cw/2,BOT+74,f'毛利率 {pct(gp):.1f}%',24,SOFT,'middle'))
b.append(T_(L+4*cw+cw/2,BOT+74,f'營益率 {pct(op):.1f}%',24,SOFT,'middle'))
b.append(T_(L+5*cw+cw/2,BOT+74,f'佔稅前 {nonop/pre*100:.0f}%',24,SOFT,'middle'))
b.append(T_(L+7*cw+cw/2,BOT+74,f'淨利率 {pct(ni):.1f}%',24,SOFT,'middle'))
wf=svg(W,H+20,''.join(b))
shares=nip/eps/1e5
write('q-eps-ex',f'''<section id="q-eps-ex" style="--f:1.11">
<p class="eye">量化分析 ｜ 案例：聯發科</p>
<h2>聯發科 2026 年前三季：營收 4,694 億 → EPS 47.94 元</h2>
<p style="font-size:26px;color:{SOFT};margin:-20px 0 8px">單位：億元（前三季累計）</p>
{wf}
<div class="row" style="margin-top:8px">
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:28px"><span class="b">EPS：</span>歸屬母公司淨利 {yi(nip):,.0f} 億 ÷ 約 {shares:.1f} 億股 ＝ <b>{eps} 元</b>。</p></div>
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:28px"><span class="b">要追問：</span>業外 {yi(nonop):,.0f} 億佔稅前約 {nonop/pre*100:.0f}%，是利息收入還是一次性？</p></div>
</div>
<p class="src">資料：證交所 OpenAPI 綜合損益表（2026 年第 3 季，前三季累計）。股數＝歸屬母公司淨利 ÷ 基本每股盈餘推算。教學舉例，非買賣建議。</p>
<aside>約 2 分鐘。用聯發科最新的財報走一次上一頁的公式。2026 年前三季營收 4,694 億，扣掉營業成本 2,522 億，毛利 2,172 億，毛利率 46%。再扣研發、管銷等營業費用 1,444 億，營業利益 729 億，營益率約 15.5%，可以看出聯發科的研發費用很重。加上業外 157 億、扣所得稅 114 億，稅後淨利 772 億；歸屬母公司的 764 億除以股數，就是 EPS 47.94 元。要注意業外佔稅前將近兩成，分析時要問它是利息收入這類穩定來源，還是一次性的處分利益。</aside>
</section>
''')

# ---------- P25 後：聯發科月營收案例 ----------
j=codes.index('2454')
R=list(D['月營收']['M'][:,j]); lab=[l[:6] for l in D['月營收']['labels']]
R[-1]=71505078.0  # 2026/11，證交所 OpenAPI t187ap05_L
R=np.array(R); s3=np.array([R[i-2:i+1].sum() if i>=2 else np.nan for i in range(len(R))])
idx=list(range(len(R)-24,len(R)))
W,H=1664,280; L,TOP,BOT=90,20,226; vmax=800; cw=(W-L-30)/len(idx); sc=(BOT-TOP)/vmax
b=[]
for v in (0,200,400,600,800):
    y=BOT-v*sc; b.append(f'<line x1="{L}" y1="{y:.0f}" x2="{W-30}" y2="{y:.0f}" stroke="{LINE}" stroke-width="1.5"/>'); b.append(T_(L-12,y+9,str(v),24,SOFT,'end'))
pts=[]
for k,i in enumerate(idx):
    x=L+k*cw+cw*0.18; w=cw*0.64; v=R[i]/1e5
    b.append(f'<rect x="{x:.0f}" y="{BOT-v*sc:.0f}" width="{w:.0f}" height="{v*sc:.0f}" fill="{"#B9B2A2" if k<len(idx)-1 else GOLD}"/>')
    pts.append((x+w/2,BOT-s3[i]/3/1e5*sc))
    m=lab[i][4:]
    if m in ('01','06','11'): b.append(T_(x+w/2,BOT+34,f'{lab[i][:4]}/{m}' if m=='01' else m,24,SOFT,'middle'))
b.append('<polyline points="'+' '.join(f'{x:.0f},{y:.0f}' for x,y in pts)+f'" fill="none" stroke="{TEAL}" stroke-width="6" stroke-linejoin="round"/>')
b.append(f'<line x1="{L}" y1="{BOT}" x2="{W-30}" y2="{BOT}" stroke="{NAVY}" stroke-width="3"/>')
b.append(f'<rect x="{L+10}" y="{TOP}" width="26" height="20" fill="#B9B2A2"/>'+T_(L+46,TOP+18,'單月營收（億元）',24,SOFT))
b.append(f'<line x1="{L+300}" y1="{TOP+10}" x2="{L+340}" y2="{TOP+10}" stroke="{TEAL}" stroke-width="6"/>'+T_(L+352,TOP+18,'近 3 個月平均',24,TEAL,'start',700))
ch=svg(W,H,''.join(b))
rows=''
for i in range(len(R)-4,len(R)):
    y3=s3[i]/s3[i-12]-1; y12=R[i-11:i+1].sum()/R[i-23:i-11].sum()-1; nh=s3[i]>=np.nanmax(s3[i-24:i])
    mom=R[i]/R[i-1]-1; yoy=R[i]/R[i-12]-1
    c=lambda v:'pos' if v>0 else 'neg'
    hl=' style="background:#F3E6C8"' if i==len(R)-1 else ''
    rows+=f'<tr{hl}><td>{lab[i][:4]}/{lab[i][4:]}</td><td style="text-align:right">{R[i]/1e5:,.0f}</td><td style="text-align:right" class="{c(mom)}">{mom*100:+.0f}%</td><td style="text-align:right">{s3[i]/1e5:,.0f}</td><td style="text-align:right" class="{c(y3)}">{y3*100:+.1f}%</td><td style="text-align:right" class="{c(y3-y12)}">{(y3-y12)*100:+.1f}</td><td style="text-align:center">{"是" if nh else "否"}</td></tr>'
write('q-rev-ex',f'''<section id="q-rev-ex" style="--f:0.99">
<p class="eye">量化分析 ｜ 案例：聯發科</p>
<h2>聯發科月營收：單月忽高忽低，3 個月合計才看得清楚</h2>
{ch}
<table style="margin-top:8px">
<tr><th style="width:12%">月份</th><th style="width:14%;text-align:right">單月（億）</th><th style="width:12%;text-align:right">月增</th><th style="width:17%;text-align:right">近 3 月合計（億）</th><th style="width:17%;text-align:right">3 月合計年增</th><th style="width:13%;text-align:right">加速</th><th style="width:15%;text-align:center">創 2 年新高</th></tr>
{rows}
</table>
<p class="src">資料：公開資訊觀測站、證交所 OpenAPI（2026/11）。加速＝近 3 月合計年增率 − 近 12 月年增率（百分點）。</p>
<aside>約 2 分鐘。用聯發科最新月營收看上一頁的三個重點。第一，單月會騙人：9 月月增是負的，10 月也是負的，只看單月會以為在變差；但近 3 個月合計一路往上，綠線很清楚。第二，看年增：近 3 個月合計比去年同期多 15～19%。第三，看加速：近 3 月年增率比近 12 月年增率高 8～12 個百分點，代表成長在加快。11 月單月 715 億，年增 52%，公司說明主要是資料中心 AI ASIC 營收首度大幅放量；近 3 個月合計 1,819 億，再創 2 年新高。</aside>
</section>
''')
print('ok')
