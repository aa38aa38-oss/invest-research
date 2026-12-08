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
F2=pickle.load(open(sys.argv[1]+'/fac2.pkl','rb')); globals().update(F2)
P=lambda e:PANIC[e[0]]>=0.4
def fl(X,e,q,lo=True):
    t=e[0]; v=X[t][U[t]&np.isfinite(X[t])]; c=np.percentile(v,q); return X[e]<=c if lo else X[e]>=c
print('\n=== C. 用毛利率／營益率／存貨／外資／投信挑「跌下來的股票」（跌破-20%當月買，持有12月）')
rep('全部',EV)
for nm,f in (('跌時毛利率仍在近12季高檔(>=75%位置)',lambda e:GMpos[e]>=0.75),('跌時毛利率在近12季低檔(<=25%)',lambda e:GMpos[e]<=0.25),
             ('跌時營益率年增',lambda e:OPMy[e]>0),('跌時營益率年減',lambda e:OPMy[e]<0),
             ('跌時存貨天數在近12季高檔',lambda e:INVpos[e]>=0.75),('跌時存貨天數在低檔',lambda e:INVpos[e]<=0.25),
             ('外資3月賣超最重10%（恐慌拋售）',lambda e:fl(FOR3,e,10)),('外資3月賣超輕或買超',lambda e:FOR3[e]>-0.5),
             ('投信3月買超（跌時投信進場）',lambda e:TRU3[e]>0),('投信3月賣超',lambda e:TRU3[e]<0),
             ('恐慌＋毛利率高檔＋營益率年增',lambda e:P(e) and GMpos[e]>=0.75 and OPMy[e]>0)):
    rep(nm,[e for e in EV if f(e)])
rb=lambda te,s: PA[te,s]>=1.10*np.nanmin(PA[max(te-3,0):te,s]) if te>0 else False
print('\n=== D. 用這些資料當「買點」（跌破後12個月內等訊號）')
for grp,evs in (('全部',EV),('恐慌',[e for e in EV if P(e)])):
    print('--',grp)
    for nm,f in (('立刻',lambda te,s:True),('毛利率連2季上升',lambda te,s:GMq1[te,s]>0 and GMq2[te,s]>0),
                 ('營益率季增',lambda te,s:OPMq1[te,s]>0),('存貨天數季減',lambda te,s:INVq1[te,s]<0),
                 ('存貨天數連2季減',lambda te,s:INVq1[te,s]<0 and INVq2[te,s]<0),
                 ('外資當月轉買超(前3月賣)',lambda te,s:FOR[te,s]>0 and FOR3[te-1,s]<0),('投信當月買超',lambda te,s:TRU[te,s]>0),
                 ('毛利率連2季升＋反彈10%',lambda te,s:GMq1[te,s]>0 and GMq2[te,s]>0 and rb(te,s)),
                 ('存貨連2季減＋營收YoY改善＋反彈10%',lambda te,s:INVq1[te,s]<0 and INVq2[te,s]<0 and Y3acc[te,s]>0 and rb(te,s))):
        rep(nm,evs,f)
