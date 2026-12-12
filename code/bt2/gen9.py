import sys,math,re
B='/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/'
src=open(B+'charts/gen5.py').read(); exec(src[:src.index("write('d-mtk'")])
P=OUT
def hbar(rows,lw=760,W=1664,rh=66,vmin=None,vmax=None,fmt=lambda v:f'{v:+.1f}',extra=None):
    """rows: (label, value, color, bold, note)"""
    vals=[r[1] for r in rows]; vmin=min(0,min(vals)) if vmin is None else vmin; vmax=max(0,max(vals)) if vmax is None else vmax
    x0,x1=lw+20,W-(230 if extra else 140); sx=lambda v:x0+(x1-x0)*(v-vmin)/(vmax-vmin)
    H=rh*len(rows)+10; b=[]
    for i,(lab,v,col,bold,note) in enumerate(rows):
        y=i*rh+8; cy=y+rh/2
        b.append(T_(lw,cy+10,lab,30 if bold else 28,NAVY if bold else SOFT,'end',700 if bold else 400))
        a,c=sorted((sx(0),sx(v)))
        b.append(f'<rect x="{a:.0f}" y="{cy-min(40,rh-16)/2:.0f}" width="{max(c-a,3):.0f}" height="{min(40,rh-16)}" fill="{col}" rx="3"/>')
        if v>=0: b.append(T_(c+12,cy+10,fmt(v),30,col,'start',700))
        elif c-a>120: b.append(T_(a+12,cy+10,fmt(v),30,'#fff','start',700))
        else: b.append(T_(c+12,cy+10,fmt(v),30,col,'start',700))
        if extra: b.append(T_(W,cy+10,note,28,SOFT,'end'))
    b.append(f'<line x1="{sx(0):.0f}" y1="0" x2="{sx(0):.0f}" y2="{H}" stroke="{NAVY}" stroke-width="3"/>')
    if extra: b.append(T_(W,-2,extra,26,SOFT,'end'))
    top=30 if extra else 0
    return f'<svg viewBox="0 {-top} {W} {H+top}" width="100%" style="display:block">{"".join(b)}</svg>'
def swap_table(sid,svg):
    h=open(P+sid+'.html').read(); pat=r'<table[\s\S]*?</table>' if '<table' in h else r'<svg[\s\S]*?</svg>'; assert len(re.findall(pat,h))==1,sid
    h=re.sub(pat,lambda m:svg,h); open(P+sid+'.html','w').write(h)
