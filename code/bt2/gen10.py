import sys,math,json
B='/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/'
_skip=lambda *a:None  # q-lead 已刪除；q-est-ex 改為手寫 HTML（共識拆解版）
src=open(B+'charts/gen5.py').read(); exec(src[:src.index("write('d-mtk'")])
GRAY='#9AA3AF'
def legend(items,x,y):
    out=[];cx=x
    for lab,col in items:
        out.append(f'<line x1="{cx}" y1="{y-9}" x2="{cx+44}" y2="{y-9}" stroke="{col}" stroke-width="6"/>')
        out.append(T_(cx+54,y,lab,26,SOFT)); cx+=54+len(lab)*26+50
    return ''.join(out)
k=codes.index('2330')
def ttm(t,jj):
    q=QIDX[t]; return QE[q-3:q+1,jj].sum() if q>=3 else float('nan')
# ---------- q-long: TSMC 2017/09..now ----------
ts=[t for t in range(T) if QIDX[t]>=3]; t0=ts[0]; tl=T-1; print('start',ym[t0])
pa=[PA[t,k]/PA[t0,k] for t in ts]; ep=[ttm(t,k)/ttm(t0,k) for t in ts]
W,H=1664,420; L,R,TOP,BOT=110,1390,50,360
lo,hi=math.log(0.7),math.log(20)
X=lambda i:L+(R-L)*i/(len(ts)-1); Y=lambda v:BOT-(BOT-TOP)*(math.log(v)-lo)/(hi-lo)
b=[legend([('股價（還原）',NAVY),('近 4 季 EPS',TEAL)],L,24)]
for v,l in ((1,'1 倍'),(3,'3 倍'),(10,'10 倍')):
    b.append(f'<line x1="{L}" y1="{Y(v):.0f}" x2="{R}" y2="{Y(v):.0f}" stroke="{LINE}" stroke-width="2"/>'); b.append(T_(L-14,Y(v)+9,l,26,SOFT,'end'))
for i,t in enumerate(ts):
    if ym[t][1]==1 and ym[t][0]%2==0: b.append(T_(X(i),BOT+40,str(ym[t][0]),26,SOFT,'middle'))
