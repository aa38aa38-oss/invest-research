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
<h2>用提示詞 4 研究台積電：四段的重點</h2>
<div style="display:flex;gap:28px;align-items:flex-start">
<div style="flex:0 0 30%">{svg}<p class="txt" style="font-size:24px;color:{SOFT};margin-top:6px">護城河的證據：2023 年景氣下行、EPS 年減 {abs(yoy23):.0f}%，毛利率仍有 {g23:.1f}% 以上。</p></div>
<div style="flex:1;display:grid;grid-template-columns:1fr 1fr;gap:18px">
<div class="card" style="padding:20px 24px"><p class="tag">一、產業</p><p class="txt">純晶圓代工，產業鏈中游。成長來自 AI 加速器（GPU、ASIC）帶動的先進製程與先進封裝；AI 屬結構性成長，消費電子仍有循環。</p></div>
<div class="card" style="padding:20px 24px"><p class="tag">二、競爭力（護城河）</p><p class="txt">2026Q3 全球代工市占 74.0%，第二名三星 5.4%。毛利率 66.4%，聯電 34.0%、中芯 29.9%。優勢：技術領先、規模、客戶轉換成本高。</p></div>
<div class="card" style="padding:20px 24px"><p class="tag">三、經營者與財務</p><p class="txt">2021～2025 年 ROE 約 26%～40%。負債比約 30%；2026Q3 單季自由現金流約 4,766 億元；季配息，2026Q3 調升到 9 元。</p></div>
<div class="card hl" style="padding:20px 24px"><p class="tag">四、會讓我錯的情境（最重要）</p><p class="txt">地緣政治、關稅 → 看美國政策與海外廠進度；海外廠拉低毛利 → 看毛利率是否跌破公司長期目標 56%；AI 投資降溫 → 看雲端大廠與台積電的資本支出財測。</p></div>
</div>
</div>
<p class="src">資料：用提示詞 4 查詢的 AI 回答（2026/12/12），引用 TrendForce、公司法說會與財報；季毛利率、營益率已和公司季報核對，其他數字請點 AI 附的來源再核對。教學舉例，非買賣建議。</p>
<aside>約 3 分鐘。這是把提示詞 4 用在台積電的結果，照提示詞的四段整理重點。一、產業：純晶圓代工，AI 帶動先進製程和先進封裝，屬於結構性成長，但消費電子仍有循環。二、競爭力：護城河要有證據，市占 74%、第二名只有 5.4%；毛利率 66% 是聯電、中芯的兩倍；左圖是 2021 年以來每季毛利率，連 2023 年景氣下行、EPS 年減 {abs(yoy23):.0f}% 時都沒有低於 {g23:.0f}%。三、財務：ROE 26% 到 40%，負債比約 30%，自由現金流充足，配息持續調升。四、最重要的是會讓我錯的情境，以及每個情境要追蹤的數字，例如毛利率跌破公司長期目標 56%。這些數字就是之後股價下跌時，用提示詞 5 檢查的內容。提醒：AI 的數字一定要點來源核對，這頁的季毛利率我已經用公司季報核對過。</aside>
</section>
'''
open(B+'w2new/project/slides/ql-left-ex.html','w').write(html)
