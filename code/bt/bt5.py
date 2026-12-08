import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('bt3.py').read())
import numpy as np
F1=fwd(1)
with np.errstate(all='ignore'):
    FPE=Pv/np.where(Nv>0,Nv,np.nan)   # price / next-yr est
    # own 36m median of fwd PE
    MED=np.full(FPE.shape,np.nan)
    for t in range(36,T): MED[t]=np.nanmedian(FPE[t-36:t],axis=0)
    RELPE=FPE/MED-1
    MOM=np.full(Pv.shape,np.nan)
    for t in range(12,T): MOM[t]=Pv[t-1]/Pv[t-12]-1   # 12-1 momentum
# liquidity proxy: first 300 columns (roughly large caps) vs all
def quint(sig,univ,name,q=5,start=24):
    rets=[];yrs=[]
    for t in range(start,T-1):
        ok=univ[t]&~np.isnan(sig[t])&~np.isnan(F1[t])
        if ok.sum()<100: continue
        s=sig[t][ok];r=F1[t][ok]
        cut=np.nanpercentile(s,[20,80])
        top=r[s>=cut[1]];bot=r[s<=cut[0]];allm=np.median(r)
        rets.append((np.mean(top)-np.mean(r),np.mean(bot)-np.mean(r)));yrs.append(ym[t][0])
    a=np.array(rets);yrs=np.array(yrs)
    def st(x): return '%.2f%%/月 (年化約%.0f%%) t=%.1f'%(x.mean()*100,((1+x.mean())**12-1)*100,x.mean()/x.std()*np.sqrt(len(x)))
    print('\n##',name,'| 月數',len(a))
    print('  最高20% vs 平均:',st(a[:,0]))
    print('  最低20% vs 平均:',st(a[:,1]))
    ls=a[:,0]-a[:,1]
    print('  逐年(高-低,年化%):',' '.join('%d:%+.0f'%(y,ls[yrs==y].mean()*1200) for y in sorted(set(yrs))))
    print('  高-低 正的月份比例 %.0f%%'%((ls>0).mean()*100))
U=mask&(Nv>0)&(Cv>0)
LG=U.copy(); LG[:,300:]=False
for nm,u in (('全市場',U),('前300檔(大型股代理)',LG)):
    print('\n==========',nm)
    quint(R3,u,'R3 預估3個月修正')
    quint(R6,u,'R6 預估6個月修正')
    quint(MOM,u,'12-1 價格動能')
    quint(-RELPE,u,'相對自己3年中位的便宜程度 (預估PE低於自己歷史)')
    quint(-FPE,u,'預估PE低(絕對)')
    with np.errstate(all='ignore'):
        rk=lambda X: np.array([ (lambda r: r)(pd.Series(X[t]).rank(pct=True).values) for t in range(T)])
        combo=rk(np.where(u,R3,np.nan))+rk(np.where(u,MOM,np.nan))
    quint(combo,u,'R3 + 動能 綜合')