b.append(f'<line x1="{L}" y1="{BOT}" x2="{R}" y2="{BOT}" stroke="{NAVY}" stroke-width="3"/>')
ia,ib=ts.index(t_(2023,5)),ts.index(t_(2024,4)); xa,xb=X(ia),X(ib)
b.append(f'<rect x="{xa:.0f}" y="{TOP}" width="{xb-xa:.0f}" height="{BOT-TOP}" fill="{GOLD}" opacity="0.28"/>')
b.append(f'<rect x="{xa:.0f}" y="{TOP}" width="{xb-xa:.0f}" height="{BOT-TOP}" fill="none" stroke="{GOLDD}" stroke-width="3" stroke-dasharray="8 6"/>')
b.append(T_((xa+xb)/2,TOP-12,'A',34,GOLDD,'middle',700))
b.append(T_(xb+12,Y(ep[ib])+56,'EPS 先降 −18%',28,TEAL,'start',700))
b.append(T_(xa-14,Y(pa[ia])-46,'股價先漲 +42%',28,NAVY,'end',700))
b.append(poly([(X(i),Y(v)) for i,v in enumerate(ep)],TEAL,6)); b.append(poly([(X(i),Y(v)) for i,v in enumerate(pa)],NAVY,5))
b.append(T_(R+14,Y(pa[-1])+10,f'股價 {pa[-1]:.1f} 倍',28,NAVY,'start',700)); b.append(T_(R+14,Y(ep[-1])+10,f'EPS {ep[-1]:.1f} 倍',28,TEAL,'start',700))
svg1=f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">{"".join(b)}</svg>'
eA=(ttm(t_(2024,4),k)/ttm(t_(2023,5),k)-1)*100; pA=(PU[t_(2024,4),k]/PU[t_(2023,5),k]-1)*100; sgA=lambda v:('+' if v>=0 else '−')+f'{abs(v):.0f}'
e0,e1=ttm(t0,k),ttm(tl,k); pe0,pe1=PU[t0,k]/e0,PU[tl,k]/e1
print('long',pa[-1],ep[-1],e0,e1,pe0,pe1,PU[t0,k],PU[tl,k])
write('q-long',f'''<section id="q-long">
<p class="eye">量化分析 ｜ 為什麼看 EPS</p>
<h2>台積電：股價長期跟著 EPS 走，但會先反映</h2>
{svg1}
<div class="row" style="margin-top:12px">
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:calc(28px * var(--f))"><span class="b">長期：</span>EPS {ep[-1]:.1f} 倍，股價 {pa[-1]:.1f} 倍。</p></div>
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:calc(28px * var(--f))"><span class="b" style="color:{GOLDD}">A 區間：</span>EPS {sgA(eA)}%，股價先 {sgA(pA)}%。</p></div>
</div>
<p class="src">2017/11＝1 倍，對數刻度。股價為月底還原收盤價（含息）；A 區間＝2023/05～2024/04，漲跌用未還原股價。股價多於 EPS 的部分，來自配息與本益比 {pe0:.0f} → {pe1:.0f} 倍，最後一點 2026/12/07；EPS 為當時已公布的近 4 季合計。本益比＝未還原股價 ÷ 近 4 季 EPS。教學舉例，非買賣建議。</p>
<aside>約 2 分鐘。為什麼量化分析的核心是 EPS？看台積電近 9 年：近 4 季 EPS 從 {e0:.1f} 元成長到 {e1:.1f} 元，約 {ep[-1]:.0f} 倍；股價（含配息）也大致沿著 EPS 往上走。中間差距有兩個來源：還原股價包含配息，以及市場給的本益比從 {pe0:.0f} 倍提高到 {pe1:.0f} 倍。長期而言，股價的方向由 EPS 決定。但看金色的 A 區間：2023 年 5 月到 2024 年 4 月，近 4 季 EPS 因為景氣下滑反而減少約 18%，股價卻先漲了約 42%，市場已經在反映 2024 年之後的 AI 需求；EPS 要到 2024 年下半年才跟上。股價看的是未來，所以接下來要看的是「預估 EPS」。</aside>
</section>
''')
# ---------- q-lead: TSMC 2021/06..2024/06 ----------
ts=[t for t in range(T) if (2021,6)<=ym[t]<=(2024,6)]; t0=ts[0]
pu=[PU[t,k] for t in ts]; ep=[ttm(t,k) for t in ts]
W,H=1664,430; L,R,TOP,BOT=110,1420,50,370
plo,phi=300,1000; elo,ehi=15,50
X=lambda i:L+(R-L)*i/(len(ts)-1)
YP=lambda v:BOT-(BOT-TOP)*(math.log(v)-math.log(plo))/(math.log(phi)-math.log(plo))
YE=lambda v:BOT-(BOT-TOP)*(math.log(v)-math.log(elo))/(math.log(ehi)-math.log(elo))
b=[legend([('股價（左軸，元）',NAVY),('近 4 季 EPS（右軸，元）',TEAL)],L,24)]
for v in (400,600,900):
    b.append(f'<line x1="{L}" y1="{YP(v):.0f}" x2="{R}" y2="{YP(v):.0f}" stroke="{LINE}" stroke-width="2"/>'); b.append(T_(L-14,YP(v)+9,str(v),26,SOFT,'end'))
for v in (20,30,40): b.append(T_(R+14,YE(v)+9,str(v),26,TEAL,'start'))
K=lambda y,m:ts.index(t_(y,m))
def band(a,c,col,lab):
    x1,x2=X(K(*a)),X(K(*c)); b.append(f'<rect x="{x1:.0f}" y="{TOP}" width="{x2-x1:.0f}" height="{BOT-TOP}" fill="{col}" opacity="0.12"/>'); b.append(T_((x1+x2)/2,TOP+34,lab,28,col,'middle',700))
band((2022,1),(2022,10),RED,'股價先跌'); band((2023,5),(2024,4),TEAL,'股價先漲')
for i,t in enumerate(ts):
    if ym[t][1]==1: b.append(T_(X(i),BOT+40,str(ym[t][0]),26,SOFT,'middle'))
