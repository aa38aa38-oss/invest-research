import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('bt12.py').read())
import numpy as np
np.seterr(all='ignore')
PANIC=np.array([np.nanmean(DD[t][LG[t]&~np.isnan(DD[t])]<=-0.2) if t>=12 else np.nan for t in range(T)])
print('前300中 回落>=20% 的比例 >=40% 的月份:',[('%d/%02d'%ym[t]) for t in range(T) if PANIC[t]>=0.4])
H=12
def events(u,ddcut=-0.2):
    ev=[];last={}
    for t in range(12,T-H):
        for s in np.where(u[t]&(DD[t]<=ddcut)&(DD[t-1]>ddcut))[0]:
            if last.get(s,-99)>=t-6: continue
            last[s]=t; ev.append((t,s))
    return ev
EV=events(LG)
print('事件數(前300 首次回落>=20%)',len(EV))
def entry(t,s,how):
    for te in range(t,min(t+13,T-H)):
        if how(te,s): return te
    return None
def report(title,evs,how=lambda te,s:True):
    xs=[];xm=[];w=[];dp=[];ys=[]
    for t,s in evs:
        te=entry(t,s,how)
        if te is None: continue
        r=Pv[te+H,s]/Pv[te,s]-1
        if np.isnan(r): continue
        xs.append(r-IF[H][te]); xm.append(r-np.nanmedian(F[H][te][mask[te]])); w.append(te-t); dp.append(Pv[te,s]/Pv[t,s]-1); ys.append(ym[te][0])
    if len(xs)<20: print('%-44s 樣本少(%d)'%(title,len(xs)));return
    xs=np.array(xs);xm=np.array(xm);ys=np.array(ys)
    print('%-44s n=%4d(觸發%3.0f%%) 對大盤中位%+6.1f 贏大盤%3.0f%% 對一般股%+5.1f｜等待%.1f月 價差%+5.1f%%｜20前%+5.1f 21-22%+5.1f 23後%+5.1f'%(title,len(xs),len(xs)/len(evs)*100,np.median(xs)*100,(xs>0).mean()*100,np.median(xm)*100,np.mean(w),np.median(dp)*100,np.median(xs[ys<=2020])*100 if (ys<=2020).sum()>10 else np.nan,np.median(xs[(ys>=2021)&(ys<=2022)])*100 if ((ys>=2021)&(ys<=2022)).sum()>10 else np.nan,np.median(xs[ys>=2023])*100))
print('\n=== A. 選股：剛跌破 -20% 當月就買，看哪一類比較好')
report('全部',EV)
report('市場恐慌(前300有>=40%在回落>=20%)',[e for e in EV if PANIC[e[0]]>=0.4])
report('非恐慌(個股自己跌)',[e for e in EV if PANIC[e[0]]<0.4])
report('成長股',[e for e in EV if GROW[e]])
report('非成長股',[e for e in EV if not GROW[e]])
report('跌時 預估仍上修(R6>=+3%)',[e for e in EV if R6[e]>=0.03])
report('跌時 預估持平(±3%)',[e for e in EV if abs(R6[e])<0.03])
report('跌時 預估下修>10%',[e for e in EV if R6[e]<=-0.10])
report('明年預估成長>=15%',[e for e in EV if gf[e]>=0.15])
report('明年預估成長<0',[e for e in EV if gf[e]<0])
report('PE低於自身3年中位20%+',[e for e in EV if RELPE[e]<=-0.2])
report('PE高於自身3年中位',[e for e in EV if RELPE[e]>0])
report('跌前12月是強勢股(MOM>30%)',[e for e in EV if MOM[e]>0.3])
report('恐慌＋成長股',[e for e in EV if PANIC[e[0]]>=0.4 and GROW[e]])
report('非恐慌＋預估下修>10%',[e for e in EV if PANIC[e[0]]<0.4 and R6[e]<=-0.10])
print('\n=== B. 買點：從跌破 -20% 起，12 個月內等訊號（全部事件）')
TR=lambda te,s: np.nanmin(Pv[max(te-3,0):te+1,s])
ways={
 '1 立刻買':lambda te,s:True,
 '2 再跌到 -30% 才買':lambda te,s:DD[te,s]<=-0.30,
 '3 預估3個月不再下修(R3>=0)':lambda te,s:R3[te,s]>=0,
 '4 股價從近3月低點反彈>=10%':lambda te,s:Pv[te,s]>=1.10*np.nanmin(Pv[max(te-3,0):te,s]) if te>0 else False,
 '5 月線低點墊高(HL)':lambda te,s:HL[te,s],
 '6 預估不再下修＋反彈>=10%':lambda te,s:R3[te,s]>=0 and Pv[te,s]>=1.10*np.nanmin(Pv[max(te-3,0):te,s]),
 '7 預估上修(R3>=+3%)＋反彈>=10%':lambda te,s:R3[te,s]>=0.03 and Pv[te,s]>=1.10*np.nanmin(Pv[max(te-3,0):te,s]),
}
for nm,f in ways.items(): report(nm,EV,f)
print('\n=== C. 同樣的買點，只看成長股')
EVg=[e for e in EV if GROW[e]]
for nm,f in ways.items(): report(nm,EVg,f)
print('\n=== D. 同樣的買點，只看恐慌期')
EVp=[e for e in EV if PANIC[e[0]]>=0.4]
for nm,f in ways.items(): report(nm,EVp,f)
