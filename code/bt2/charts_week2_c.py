import sys
B='/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/'
sys.path.insert(0,B+'bt2')
from lib import *
j=codes.index('2330')
ql=[l[:6] for l in D['實際EPS(季)']['labels']]
ks=[k for k,l in enumerate(ql) if l>='2021Q1']
eps={y:sum(QE[k,j] for k,l in enumerate(ql) if l[:4]==str(y)) for y in range(2021,2027)}
gmin=min(GM[k,j] for k in ks); kmin=min(ks,key=lambda k:GM[k,j])
g23=min(GM[k,j] for k,l in enumerate(ql) if l[:4]=='2023')
print(eps,gmin,ql[kmin],g23)
NAVY,GOLD,GOLDD,TEAL,RED,SOFT,LINE='#13233A','#E0AE52','#8A5A10','#276C67','#A8322B','#4A5568','#CFC6B2'
FONT="font-family=\"'Noto Sans TC','Microsoft JhengHei',Arial,sans-serif\""
def T_(x,y,s,size=24,fill=SOFT,anchor='start',weight=400): return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {FONT}>{s}</text>'
W,H=620,470; L,R,TOP,BOT=70,600,60,400; lo,hi=40,70
X=lambda i:L+(R-L)*i/(len(ks)-1); Y=lambda v:BOT-(BOT-TOP)*(v-lo)/(hi-lo)
b=[T_(0,28,'台積電季毛利率（%）',26,GOLDD,'start',700)]
for v in (40,50,60,70):
    b.append(f'<line x1="{L}" y1="{Y(v):.0f}" x2="{R}" y2="{Y(v):.0f}" stroke="{LINE}" stroke-width="{3 if v==50 else 1.5}"/>'); b.append(T_(L-10,Y(v)+8,str(v),24,SOFT,'end'))
for i,k in enumerate(ks):
    if ql[k][4:]=='Q1': b.append(T_(X(i),BOT+34,ql[k][2:4],24,SOFT,'middle'))
b.append(T_(R,BOT+66,'年（20xx）',24,SOFT,'end'))
b.append('<polyline points="'+' '.join(f'{X(i):.0f},{Y(GM[k,j]):.0f}' for i,k in enumerate(ks))+f'" fill="none" stroke="{TEAL}" stroke-width="6" stroke-linejoin="round"/>')
i0=ks.index(kmin); b.append(f'<circle cx="{X(i0):.0f}" cy="{Y(gmin):.0f}" r="9" fill="{RED}"/>'+T_(X(i0)+14,Y(gmin)+34,f'最低 {gmin:.1f}%',24,RED,'start',700))
svg=f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">{"".join(b)}</svg>'
yoy23=(eps[2023]/eps[2022]-1)*100
html=f'''<section id="ql-left-ex">
<p class="eye">質化分析 ｜ 左側範例</p>
<h2>左側範例：用第 6～10 題研究台積電</h2>
<div style="display:flex;gap:32px;align-items:flex-start">
<div style="flex:0 0 36%">{svg}<p class="txt" style="font-size:max(24px, calc(26px * var(--f)));color:{SOFT};margin-top:6px">2023 年景氣下行，EPS 年減 {abs(yoy23):.0f}%，毛利率最低仍有 {g23:.1f}%。</p></div>
<div style="flex:1;display:grid;grid-template-columns:1fr 1fr;gap:20px">
<div class="card" style="padding:22px 26px"><p class="tag">產業（題 6）</p><p class="txt">晶圓代工，產業鏈中游。需求來自 AI 加速器、高效能運算與手機：結構性成長，但仍有半導體庫存循環。</p></div>
<div class="card" style="padding:22px 26px"><p class="tag">市占與護城河（題 7～8）</p><p class="txt">全球晶圓代工龍頭。先進製程領先、規模與良率、客戶設計綁定製程，轉換成本高。</p></div>
<div class="card" style="padding:22px 26px"><p class="tag">毛利率與 ROE（題 9）</p><p class="txt">毛利率 2021 年起每季都在 50% 以上（左圖）。全年 EPS：2021 年 {eps[2021]:.1f} 元 → 2025 年 {eps[2025]:.1f} 元；2026 年前三季 {eps[2026]:.1f} 元。ROE [__]%，請自行查詢。</p></div>
<div class="card hl" style="padding:22px 26px"><p class="tag">會讓我錯的情境（題 10）</p><p class="txt">AI 需求放緩 → 看月營收年增；海外設廠拉低毛利 → 看毛利率是否跌破 [__]%；對手追上 → 看法說會先進製程進度。</p></div>
</div>
</div>
<p class="src">EPS、毛利率為公司公告的季報（2021Q1～2026Q3），全年 EPS 為四季加總。[__] 請自行查詢或設定。教學舉例，非買賣建議。</p>
<aside>約 3 分鐘。用台積電示範左側的深度研究，也就是上一頁清單的第 6 到 10 題，對應提示詞 4。產業：晶圓代工，需求來自 AI 和高效能運算，是結構性成長，但半導體還是有庫存循環。護城河要有證據，不能只說很強：左圖是 2021 年以來每一季的毛利率，最低的一季是 {ql[kmin]} 的 {gmin:.1f}%，連 2023 年景氣下行、EPS 年減 {abs(yoy23):.0f}% 的時候，毛利率也沒有低於 {g23:.0f}%，這就是定價能力的證據。財務看 EPS 從 2021 年 {eps[2021]:.0f} 元成長到 2025 年 {eps[2025]:.0f} 元。最重要的是最後一題：寫下會讓你錯的情境，以及每個情境要追蹤的數字。之後股價下跌時，就用提示詞 5 檢查這些數字。ROE 和毛利率警戒線留空，請大家自己查、自己訂。</aside>
</section>
'''
open(B+'w2new/project/slides/ql-left-ex.html','w').write(html)
