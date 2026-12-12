import sys,math,re
B='/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/'
src=open(B+'charts/gen5.py').read(); exec(src[:src.index("write('d-mtk'")])
TTM=np.full(T,np.nan)
for t in range(T):
    q=QIDX[t]
    if q>=3: TTM[t]=QE[q-3:q+1,j].sum()
R12=np.full(T,np.nan)
for t in range(12,T): R12[t]=np.nansum(REV[t-11:t+1,j])
GRAY='#9AA3AF'
def legend(items,x,y):
    out=[];cx=x
    for lab,col,dash in items:
        out.append(f'<line x1="{cx}" y1="{y-9}" x2="{cx+44}" y2="{y-9}" stroke="{col}" stroke-width="6" {dash}/>')
        out.append(T_(cx+54,y,lab,26,SOFT)); cx+=54+len(lab)*27+40
    return ''.join(out)

# ---- m-story chart ----
ts=[t for t in range(T) if ym[t]>=(2023,1)]; t0=ts[0]
W,H=1664,380; L,R,TOP,BOT=110,1400,46,326
lo,hi=math.log(0.8),math.log(30)
X=lambda k:L+(R-L)*k/(len(ts)-1); Y=lambda v:BOT-(BOT-TOP)*(math.log(v)-lo)/(hi-lo)
b=[]
for v,l in ((1,'1 倍'),(3,'3 倍'),(10,'10 倍'),(30,'30 倍')):
    b.append(f'<line x1="{L}" y1="{Y(v):.0f}" x2="{R}" y2="{Y(v):.0f}" stroke="{LINE}" stroke-width="2"/>'); b.append(T_(L-14,Y(v)+9,l,26,SOFT,'end'))
for k,t in enumerate(ts):
    if ym[t][1]==1: b.append(T_(X(k),BOT+40,str(ym[t][0]),26,SOFT,'middle'))
b.append(f'<line x1="{L}" y1="{BOT}" x2="{R}" y2="{BOT}" stroke="{NAVY}" stroke-width="3"/>')
ser=[('股價',PA[:,j],NAVY,6),('近 4 季 EPS',TTM,TEAL,5),('近 12 月營收',R12,GOLDD,5)]
ends=[]
for lab,s,col,w in ser:
    b.append(poly([(X(k),Y(s[t]/s[t0])) for k,t in enumerate(ts)],col,w)); ends.append((Y(s[ts[-1]]/s[t0]),f'{lab} {s[ts[-1]]/s[t0]:.1f} 倍',col))
ends.sort(); 
for i,(yy,txt,col) in enumerate(ends):
    yy=max(yy,ends[i-1][0]+36) if i else yy; ends[i]=(yy,txt,col); b.append(T_(R+14,yy+9,txt,26,col,'start',700))
b.append(legend([('股價（還原）',NAVY,''),('近 4 季 EPS',TEAL,''),('近 12 月營收',GOLDD,'')],L,26))
sc=f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">{"".join(b)}</svg>'
write('m-story',f'''<section id="m-story">
<p class="eye">奇鋐 ｜ 故事</p>
<h2>2023～2026：營收、EPS、股價一起往上</h2>
{sc}
<div class="key" style="margin-top:8px"><p class="txt" style="font-size:28px"><span class="b">數字：</span>EPS 2024 年 {e24:.2f} 元 → 2025 年 {e25:.2f} 元，2026 年預估 {C26:.2f} 元；營收 2025 年 {f0(rv25)} 億（{sg((rv25/rv24-1)*100)}%）。三個燈同時亮，正是右側條件最擅長抓的行情。</p></div>
<p class="src">2023/01＝1 倍，對數刻度；最後一點為 2026/12/07。EPS 只用當時已公布的財報；營收為公開資訊觀測站月營收；2026 年預估為分析師共識中位數。教學舉例，非買賣建議。</p>
<aside>約 2 分鐘。三條線都以 2023 年 1 月為 1 倍。營收和 EPS 這三年都成長好幾倍，股價跟著走，而且漲得更多，代表市場也願意給更高的本益比。跟估值章節的聯發科不一樣，奇鋐不是只有故事，數字一直在兌現，右側的三個條件就會亮。接下來看條件實際怎麼進出。</aside>
</section>
''')

