import sys,math
B='/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/'
src=open(B+'charts/gen5.py').read(); exec(src[:src.index("write('d-mtk'")])
t0=t_(2020,1); tl=T-1
ts=list(range(t0,T))
ADD=[(2024,8),(2024,9),(2025,1),(2025,2),(2025,3),(2025,4),(2026,12)]
WARN=[(2020,2),(2020,3),(2022,6)]
for t in ts:
    if DD[t,j]<=-0.2: print(ym[t],round(DD[t,j]*100),round(PA[t,j],1))
for a in ADD: print(a,'to now',round(PA[tl,j]/pa(*a),2),'idx',round(I[tl]/I[t_(*a)],2))
print('base',PA[tl,j]/PA[t0,j],I[tl]/I[t0])
W,H=1664,470; L,R,TOP,BOT=110,1450,20,400
lo,hi=math.log(10),math.log(5000)
X=lambda k:L+(R-L)*k/(len(ts)-1); Y=lambda v:BOT-(BOT-TOP)*(math.log(v)-lo)/(hi-lo)
K=lambda y,m:ts.index(t_(y,m))
b=[]
for v in (30,100,300,1000,3000):
    b.append(f'<line x1="{L}" y1="{Y(v):.0f}" x2="{R}" y2="{Y(v):.0f}" stroke="{LINE}" stroke-width="2"/>')
    b.append(T_(L-14,Y(v)+9,f'{v:,}',26,SOFT,'end'))
for k,t in enumerate(ts):
    if ym[t][1]==1: b.append(T_(X(k),BOT+40,str(ym[t][0]),26,SOFT,'middle'))
# shade every month with drawdown >= 20%
step=(R-L)/(len(ts)-1)
for k,t in enumerate(ts):
    if DD[t,j]<=-0.2:
        col=TEAL if ym[t] in ADD else GOLDD
        b.append(f'<rect x="{X(k)-step/2:.0f}" y="{TOP}" width="{step:.0f}" height="{BOT-TOP}" fill="{col}" opacity="0.14"/>')
b.append(f'<line x1="{L}" y1="{BOT}" x2="{R}" y2="{BOT}" stroke="{NAVY}" stroke-width="3"/>')
b.append(poly([(X(k),Y(PA[t,j])) for k,t in enumerate(ts)],NAVY,5))
def dot(y,m,col,r=10):
    t=t_(y,m); x,yy=X(ts.index(t)),Y(PA[t,j])
    b.append(f'<circle cx="{x:.0f}" cy="{yy:.0f}" r="{r}" fill="{col}" stroke="#fff" stroke-width="3"/>'); return x,yy
x,y=dot(2020,1,NAVY,12); b.append(T_(x+4,y-90,f'基本部位 {pa(2020,1):.0f}',28,NAVY,'start',700))
for a in WARN: dot(*a,GOLDD)
x,y=X(K(2020,3)),Y(pa(2020,3)); b.append(T_(x+20,y+40,'警示：不加碼',28,GOLDD,'start',700))
x,y=dot(2022,6,GOLDD); b.append(T_(x,y+50,'警示：不加碼',28,GOLDD,'middle',700))
for a in ADD: dot(*a,TEAL)
x,y=X(K(2024,9)),Y(pa(2024,9)); b.append(T_(x,y+52,'通過：加碼 2 次',28,TEAL,'middle',700))
x,y=X(K(2025,4)),Y(pa(2025,4)); b.append(T_(x+6,y+54,f'通過：加碼 4 次（最深 −40%）',28,TEAL,'start',700))
x,y=X(K(2026,12)),Y(pa(2026,12)); b.append(T_(x-6,y+56,'通過：加碼',28,TEAL,'end',700))
mc=f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">{"".join(b)}</svg>'
write('m-lchart',f'''<section id="m-lchart">
<p class="eye">奇鋐 ｜ 左側走勢圖</p>
<h2>基本部位一直抱，跌 20% 時看護欄決定加不加碼</h2>
{mc}
<div class="row" style="margin-top:12px">
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:28px"><span class="b" style="color:{GOLDD}">警示（2020、2022）：</span>不加碼，但基本部位照抱，之後都漲回來。</p></div>
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:28px"><span class="b" style="color:{TEAL}">通過（2024～2025）：</span>跌愈深加碼愈多，到 2026/12/07 每筆漲 {min(PA[tl,j]/pa(*a) for a in ADD[:-1]):.1f}～{max(PA[tl,j]/pa(*a) for a in ADD[:-1]):.1f} 倍（同期大盤 {min(I[tl]/I[t_(*a)] for a in ADD[:-1]):.1f}～{max(I[tl]/I[t_(*a)] for a in ADD[:-1]):.1f} 倍）。</p></div>
</div>
<p class="src">月底還原收盤價，對數刻度，最後一點為 2026/12/07。色塊＝股價比 12 個月高點跌 20% 以上的月份；綠＝護欄通過，金＝警示。每月最多加碼一次，加碼仍受比重上限限制。</p>
<aside>約 1 分鐘。這是左側的全貌，對照下一頁的表格。深藍點是 2020 年 1 月研究通過後買的基本部位，之後一直持有。色塊是股價從一年高點跌超過 20% 的月份，每到這種月份就檢查護欄。2020 年疫情和 2022 年那兩次，預估下修或營收轉負，是警示，所以不加碼，但原本的持股照抱，後來都漲回來。2024 年 8 月到 2025 年 4 月，股價最深跌 40%，但營收和預估每個月都沒壞，護欄每個月都通過，越跌越加碼，這幾筆到現在都漲了好幾倍。最右邊是現在，又跌 25%，護欄通過，結果還不知道。</aside>
</section>
''')
