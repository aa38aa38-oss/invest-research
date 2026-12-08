import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('bt11.py').read())
import numpy as np, pandas as pd
np.seterr(all='ignore')
def lag(X,k): return np.vstack([np.full((k,X.shape[1]),np.nan),X[:-k]])
# same-year revisions for current-yr and next-yr estimates (3m), only when year unchanged
RC3=np.full(Cv.shape,np.nan); RN3=np.full(Cv.shape,np.nan)
for t in range(3,T):
    if ym[t][0]==ym[t-3][0]:
        ok=(Cv[t-3]>0)&(Nv[t-3]>0)
        RC3[t]=np.where(ok,Cv[t]/Cv[t-3]-1,np.nan); RN3[t]=np.where(ok,Nv[t]/Nv[t-3]-1,np.nan)
    else:  # year rolled: last year's "next" became this year's "current"
        ok=(Nv[t-3]>0)
        RC3[t]=np.where(ok,Cv[t]/Nv[t-3]-1,np.nan)
R3l=lag(R3,3); R1=rev(1)
POS=np.zeros(R1.shape)
for t in range(6,T): POS[t]=np.nansum(R1[t-5:t+1]>0.001,axis=0)
# target-year est level at 12m high
EST=np.full(Cv.shape,np.nan)
for t in range(T):
    Ty=target(t); EST[t]=est(t,Ty)
FPEc=FPE/lag(FPE,6)-1
VOLR=np.full(R1.shape,np.nan)
for t in range(12,T): VOLR[t]=np.nanstd(R1[t-11:t+1],axis=0)
def rk(X,u,t):
    v=np.where(u[t],X[t],np.nan); return pd.Series(v).rank(pct=True).values
S2={
 '11 上修且PE收縮(EPS跑贏股價)':   lambda t,u:(R6[t]>=0.10)&(FPEc[t]<=-0.10)&(P6[t]>0),
 '12 今明兩年預估同步上修':         lambda t,u:(RC3[t]>=0.03)&(RN3[t]>=0.03)&(P6[t]>0),
 '13 修正加速':                    lambda t,u:(R3[t]>=0.05)&(R3[t]>R3l[t]+0.03),
 '14 連續上修(近6月≥5月上修)':      lambda t,u:(POS[t]>=5)&(R6[t]>0),
 '15 股價近高點＋R6前20%':          lambda t,u:(DD[t]>=-0.05)&top(R6,u,t),
 '16 價值+動能(低PE30%＋動能前30%)': lambda t,u:bot(FPE,u,t,30)&top(MOM,u,t,70),
 '17 便宜且轉強(PE低於自身＋股價漲)': lambda t,u:(RELPE[t]<=-0.20)&(P6[t]>0)&(R6[t]>=0),
 '18 預估穩定(修正波動最低20%)＋未下修':lambda t,u:bot(VOLR,u,t)&(R6[t]>=0),
 '19 剔除法：排除雙殺，其餘全買':     lambda t,u:~((R6[t]<=-0.10)&(P6[t]<=0))&~np.isnan(R6[t]),
 '20 綜合分數前20%(R6+動能+低PE)':   lambda t,u:(lambda s:s>=np.nanpercentile(s[u[t]],80))(rk(R6,u,t)+rk(MOM,u,t)+rk(-FPE,u,t)),
 '21 集中：策略2中R6最大10檔':       lambda t,u:(lambda m:m&(R6[t]>=np.sort(np.where(m&u[t],R6[t],-9))[-10]))((R6[t]>=0.10)&(P6[t]>0)),
 '對照 全部等權':                   lambda t,u:np.ones(Pv.shape[1],bool),
}
for nm,f in S2.items():
    for un,u in (('前300',LG),('全市場',U)):
        per,idx,n,tc,ys=run(f,u)
        a,b,mdd,imdd=stats(per,idx); a1=stats(run(f,u,lag=1)[0],idx)[0]; ex=per-idx
        e1=(np.prod(1+per[ys<=2022])/np.prod(1+idx[ys<=2022]))**(1/((ys<=2022).sum()/4))-1
        e2=(np.prod(1+per[ys>=2023])/np.prod(1+idx[ys>=2023]))**(1/((ys>=2023).sum()/4))-1
        print('%-30s %-4s 年化%+6.1f%% 超額%+5.1f 延遲%+5.1f｜贏季%3.0f%%｜回撤%5.0f%%｜20-22 %+5.1f 23-26 %+5.1f｜持股%3.0f 換手%3.0f%%'%(nm,un,a*100,(a-b)*100,(a1-b)*100,(ex>0).mean()*100,mdd*100,e1*100,e2*100,n.mean(),tc[1:].mean()*100))
# 22 market forward-PE timing (median fwd PE of LG vs own 36m median)
mpe=np.array([np.nanmedian(FPE[t][LG[t]&(FPE[t]>0)&(FPE[t]<200)]) for t in range(T)])
print()
for nm,rule in (('22a 大盤預估PE高於3年中位20%時持有50%',lambda t:0.5 if mpe[t]>1.2*np.nanmedian(mpe[t-36:t]) else 1),
                ('22b 大盤預估PE低於3年中位時加到100%,否則70%',lambda t:1 if mpe[t]<np.nanmedian(mpe[t-36:t]) else 0.7),
                ('22c 10b廣度改善＋PE不貴才全持有,否則50%',lambda t:1 if (B[t]>B[t-3] and mpe[t]<=1.2*np.nanmedian(mpe[t-36:t])) else 0.5)):
    eq=1;ie=1;pk=1;ipk=1;mdd=0;imdd=0;w_=[]
    for t in range(START,T-1):
        w=rule(t);r=w*IF[1][t]+(1-w)*0.01/12
        eq*=1+r;ie*=1+IF[1][t];pk=max(pk,eq);ipk=max(ipk,ie);mdd=min(mdd,eq/pk-1);imdd=min(imdd,ie/ipk-1);w_.append(w)
    yrs=(T-1-START)/12
    print('%-40s 年化%+.1f%% 大盤%+.1f%%｜回撤%.0f%%(大盤%.0f%%)｜平均持有%.0f%%'%(nm,(eq**(1/yrs)-1)*100,(ie**(1/yrs)-1)*100,mdd*100,imdd*100,np.mean(w_)*100))
print('前300 預估PE中位數:',' '.join('%d/%02d:%.1f'%(ym[t][0],ym[t][1],mpe[t]) for t in range(0,T,12)))