# ---- m-rule ----
trades=[((2021,6),(2021,12),'營收連 2 月減速'),((2022,7),(2023,3),'營收連 2 月減速'),((2023,9),(2024,6),'營收連 2 月減速'),((2024,8),(2026,6),'營收連 2 月減速'),((2026,8),(2026,10),'營收連 2 月減速'),((2026,11),(2026,12),'持有中')]
rows='';tot=it=1
for a,c,why in trades:
    r,ir=ret(a,c); tot*=1+r/100; it*=1+ir/100; big=r>100
    w=lambda s:'<b>'+s+'</b>' if big else s
    cl=' class="pos"' if r>0 else ' class="neg"'
    rows+=f'<tr{" style=\"background:#F3E6C8\"" if big else ""}><td>{w("%d/%02d"%a)}</td><td>{w("12/07" if why=="持有中" else "%d/%02d"%c)}</td><td style="text-align:right"{cl}>{w(sg(r,0)+"%")}</td><td style="text-align:right">{w(sg(ir,0)+"%")}</td><td>{w(why)}</td></tr>'
write('m-rule',f'''<section id="m-rule">
<p class="eye">奇鋐 ｜ 右側規則</p>
<h2>兩大段不是事後挑的：規則先定好，2020 年起照做</h2>
<div class="row">
<div class="card" style="flex:0.85;padding:24px 30px"><p class="tag">每月底檢查</p><p class="txt" style="font-size:calc(28px * var(--f))"><b>買進：</b>三個條件同時成立<br>① 近 3 月營收合計創 24 個月新高<br>② EPS 預估比 6 個月前上修 ≥ 3%<br>③ 股價比 6 個月前高<br><b>賣出：</b>營收連 2 個月減速，或預估比 6 個月前下修超過 10%</p></div>
<div style="flex:1.15">
<table>
<tr><th style="width:17%">買進</th><th style="width:17%">賣出</th><th style="width:15%;text-align:right">報酬</th><th style="width:17%;text-align:right">同期大盤</th><th style="width:34%">賣出原因</th></tr>
{rows}
</table>
</div>
</div>
<div class="key"><p class="txt"><span class="b">結果：</span>6 筆交易，4 筆賺、2 筆賠；全部接起來是 {tot:.1f} 倍，同期大盤 {it:.1f} 倍。「兩大段」就是其中報酬最大的兩筆（底色）。</p></div>
<p class="src">月底還原收盤價；同期大盤＝含息報酬指數。預估在 1～6 月看今年、7～12 月看明年。最後一筆以 2026/12/07 計。教學舉例，非買賣建議。</p>
<aside>約 2 分鐘。前一頁的兩大段是怎麼來的？不是看著圖挑的，而是把選股章節的規則，從 2020 年起每個月底機械式地套用在奇鋐上。買進要三個條件同時成立；賣出看營收是否連續 2 個月減速，或預估大幅下修。結果一共 6 筆交易，4 賺 2 賠，其中兩筆特別大，就是圖上的兩大段。下一頁說明「營收減速」到底是什麼意思。</aside>
</section>
''')

# ---- m-decel ----
rt=[t for t in range(T) if ym[t]>=(2024,8)]  # check month t -> revenue month t-1
lab=lambda t:(ym[t][0],ym[t][1]-1) if ym[t][1]>1 else (ym[t][0]-1,12)
W,H=1664,450; L,R,TOP,BOT=110,1560,60,390
X=lambda k:L+(R-L)*k/(len(rt)-1); Y=lambda v:BOT-(BOT-TOP)*v/160
b=[]
for v in (0,40,80,120,160):
    b.append(f'<line x1="{L}" y1="{Y(v):.0f}" x2="{R}" y2="{Y(v):.0f}" stroke="{LINE}" stroke-width="2"/>'); b.append(T_(L-14,Y(v)+9,f'{v}%',26,SOFT,'end'))
for k,t in enumerate(rt):
    y,m=lab(t)
    if m in (1,7): b.append(T_(X(k),BOT+40,f'{y}/{m:02d}',26,SOFT,'middle'))