b.append(f'<line x1="{L}" y1="{BOT}" x2="{R}" y2="{BOT}" stroke="{NAVY}" stroke-width="3"/>')
b.append(poly([(X(i),YE(v)) for i,v in enumerate(ep)],TEAL,6)); b.append(poly([(X(i),YP(v)) for i,v in enumerate(pu)],NAVY,5))
svg2=f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">{"".join(b)}</svg>'
p1=(PU[t_(2022,10),k]/PU[t_(2022,1),k]-1)*100; e1_=(ttm(t_(2022,10),k)/ttm(t_(2022,1),k)-1)*100
p2=(PU[t_(2024,4),k]/PU[t_(2023,5),k]-1)*100; e2_=(ttm(t_(2024,4),k)/ttm(t_(2023,5),k)-1)*100
print('lead',p1,e1_,p2,e2_)
sg=lambda v:('+' if v>=0 else '−')+f'{abs(v):.0f}'
_skip('q-lead',f'''<section id="q-lead">
<p class="eye">量化分析 ｜ 股價會先反應</p>
<h2>台積電：短期股價跑在 EPS 前面，所以要看「預估 EPS」</h2>
{svg2}
<div class="row" style="margin-top:12px">
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:calc(28px * var(--f))"><span class="b" style="color:{RED}">2022/01～10：</span>EPS {sg(e1_)}%，股價卻 {sg(p1)}%。</p></div>
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:calc(28px * var(--f))"><span class="b" style="color:{TEAL}">2023/05～2024/04：</span>EPS {sg(e2_)}%，股價卻 {sg(p2)}%。</p></div>
</div>
<p class="src">台積電月底收盤價（未還原）；近 4 季 EPS 為當時已公布的財報。對數刻度。教學舉例，非買賣建議。</p>
<aside>約 2 分鐘。短期就不一樣了。2022 年台積電的 EPS 一直創新高，股價卻跌了將近四成，因為市場已經在擔心 2023 年景氣下滑。2023 年 EPS 真的衰退，股價反而大漲，因為市場開始反映 2024 年以後的 AI 需求。股價看的是未來，已經公布的 EPS 是過去式。所以我們要看的是「預估 EPS」，也就是分析師對未來一年獲利的估計。下兩頁說明預估是怎麼做出來的。</aside>
</section>
''')
# ---------- q-est-how ----------
write('q-est-how','''<section id="q-est-how">
<p class="eye">量化分析 ｜ 預估 EPS 怎麼來</p>
<h2>預估 EPS：把損益表往未來推一年</h2>
<div class="row" style="align-items:stretch">
<div style="flex:1;display:flex;flex-direction:column;gap:14px">
<div class="card" style="padding:18px 26px"><p class="tag">量化：過去的財報</p><p class="txt">月營收、毛利率、費用率的趨勢</p></div>
<div class="card" style="padding:18px 26px"><p class="tag">法說會、公司拜訪</p><p class="txt">訂單、產能、毛利率指引</p></div>
<div class="card" style="padding:18px 26px"><p class="tag">質化：產業趨勢</p><p class="txt">需求、價格、競爭對手</p></div>
</div>
<div style="flex:0 0 60px;display:flex;align-items:center;justify-content:center;font-size:calc(60px * var(--f));color:#8A5A10">→</div>
<div class="card hl" style="flex:1.1;padding:22px 30px"><p class="tag">假設未來一年</p>
<ol style="margin:0;padding-left:36px;font-size:calc(28px * var(--f));line-height:1.65;color:#4A5568"><li>營收成長多少</li><li>毛利率</li><li>營業費用率 → 營益率</li><li>業外、稅率</li><li>÷ 股數 ＝ <b>預估 EPS</b></li></ol></div>
<div style="flex:0 0 60px;display:flex;align-items:center;justify-content:center;font-size:calc(60px * var(--f));color:#8A5A10">→</div>
<div style="flex:0.9;display:flex;flex-direction:column;gap:14px">
<div class="card" style="padding:18px 26px"><p class="tag">共識預估</p><p class="txt">多位分析師預估的中位數</p></div>
<div class="card" style="padding:18px 26px"><p class="tag">上修、下修</p><p class="txt">新數字出來就更新假設</p></div>
</div>
</div>
<div class="key"><p class="txt"><span class="b">重點：</span>預估 EPS 就是一組假設；看懂假設，才知道上修、下修代表什麼。</p></div>
<aside>約 2 分鐘。分析師怎麼預估 EPS？其實就是把前面那張損益表往未來推一年。他們用三種資訊：過去的財報數字和趨勢；法說會和公司拜訪得到的訂單、產能、毛利率指引；以及對產業需求、價格、競爭的判斷，也就是質化分析。然後對營收成長、毛利率、費用率、業外和稅率做假設，一路算到 EPS。很多位分析師的預估取中位數，就是我們選股時用的共識預估。每次有新的月營收、季報或法說會，分析師就更新假設，這就是上修和下修。下一頁用奇鋐實際算一次。</aside>
</section>
''')
# ---------- q-est-ex: 3017 2027 ----------
fin=[r for r in json.load(open(B+'charts/t187ap06_L_ci.json')) if r['公司代號']=='3017'][0]
g=lambda k_:float(fin[k_])/1e5  # 千元 -> 億
rev,gp,ox,oi,nop,pt,tax,ni,nip,eps=[g(x) for x in ('營業收入','營業毛利（毛損）淨額','營業費用','營業利益（損失）','營業外收入及支出','稅前淨利（淨損）','所得稅費用（利益）','本期淨利（淨損）','淨利（淨損）歸屬於母公司業主')]+[float(fin['基本每股盈餘（元）'])]
sh=nip/eps  # 億股
j3=codes.index('3017'); r12=sum(REV[t_(2026,m),j3] for m in range(1,13))/1e5  # 2025/12..2026/11
GR,GM_,OXR,TAXR,PAR=0.40,0.33,0.05,tax/pt,nip/ni
R27=r12*(1+GR); OI27=R27*(GM_-OXR); NI27=OI27*(1-TAXR); NIP27=NI27*PAR; E27=NIP27/sh
cons=N[T-1,j3]
print('3017',rev,gp/rev,ox/rev,oi/rev,nop/rev,tax/pt,nip/ni,sh,r12,R27,OI27,NIP27,E27,cons)
f0=lambda v:f'{v:,.0f}'
dR=E27/(1+GR)*0.10; dM=R27*0.01*(1-TAXR)*PAR/sh
def row(a,b_,c,d,hl=False):
    s=' style="background:#F3E6C8"' if hl else ''
    return f'<tr{s}><td><b>{a}</b></td><td style="text-align:right">{b_}</td><td style="text-align:right">{c}</td><td>{d}</td></tr>'
