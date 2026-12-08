import sys;sys.path.insert(0,sys.argv[1])
from lib import *
import pickle
FAC=pickle.load(open(sys.argv[1]+'/fac.pkl','rb')); globals().update(FAC)
U=COV; H=12
PANIC=np.array([np.nanmean(DD[t][U[t]&np.isfinite(DD[t])]<=-0.2) if t>=12 else np.nan for t in range(T)])
EV=[];last={}
for t in range(12,T-H):
    for s in np.where(U[t]&(DD[t]<=-0.2)&(DD[t-1]>-0.2))[0]:
        if last.get(s,-99)>=t-6: continue
        last[s]=t; EV.append((t,s))
print('事件：分析師覆蓋股 首次跌破高點-20%，2018~2025/12，共',len(EV),'件；恐慌＝覆蓋股中>=40%回落>=20%')
def entry(t,s,how):
    for te in range(t,min(t+13,T-H)):
        if how(te,s): return te
    return None
def rep(title,evs,how=lambda te,s:True):
    xs=[];w=[];dp=[];ys=[]
    for t,s in evs:
        te=entry(t,s,how)
        if te is None: continue
        r=PA[te+H,s]/PA[te,s]-1
        if not np.isfinite(r): continue
        xs.append(r-IF[H][te]);w.append(te-t);dp.append(PA[te,s]/PA[t,s]-1);ys.append(ym[te][0])
    if len(xs)<20: print('%-40s 樣本少(%d)'%(title,len(xs)));return
    xs=np.array(xs);ys=np.array(ys)
    md=lambda m: '%+5.1f'%(np.median(xs[m])*100) if m.sum()>=10 else '  n/a'
    print('%-40s n=%4d(觸發%3.0f%%) 超額中位%+6.1f 贏大盤%3.0f%%｜等%.1f月 價差%+5.1f%%｜≤2020 %s 21-22 %s ≥2023 %s'%(title,len(xs),len(xs)/len(evs)*100,np.median(xs)*100,(xs>0).mean()*100,np.mean(w),np.median(dp)*100,md(ys<=2020),md((ys>=2021)&(ys<=2022)),md(ys>=2023)))
print('\n=== A. 選股（跌破當月立刻買，持有12個月，對含息大盤）')
rep('全部',EV)
P=lambda e:PANIC[e[0]]>=0.4
for nm,f in (('恐慌',P),('非恐慌',lambda e:not P(e)),
             ('營收加速>0（跌的時候營收在加速）',lambda e:ACC[e]>0),('營收加速<0',lambda e:ACC[e]<0),
             ('近3月營收YoY>0',lambda e:Y3[e]>0),('近3月營收YoY<0',lambda e:Y3[e]<0),
             ('毛利率年增>0',lambda e:GMy[e]>0),('毛利率年減',lambda e:GMy[e]<0),
             ('存貨天數年減',lambda e:INVy[e]<0),('存貨天數年增',lambda e:INVy[e]>0),
             ('外資3月賣超',lambda e:FOR3[e]<0),('外資3月買超',lambda e:FOR3[e]>0),
             ('預估R6下修>10%',lambda e:R6[e]<=-0.1),
             ('非恐慌＋營收減速＋下修',lambda e:(not P(e)) and ACC[e]<0 and R6[e]<=-0.03),
             ('恐慌＋營收加速>0',lambda e:P(e) and ACC[e]>0),
             ('非恐慌＋營收加速>0＋毛利率年增',lambda e:(not P(e)) and ACC[e]>0 and GMy[e]>0)):
    rep(nm,[e for e in EV if f(e)])
print('\n=== B. 買點（跌破後12個月內等訊號）')
rb=lambda te,s: PA[te,s]>=1.10*np.nanmin(PA[max(te-3,0):te,s]) if te>0 else False
ways={'1 立刻':lambda te,s:True,
 '2 反彈>=10%（舊最佳）':rb,
 '3 營收加速轉正(ACC>0)':lambda te,s:ACC[te,s]>0,
 '4 營收YoY連續改善(Y3較3月前升)':lambda te,s:Y3acc[te,s]>0,
 '5 3月營收創24月新高':lambda te,s:NH[te,s]==1,
 '6 毛利率季增>0':lambda te,s:GMq[te,s]>0,
 '7 外資3月轉買超':lambda te,s:FOR3[te,s]>0,
 '8 營收加速轉正＋反彈>=10%':lambda te,s:ACC[te,s]>0 and rb(te,s),
 '9 營收加速轉正＋外資買超':lambda te,s:ACC[te,s]>0 and FOR3[te,s]>0,
 '10 營收加速轉正＋預估不再下修':lambda te,s:ACC[te,s]>0 and R3[te,s]>=0,
 '11 營收創新高＋反彈>=10%':lambda te,s:NH[te,s]==1 and rb(te,s)}
for grp,evs in (('全部',EV),('恐慌',[e for e in EV if P(e)]),('非恐慌',[e for e in EV if not P(e)])):
    print('\n--',grp)
    for nm,f in ways.items(): rep(nm,evs,f)
