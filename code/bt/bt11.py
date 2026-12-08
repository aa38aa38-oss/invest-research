import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('bt9.py').read())
import numpy as np
np.seterr(all='ignore')
L12=lambda X: np.vstack([np.full((12,X.shape[1]),np.nan),X[:-12]])
g1=Cv/L12(Cv)-1
gf=np.where((Cv>0)&(Nv>0),Nv/Cv-1,np.nan)
FPE=np.where(Nv>0,Pv/Nv,np.nan)
EY=np.where(Nv>0,Nv/Pv,np.nan)
PEG=np.where(gf>=0.10,FPE/(gf*100),np.nan)
R6min=np.full(R6.shape,np.nan)
for t in range(6,T): R6min[t]=np.nanmin(R6[t-6:t],axis=0)
def top(X,u,t,q=80):
    v=X[t][u[t]&~np.isnan(X[t])]
    if len(v)<20: return np.zeros(X.shape[1],bool)
    return X[t]>=np.percentile(v,q)
def bot(X,u,t,q=20):
    v=X[t][u[t]&~np.isnan(X[t])]
    if len(v)<20: return np.zeros(X.shape[1],bool)
    return X[t]<=np.percentile(v,q)
S={
 '1 預估上修動能(R6前20%)':        lambda t,u: top(R6,u,t),
 '2 上修≥10%＋股價走強':           lambda t,u: (R6[t]>=0.10)&(P6[t]>0),
 '3 GARP：PEG最低20%(成長≥10%)':   lambda t,u: bot(PEG,u,t)&(gf[t]>=0.10),
 '4 低於自身3年PE中位＋未下修':    lambda t,u: (RELPE[t]<=-0.20)&(R6[t]>=0),
 '5 高盈餘殖利率前20%＋上修':       lambda t,u: top(EY,u,t)&(R6[t]>=0.03),
 '6 成長加速(明年成長>今年,≥15%)':  lambda t,u: (gf[t]>=0.15)&(gf[t]>g1[t])&(g1[t]>0)&(R6[t]>=0),
 '7 上修但股價未反映':              lambda t,u: (R6[t]>=0.10)&(P6[t]>=-0.10)&(P6[t]<=0.10),
 '8 成長股回檔＋預估未下修':        lambda t,u: GROW[t]&(DD[t]<=-0.15)&(R3[t]>=0),
 '9 左側：下修停止後買':            lambda t,u: (DD[t]<=-0.20)&(R6min[t]<=-0.10)&(R3[t]>=0),
}
START=36; H=3; COST=0.006
def run(f,u,lag=0,h=H):
    Fh=fwd(h); per=[];idx=[];n=[];tc=[];prev=set();ys=[]
    for t in range(START,T-h,h):
        ts=t-lag
        ok=u[t]&~np.isnan(Fh[t])&f(ts,u)
        cur=set(np.where(ok)[0])
        turn=1 if not prev else (len(cur-prev)/max(len(cur),1))
        r=(np.mean(np.clip(Fh[t][ok],-1,5)) if ok.sum()>=3 else IF[h][t])-COST*turn*(ok.sum()>=3)
        per.append(r);idx.append(IF[h][t]);n.append(len(cur));tc.append(turn);ys.append(ym[t][0]);prev=cur
    return np.array(per),np.array(idx),np.array(n),np.array(tc),np.array(ys)
def stats(per,idx,h=H):
    yrs=len(per)*h/12
    eq=np.cumprod(1+per); ie=np.cumprod(1+idx)
    a=eq[-1]**(1/yrs)-1; b=ie[-1]**(1/yrs)-1
    mdd=np.min(eq/np.maximum.accumulate(np.r_[1,eq])[1:]-1)
    imdd=np.min(ie/np.maximum.accumulate(np.r_[1,ie])[1:]-1)
    return a,b,mdd,imdd
rows=[]
for nm,f in S.items():
    for un,u in (('前300',LG),('全市場',U)):
        per,idx,n,tc,ys=run(f,u)
        a,b,mdd,imdd=stats(per,idx)
        p1=run(f,u,lag=1)[0]; a1=stats(p1,idx)[0]
        ex=per-idx
        e1=(np.prod(1+per[ys<=2022])/np.prod(1+idx[ys<=2022]))**(1/((ys<=2022).sum()/4))-1
        e2=(np.prod(1+per[ys>=2023])/np.prod(1+idx[ys>=2023]))**(1/((ys>=2023).sum()/4))-1
        print('%-28s %-5s 年化%+6.1f%% 大盤%+5.1f%% 超額%+5.1f 延遲1月超額%+5.1f｜贏大盤季%3.0f%%｜最大回撤%5.0f%%(大盤%3.0f%%)｜20-22超額%+5.1f 23-26超額%+5.1f｜持股%3.0f 換手%3.0f%%'%(nm,un,a*100,b*100,(a-b)*100,(a1-b)*100,(ex>0).mean()*100,mdd*100,imdd*100,e1*100,e2*100,n.mean(),tc[1:].mean()*100))
# 10: breadth timing on index, monthly
print()
up=np.array([np.nanmean((R3[t][U[t]]>0.01)) for t in range(T)]); dn=np.array([np.nanmean((R3[t][U[t]]<-0.01)) for t in range(T)])
B=up-dn
for nm,sig in (('10a 修正廣度>0 才持有大盤',lambda t:B[t]>0),('10b 修正廣度比3個月前改善才持有',lambda t:B[t]>B[t-3]),('10c 廣度<0 時減半(50%大盤)',None)):
    eq=1;ie=1;pk=1;ipk=1;mdd=0;imdd=0;inmk=[]
    for t in range(START,T-1):
        r_i=IF[1][t]
        if sig is None: w=1 if B[t]>0 else 0.5
        else: w=1 if sig(t) else 0
        r=w*r_i+(1-w)*0.01/12
        eq*=1+r;ie*=1+r_i;pk=max(pk,eq);ipk=max(ipk,ie);mdd=min(mdd,eq/pk-1);imdd=min(imdd,ie/ipk-1);inmk.append(w)
    yrs=(T-1-START)/12
    print('%-30s 年化%+.1f%% 大盤%+.1f%%｜最大回撤%.0f%%(大盤%.0f%%)｜平均持有大盤%.0f%%'%(nm,(eq**(1/yrs)-1)*100,(ie**(1/yrs)-1)*100,mdd*100,imdd*100,np.mean(inmk)*100))
print('修正廣度各年平均:',' '.join('%d:%+.2f'%(y,np.mean([B[t] for t in range(T) if ym[t][0]==y])) for y in range(2017,2027)))
# combo core-satellite
per,idx,_,_,_=run(S['2 上修≥10%＋股價走強'],LG)
for w in (0.7,):
    comb=w*idx+(1-w)*per
    a,b,mdd,imdd=stats(comb,idx); print('\n核心衛星：70%%大盤＋30%%策略2(前300)：年化%+.1f%% 大盤%+.1f%% 最大回撤%.0f%%(大盤%.0f%%) 贏大盤季%.0f%%'%(a*100,b*100,mdd*100,imdd*100,((comb-idx)>0).mean()*100))
print('期間:',ym[START],'~',ym[T-4])