G,Rr,Gr=TEAL,RED,'#9AA3AF'
pc=lambda v:G if v>0.3 else (Rr if v<0 else Gr)
# scr-factor
rows=[('營收創 24 個月新高',1.41,G,1,'t 4.7'),('營收加速',0.79,G,1,'t 4.9'),('分析師上修',0.99,G,1,'t 3.5'),
('外資近 3 月買超',0.76,Gr,0,'t 4.2'),('毛利率比去年同季高',0.45,Gr,0,'t 2.3'),('投信近 3 月買超',0.23,Gr,0,'t 1.1'),('存貨天數比去年少',-0.01,Rr,0,'t −0.1')]
swap_table('scr-factor',hbar(rows,lw=560,rh=54,fmt=lambda v:f'{v:+.2f}%'.replace('-','−'),extra='t 值'))
# scr-each
rows=[('三個都要',24.8,G,1,'約 27 檔'),('拿掉「股價向上」',18.7,Gr,0,'約 33 檔'),('拿掉「分析師上修」',14.4,Gr,0,'約 79 檔'),('營收新高改成營收加速',13.5,Gr,0,'約 59 檔')]
swap_table('scr-each',hbar(rows,lw=600,rh=64,fmt=lambda v:f'+{v:.1f}',extra='平均持有'))
# left-guard
rows=[('不看基本面，全部買',-8.0,Rr,0,'35%｜80 次'),('營收和預估都沒壞',2.1,G,1,'58%｜12 次'),('只有營收沒衰退',-1.4,Gr,0,'49%｜39 次'),('營收衰退',-21.8,Rr,0,'21%｜39 次'),('營收和預估都壞了',-21.8,Rr,0,'15%｜27 次')]
swap_table('left-guard',hbar(rows,lw=560,rh=56,fmt=lambda v:(f'+{v:.1f}' if v>0 else f'−{abs(v):.1f}'),extra='贏大盤比例｜次數'))
# v-cheap
rows=[('本益比最低 20%',-7.2,Rr,0,''),('本益比比自己低 20%',-4.6,Rr,0,''),('PEG 最低 20%',-4.9,Rr,0,''),('比自己低 20% ＋ 預估沒下修',1.0,Gr,0,''),('成長股 ＋ PEG &lt; 1 ＋ 上修 ≥ 3%',5.3,G,1,'')]
svg=hbar(rows,lw=700,rh=62,fmt=lambda v:(f'+{v:.1f}' if v>0 else f'−{abs(v):.1f}'))
svg=svg.replace('>−4.6<','>−3.8～−5.3<')
swap_table('v-cheap',svg)
import os
if os.environ.get('ONLY4'): sys.exit()
if os.environ.get('MVAL'): pass
# m-intro product mix
rows=[('散熱（氣冷、水冷）',62,G,1,'AI 晶片轉水冷'),('機殼',21,Gr,0,'AI 伺服器；H1 年增 134%'),('系統組裝',9,Gr,0,'伺服器專案'),('轉軸',8,Gr,0,'消費電子')]
svg=hbar(rows,lw=330,W=1000,rh=78,vmax=80,fmt=lambda v:f'{v:.0f}%')
h=open(P+'m-intro.html').read()
h=re.sub(r'<table[\s\S]*?</table>',lambda m:'<p style="font-size:28px;font-weight:700;color:#8A5A10;margin:0 0 4px">產品營收占比（2026Q2）</p>'+svg,h)
open(P+'m-intro.html','w').write(h)
# m-val: price vs next-year EPS consensus, 2024/08 = 1
ts=[t for t in range(T) if ym[t]>=(2024,8)]
W,H=1664,400; L,R,TOP,BOT=110,1380,30,340
lo,hi=math.log(0.8),math.log(8)
X=lambda k:L+(R-L)*k/(len(ts)-1); Y=lambda v:BOT-(BOT-TOP)*(math.log(v)-lo)/(hi-lo)
b=[]
for v,l in ((1,'1 倍'),(2,'2 倍'),(4,'4 倍')):
    b.append(f'<line x1="{L}" y1="{Y(v):.0f}" x2="{R}" y2="{Y(v):.0f}" stroke="{LINE}" stroke-width="2"/>'); b.append(T_(L-14,Y(v)+9,l,26,SOFT,'end'))
for k,t in enumerate(ts):
    if ym[t][1]==1: b.append(T_(X(k),BOT+40,str(ym[t][0]),26,SOFT,'middle'))
t0=ts[0]
ps=[PU[t,j]/PU[t0,j] for t in ts]; es=[N[t,j]/N[t0,j] for t in ts]
b.append(poly([(X(k),Y(v)) for k,v in enumerate(es)],TEAL,6)); b.append(poly([(X(k),Y(v)) for k,v in enumerate(ps)],NAVY,5))
b.append(T_(R+14,Y(es[-1])+10,f'明年預估 EPS {es[-1]:.1f} 倍',28,TEAL,'start',700))
b.append(T_(R+14,Y(ps[-1])+10,f'股價 {ps[-1]:.1f} 倍',28,NAVY,'start',700))
pe=lambda t:PU[t,j]/N[t,j]
for t,dy in ((t0,-24),(t_(2025,6),46),(t_(2026,6),-30)):
    k=ts.index(t); b.append(f'<circle cx="{X(k):.0f}" cy="{Y(ps[k]):.0f}" r="9" fill="{GOLDD}" stroke="#fff" stroke-width="3"/>')
    b.append(T_(X(k)+(10 if k==0 else 0),Y(ps[k])+dy,f'PE {pe(t):.1f}',28,GOLDD,'start' if k==0 else 'middle',700))
k=len(ts)-1; b.append(f'<circle cx="{X(k):.0f}" cy="{Y(ps[k]):.0f}" r="9" fill="{GOLDD}" stroke="#fff" stroke-width="3"/>'); b.append(T_(X(k),Y(ps[k])+44,f'PE {pe(ts[k]):.1f}',28,GOLDD,'middle',700))
svg=f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">{"".join(b)}</svg>'
print('PE',[round(pe(t),1) for t in (t0,t_(2025,6),t_(2026,6),ts[-1])],ps[-1],es[-1])
swap_table('m-val',svg)