ks=[k for k,t in enumerate(rt) if lab(t)>=(2026,4)]
x1,x2=X(ks[0])-12,X(ks[-1])+12
b.append(f'<rect x="{x1:.0f}" y="{TOP}" width="{x2-x1:.0f}" height="{BOT-TOP}" fill="{RED}" opacity=".08"/>')
b.append(T_((x1+x2)/2,TOP+34,'近 3 月 ＜ 近 12 月＝減速',28,RED,'middle',700))
b.append(poly([(X(k),Y(RYOY[t,j])) for k,t in enumerate(rt)],GRAY,3))
b.append(poly([(X(k),Y((Y3[t,j]-ACC[t,j])*100)) for k,t in enumerate(rt)],GOLDD,5))
b.append(poly([(X(k),Y(Y3[t,j]*100)) for k,t in enumerate(rt)],NAVY,6))
b.append(f'<line x1="{L}" y1="{BOT}" x2="{R}" y2="{BOT}" stroke="{NAVY}" stroke-width="3"/>')
kj=[k for k,t in enumerate(rt) if lab(t)==(2026,6)][0]; tj=rt[kj]
b.append(f'<circle cx="{X(kj):.0f}" cy="{Y(RYOY[tj,j]):.0f}" r="9" fill="{GRAY}"/>')
b.append(T_(X(kj),Y(RYOY[tj,j])+44,f'6 月單月 {sg(RYOY[tj,j],0)}%',26,SOFT,'middle',700))
b.append(legend([('近 3 月年增',NAVY,''),('近 12 月年增',GOLDD,''),('單月年增',GRAY,'')],L,26))
dc=f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">{"".join(b)}</svg>'
ta,tb=t_(2026,5),t_(2026,6)
write('m-decel',f'''<section id="m-decel">
<p class="eye">奇鋐 ｜ 營收減速</p>
<h2>營收減速＝成長變慢，不是營收變少</h2>
{dc}
<div class="row" style="margin-top:8px">
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:28px"><span class="b">定義：</span>近 3 月營收年增率 ＜ 近 12 月營收年增率。營收還在成長，但比過去一年慢。</p></div>
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:28px"><span class="b">2026/06 底賣出：</span>4 月 {sg(Y3[ta,j]*100,0)}% ＜ {sg((Y3[ta,j]-ACC[ta,j])*100,0)}%、5 月 {sg(Y3[tb,j]*100,0)}% ＜ {sg((Y3[tb,j]-ACC[tb,j])*100,0)}%，連 2 個月。</p></div>
</div>
<p class="src">橫軸為營收月份。月底檢查時用上個月的營收（每月 10 日前公布）：6 月底的判斷，用的是 4、5 月營收。資料：公開資訊觀測站月營收。</p>
<aside>約 2 分鐘。很多人看到「營收減速」會以為營收變少，其實不是。6 月單月營收 176 億，比去年同期多 66%，還在成長；但過去 12 個月平均成長約 100%，最近 3 個月只剩 66～80%，成長在變慢，這就叫減速。藍線掉到金線下面，就是減速。條件在 6 月底檢查時，看到 4 月、5 月營收都已經減速，連續 2 個月，所以賣出。之後成長率一路從 100% 降到 40% 左右，股價也從 9 月高點回落。</aside>
</section>
''')

# ---- m-right tables ----
def sig2(y,m,note,hl=False,label=None):
    t=t_(y,m); y12=(Y3[t,j]-ACC[t,j])*100
    cells=[label or f'{y}/{m:02d}',f0(PA[t,j]),'是' if NH[t,j]==1 else '否',sg(R6[t,j]*100,0)+'%',sg(P6[t,j]*100)+'%',f'{sg(Y3[t,j]*100,0)}% / {sg(y12,0)}%',note]
    al=['','right','center','right','right','right','right']
    w=lambda c:'<b>'+c+'</b>' if hl else c
    return f'<tr{" style=\"background:#F3E6C8\"" if hl else ""}>'+''.join(f'<td style="text-align:{a}">{w(c)}</td>' if a else f'<td>{w(c)}</td>' for c,a in zip(cells,al))+'</tr>'
HEAD='<tr><th style="width:11%">月底</th><th style="width:10%;text-align:right">還原股價</th><th style="width:12%;text-align:center">營收 2 年新高</th><th style="width:10%;text-align:right">預估上修</th><th style="width:12%;text-align:right">股價 vs 6 月前</th><th style="width:19%;text-align:right">營收年增 3 月 / 12 月</th><th style="width:26%;text-align:right">結果</th></tr>'
for fn,pairs in [('m-right1',[(2024,7,'不符：營收未新高',False,None),(2024,8,'三個都符合：買進',True,None),(2025,3,'股價跌，營收加速：續抱',False,None),(2026,5,'減速第 1 個月',False,None),(2026,6,'連 2 月減速：賣出',True,None)]),
                 ('m-right2',[(2026,8,'三個都符合：買進',False,None),(2026,9,'減速第 1 個月',False,None),(2026,10,f'連 2 月減速：賣出（{sg(r3,1)}%）',True,None),(2026,11,'又符合：買進',False,None),(2026,12,f'持有中（{sg(r4,1)}%）',True,'12/07')])]:
    s=open(OUT+fn+'.html').read()
    s=re.sub(r'<table>.*?</table>','<table>\n'+HEAD+'\n'+'\n'.join(sig2(*p) for p in pairs)+'\n</table>',s,flags=re.S)
    s=re.sub(r' style="--f:[0-9.]*"','',s,count=1)
    open(OUT+fn+'.html','w').write(s)
