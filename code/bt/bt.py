import openpyxl, numpy as np, pandas as pd, re, sys
SRC='/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/xl/eps120.xlsx'
OUT='/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt/'
wb=openpyxl.load_workbook(SRC,data_only=True)
def sheet(name):
    rows=list(wb[name].iter_rows(values_only=True))
    codes=[str(c) for c in rows[0][5:]]
    labels=[r[4] for r in rows[2:]]
    df=pd.DataFrame([r[5:] for r in rows[2:]],columns=codes)
    df=df.apply(pd.to_numeric,errors='coerce')
    df=df.loc[:,~df.columns.duplicated()]
    return df,labels,[str(r[5]) if False else None for r in rows[1:2]],rows[1][5:]
P,plab,_,names=sheet('收盤價'); C,clab,_,_=sheet('預估當年EPS'); N,nlab,_,_=sheet('預估下一年EPS')
codes=list(P.columns)
name_of=dict(zip([str(c) for c in wb['收盤價'].iter_rows(min_row=1,max_row=1,values_only=True).__next__()[5:]],names))
ym=[(int(l[:4]),int(l[4:6])) for l in clab]
pdate=[l[:8] for l in plab]
T=len(P)
print('rows',T,pdate[0],pdate[-1],ym[0],ym[-1],'stocks',len(codes))
Pv=P.values; Cv=C.values; Nv=N.values
# --- target-year revision ---
def est(s,Tyr):
    y,m=ym[s]
    if y==Tyr: return Cv[s]
    if y==Tyr-1: return Nv[s]
    return np.full(Cv.shape[1],np.nan)
def target(t):
    y,m=ym[t]; return y if m<=6 else y+1
def rev(k):
    R=np.full(Cv.shape,np.nan)
    for t in range(k,T):
        Ty=target(t); a=est(t,Ty); b=est(t-k,Ty)
        with np.errstate(divide='ignore',invalid='ignore'):
            r=a/b-1
        r[(b<=0)|(a<=0)|np.isnan(a)|np.isnan(b)]=np.nan
        R[t]=r
    return R
R3=rev(3); R6=rev(6)
def fwd(h):
    F=np.full(Pv.shape,np.nan)
    for t in range(T-h):
        with np.errstate(divide='ignore',invalid='ignore'):
            F[t]=Pv[t+h]/Pv[t]-1
    return F
F={h:fwd(h) for h in (3,6,12)}
# market-relative (cross-sectional median of valid stocks with price>=10 at t)
mask=(Pv>=10)
def excess(Fh):
    E=np.full(Fh.shape,np.nan)
    for t in range(Fh.shape[0]):
        ok=mask[t]&~np.isnan(Fh[t])
        if ok.sum()>50: E[t]=Fh[t]-np.nanmedian(Fh[t][ok])
    return E
EX={h:excess(F[h]) for h in F}
# drawdown from 12M high, monthly troughs
DD=np.full(Pv.shape,np.nan)
for t in range(12,T): DD[t]=Pv[t]/np.nanmax(Pv[t-12:t+1],axis=0)-1
HL=np.zeros(Pv.shape,bool)
for t in range(8,T):
    a=np.nanmin(Pv[t-2:t+1],axis=0); b=np.nanmin(Pv[t-5:t-1],axis=0) if False else np.nanmin(Pv[t-5:t-2],axis=0); c=np.nanmin(Pv[t-8:t-5],axis=0)
    HL[t]=(a>b)&(b>c)
MOM12=np.full(Pv.shape,np.nan)
for t in range(12,T): MOM12[t]=Pv[t]/Pv[t-12]-1

bins=[-np.inf,-0.10,-0.03,0.03,0.10,np.inf]
labs=['下修>10%','下修3~10%','持平(±3%)','上修3~10%','上修>10%']
def summarize(sel,Rm,h,title,lo=None):
    rows=[]
    for i,l in enumerate(labs):
        r=Rm
        m=sel&(r>bins[i])&(r<=bins[i+1])&~np.isnan(F[h])&~np.isnan(EX[h])
        n=m.sum()
        if n<30: rows.append((l,n,None,None,None,None)); continue
        x=F[h][m]; e=EX[h][m]
        # winsorize raw
        lo_,hi_=np.nanpercentile(x,[1,99]); xw=np.clip(x,lo_,hi_)
        rows.append((l,n,round(np.mean(xw)*100,1),round(np.median(x)*100,1),round(np.median(e)*100,1),round((x>0).mean()*100)))
    print('\n==',title,'| 未來',h,'個月')
    print('%-10s %7s %8s %8s %9s %7s'%('修正方向','樣本數','平均%','中位數%','超額中位%','勝率%'))
    for r in rows: print('%-10s %7s %8s %8s %9s %7s'%r)
    return rows
base=mask&~np.isnan(R6)
print('\n#### A. 全市場：預估 EPS 修正 → 未來報酬（價格為還原價＝含股利再投入）')
for h in (6,12):
    summarize(base,R6,h,'全部股票，R6（6個月修正，目標年對齊）')
for h in (6,12):
    summarize(mask&~np.isnan(R3),R3,h,'全部股票，R3（3個月修正）')
print('\n#### B. 左側情境：股價較12個月高點回落 ≥20%')
for dd,lab in ((-0.2,'≥20%'),(-0.3,'≥30%')):
    sel=mask&(DD<=dd)&~np.isnan(R6)
    for h in (6,12):
        summarize(sel,R6,h,'回落%s，依 R6 分組'%lab)
print('\n#### C. 右側情境：低點墊高（月線）')
sel=mask&HL&~np.isnan(R6)
for h in (3,6):
    summarize(sel,R6,h,'低點墊高，依 R6 分組')
print('\n#### C2. 對照：非低點墊高')
sel=mask&~HL&~np.isnan(R6)&~np.isnan(MOM12)
for h in (3,6):
    summarize(sel,R6,h,'非低點墊高，依 R6 分組')
# --- sample sizes / time distribution
print('\n有 R6 的股票·月 數量:',int(base.sum()),'; 回落>=20% 且有R6:',int((mask&(DD<=-0.2)&~np.isnan(R6)).sum()))
np.save(OUT+'R6.npy',R6)
