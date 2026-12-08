import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('bt9.py').read())
import numpy as np
R1=rev(1)
# ---------- Test 1: 下修停止後再加碼 ----------
# event: stock first dips >=20% with R6<=-10% (下修中) at month t0; then look for "下修停止" within next 12 months
def eval_entry(h=12):
    res={}
    for nm in ('A 下修中立刻買','B 等3個月預估不再下修(R3>=0)','C 等預估連2月不再下修(R1>=0兩次)','D B+股價高於3個月前','E 從不等, 預估沒下修的才買(對照)'):
        res[nm]=[]
    last={}
    for t in range(12,T-h):
        for s in np.where(mask[t]&(DD[t]<=-0.2)&(R6[t]<=-0.10))[0]:
            if last.get(s,-99)>=t-12: continue   # one event per stock per 12m
            last[s]=t
            def rec(nm,te):
                if te is None or te>=T-h: return
                r=Pv[te+h,s]/Pv[te,s]-1
                if np.isnan(r): return
                res[nm].append((r,r-IF[h][te],F[h][te][mask[te]&~np.isnan(F[h][te])], te-t, Pv[te,s]/Pv[t,s]-1, te))
            rec('A 下修中立刻買',t)
            def first(cond):
                for te in range(t+1,min(t+13,T-h)):
                    if cond(te): return te
                return None
            rec('B 等3個月預估不再下修(R3>=0)',first(lambda te: R3[te,s]>=0))
            rec('C 等預估連2月不再下修(R1>=0兩次)',first(lambda te: R1[te,s]>=0 and R1[te-1,s]>=0))
            rec('D B+股價高於3個月前',first(lambda te: R3[te,s]>=0 and Pv[te,s]>Pv[te-3,s]))
    print('事件：股價回落>=20% 且 6個月預估下修>10%（同一檔12個月內只算一次）')
    print('%-30s %5s %8s %8s %9s %7s %8s %8s'%('進場方式','事件','中位報酬','對大盤超額','對一般股超額','贏大盤','平均等待','買點價差'))
    for nm,v in res.items():
        if not v: continue
        r=np.array([x[0] for x in v]); xi=np.array([x[1] for x in v]); xm=np.array([x[0]-np.median(x[2]) for x in v])
        w=np.array([x[3] for x in v]); dp=np.array([x[4] for x in v])
        print('%-30s %5d %7.1f%% %8.1f %9.1f %6.0f%% %6.1f月 %+7.1f%%'%(nm,len(v),np.median(r)*100,np.median(xi)*100,np.median(xm)*100,(xi>0).mean()*100,w.mean(),np.median(dp)*100))
    tot=len(res['A 下修中立刻買'])
    for nm in list(res)[1:4]: print('  %s：%d 件中 %d 件在12個月內等到訊號（%.0f%%）'%(nm,tot,len(res[nm]),len(res[nm])/tot*100))
    return res
res=eval_entry()
# by period for A vs B
for nm in ('A 下修中立刻買','B 等3個月預估不再下修(R3>=0)','D B+股價高於3個月前'):
    v=res[nm]; yrs=np.array([ym[x[5]][0] for x in v]); xm=np.array([x[0]-np.median(x[2]) for x in v])
    print(nm,'對一般股超額 2017-21: %+.1f  2022-26: %+.1f'%(np.median(xm[yrs<=2021])*100,np.median(xm[yrs>=2022])*100))
# ---------- Test 2: revision+momentum portfolio, monthly vs quarterly, lag ----------
print('\n== 預估上修≥10% 且 近6月股價漲，只做多等權；2019/01 起')
def strat2(u,h,cost,lag=0,start=24):
    eq=1;ie=1;per=[];n=[];prev=set();tc=[]
    Fh=fwd(h)
    for t in range(start,T-h,h):
        ts=t-lag
        ok=u[t]&~np.isnan(Fh[t])&(R6[ts]>=0.10)&(P6[ts]>0)
        cur=set(np.where(ok)[0])
        turn=1 if not prev else len(cur-prev)/max(len(cur),1)
        r=np.mean(np.clip(Fh[t][ok],-1,5))-cost*turn
        eq*=1+r; ie*=1+IF[h][t]; per.append(r-IF[h][t]); n.append(len(cur)); prev=cur; tc.append(turn)
    yrs=len(per)*h/12;per=np.array(per)
    mdd=0
    return '年化 %+.1f%% vs 大盤 %+.1f%%｜贏大盤期數 %.0f%%｜平均換手 %.0f%%｜持股 %d'%((eq**(1/yrs)-1)*100,(ie**(1/yrs)-1)*100,(per>0).mean()*100,np.mean(tc)*100,np.mean(n))
for nm,u in (('全市場',U),('前300檔',LG)):
    for h in (1,3):
        for lag in (0,1):
            print('%s 每%d個月換 訊號延遲%d月 成本0.6%%：'%(nm,h,lag),strat2(u,h,0.006,lag))