tbl='<table><tr><th style="width:17%">步驟</th><th style="width:22%;text-align:right">實際（2026）</th><th style="width:21%;text-align:right">2027 假設</th><th style="width:40%">依據</th></tr>'+\
row('① 營收',f'近 12 月 {f0(r12)} 億',f'+40% → {f0(R27)} 億','月營收年增 62%，假設放慢')+\
row('② 毛利率',f'{gp/rev*100:.1f}%','33%','Q3 33.9%，水冷占比提高')+\
row('③ 營益率',f'{oi/rev*100:.1f}%',f'33% − 費用 5% ＝ 28%',f'費用率 {ox/rev*100:.1f}%')+\
row('④ 稅後歸母',f'稅 {TAXR*100:.0f}%、歸母 {PAR*100:.0f}%','照前三季',f'業外很小（{nop/rev*100:.1f}%），略過')+\
row('⑤ ÷ 股數',f'{sh:.2f} 億股',f'<b>EPS {E27:.0f} 元</b>',f'共識 {cons:.2f} 元',True)+'</table>'
_skip('q-est-ex',f'''<section id="q-est-ex">
<p class="eye">量化分析 ｜ 預估 EPS 範例</p>
<h2>自己算一次：奇鋐 2027 年 EPS</h2>
{tbl}
<div class="row" style="margin-top:20px">
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:calc(28px * var(--f))"><span class="b">比共識低：</span>代表分析師假設的成長或毛利率比我們高。</p></div>
<div class="key" style="flex:1;margin-top:0"><p class="txt" style="font-size:calc(28px * var(--f))"><span class="b">敏感度：</span>營收成長每多 10 個百分點，EPS 約 +{dR:.0f} 元；營益率每多 1 點，約 +{dM:.0f} 元。</p></div>
</div>
<p class="src">實際數字：證交所 OpenAPI 綜合損益表（2026 前三季）、公開資訊觀測站月營收（2025/12～2026/11）；股數＝歸屬母公司淨利 ÷ 基本 EPS。2027 假設為教學示範，不是預測。共識為分析師中位數（2026/12）。教學舉例，非買賣建議。</p>
<aside>約 3 分鐘。用奇鋐實際算一次。第一步營收：過去 12 個月約 {f0(r12)} 億，今年月營收年增約六成，我們假設明年放慢到 40%，約 {f0(R27)} 億。第二步毛利率：前三季 {gp/rev*100:.1f}%，第三季 33.9%，水冷產品占比提高，假設 33%。第三步扣掉約 5% 的營業費用，營益率 28%。第四步扣稅、扣掉非控制權益，比例照前三季。最後除以約 {sh:.1f} 億股，得到 EPS 約 {E27:.0f} 元。分析師共識是 {cons:.0f} 元，比我們高，代表他們假設的成長或毛利率更高。這就是預估的本質：一組假設。之後每個月的營收、每季的毛利率出來，就可以檢查假設有沒有實現；實際比假設好，預估就會上修。</aside>
</section>
''')