s=open(OUT+'m-right1.html').read()
s=re.sub(r'<p class="src">.*?</p>','<p class="src">月底還原收盤價；營收用上個月（每月 10 日前公布）。營收年增 3 月 / 12 月：近 3 月年增率比近 12 月低，就是減速（見上一頁）。賣出規則第 3 週詳細說明。</p>',s,flags=re.S)
open(OUT+'m-right1.html','w').write(s)
s=open(OUT+'m-right2.html').read()
s=re.sub(r'<div class="key">.*?</div>',f'<div class="key"><p class="txt"><span class="b">哪裡在減速：</span>8 月起營收年增還有 40～60%，但都低於近 12 月的 70～95%，成長一直在變慢。三個條件只看「創新高、有上修、有上漲」，沒看加速，所以會在減速時買進，很快又賣出。兩次小賠，是抓到前面 {sg(r2)}% 的成本。</p></div>',s,flags=re.S)
s=re.sub(r'<p class="src">.*?</p>','<p class="src">月底還原收盤價；營收用上個月。12/07 用 11 月營收；若 12 月營收仍減速，就是連 2 月減速，要賣出。教學舉例，非買賣建議。</p>',s,flags=re.S)
open(OUT+'m-right2.html','w').write(s)

# ---- m-left ----
def lrow(y,m,note,hl=False,label=None):
    t=t_(y,m); a,bb=Y3[t,j]*100,R6[t,j]*100
    g=['不通過','警示','通過'][int(a>=0)+int(bb>=0)]
    h=min(12,T-1-t); ex=((PA[t+h,j]/PA[t,j])-(I[t+h]/I[t]))*100
    out=note if note else sg(ex,0)
    cls='' if note else (' class="pos"' if ex>=0 else ' class="neg"')
    w=lambda s:'<b>'+s+'</b>' if hl else s
    return f'<tr{" style=\"background:#F3E6C8\"" if hl else ""}><td>{w(label or f"{y}/{m:02d}")}</td><td style="text-align:right">{w(sg(DD[t,j]*100,0)+"%")}</td><td style="text-align:right">{w(sg(a,0)+"%")}</td><td style="text-align:right">{w(sg(bb,0)+"%")}</td><td style="text-align:center">{w(g)}</td><td style="text-align:right"{cls}>{w(out)}</td></tr>'
write('m-left',f'''<section id="m-left">
<p class="eye">奇鋐 ｜ 左側</p>
<h2>把奇鋐當核心持股：基本面沒壞的下跌，越跌越加碼</h2>
<div class="grid3">
<div class="card" style="padding:18px 24px"><p class="tag">通過＝兩項都沒壞</p><p class="txt" style="font-size:calc(26px * var(--f))">近 3 月營收年增 ≥ 0，預估 ≥ 6 個月前：可以照計畫加碼。</p></div>
<div class="card" style="padding:18px 24px"><p class="tag">警示＝一項壞了</p><p class="txt" style="font-size:calc(26px * var(--f))">先不加碼、繼續持有，下個月再查一次。</p></div>
<div class="card" style="padding:18px 24px"><p class="tag">不通過＝兩項都壞</p><p class="txt" style="font-size:calc(26px * var(--f))">不加碼，回頭檢查當初看好的理由還在不在。</p></div>
</div>
<table style="margin-top:16px">
<tr><th style="width:15%">月底</th><th style="width:15%;text-align:right">從高點跌</th><th style="width:16%;text-align:right">營收年增</th><th style="width:18%;text-align:right">預估 vs 6 月前</th><th style="width:12%;text-align:center">護欄</th><th style="width:24%;text-align:right">之後 12 月贏大盤</th></tr>
{lrow(2020,2,None)}
{lrow(2022,6,'7 月轉通過')}
{lrow(2024,8,None)}
{lrow(2025,3,None,True)}
{lrow(2026,12,'現在，結果未知',False,'2026/12/07')}
</table>
<div class="key" style="margin-top:16px"><p class="txt"><span class="b">讀法：</span>護欄只擋「基本面壞掉的下跌」。2024/08 起一路跌到 −40%，營收和預估每個月都沒壞，護欄每月通過，越跌越加碼，之後大賺。（營收年增＝近 3 月合計；贏大盤單位：百分點）</p></div>
<aside>約 3 分鐘。左側的護欄，是核心持股下跌、想加碼之前的檢查，只看兩個數字：近 3 個月營收年增率有沒有轉負，EPS 預估有沒有比 6 個月前低。兩項都沒壞是通過，可以加碼；一項壞是警示，先不加碼、繼續持有；兩項都壞是不通過，不加碼。護欄不是叫你賣，是決定要不要加碼。奇鋐 2020 年和 2022 年兩次是警示，沒有加碼，但原本的持股照抱，之後也漲回來。最值得看的是 2024 年 8 月到 2025 年 3 月：股價從高點跌了 40%，但營收和預估每個月都還在變好，護欄每個月都通過，越跌越買，之後一年大幅贏大盤。現在又跌 25%，護欄通過，但營收在減速，要搭配下一頁的質化里程碑一起判斷。</aside>
</section>
''')
print('done',tot,it)
