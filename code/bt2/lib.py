import pickle,json,numpy as np,pandas as pd
np.seterr(all='ignore')
import warnings; warnings.filterwarnings('ignore')
B='/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/'
D=pickle.load(open(B+'bt2/D.pkl','rb'))
codes=D['收盤價']['codes']; names=D['收盤價']['names']; name_of=dict(zip(codes,names))
PA=D['還原收盤價']['M']; PU=D['收盤價']['M']; C=D['預估當年EPS']['M']; N=D['預估下一年EPS']['M']
T,S=PA.shape
pdate=[l[:8] for l in D['還原收盤價']['labels']]
ym=[(int(l[:4]),int(l[4:6])) for l in D['預估當年EPS']['labels']]
assert len(ym)==T
# monthly revenue: row r = month 201612+r ; at price month t, latest published = month t-1 => row t
REV=D['月營收']['M']; RYOY=D['營收YOY']['M']
REV=REV[:T]; RYOY=RYOY[:T]
# quarterly -> availability month
ql=D['實際EPS(季)']['labels']; qkeys=[(int(l[:4]),int(l[5])) for l in ql]
def avail(y,k): return {1:(y,5),2:(y,8),3:(y,11),4:(y+1,4)}[k]  # Q4 年報 3/31 截止 -> 4月底才用
QIDX=np.full(T,-1)
for qi,(y,k) in enumerate(qkeys):
    a=avail(y,k)
    for t in range(T):
        if ym[t]>=a: QIDX[t]=max(QIDX[t],qi)
def qmap(Q):
    out=np.full((T,S),np.nan)
    for t in range(T):
        if QIDX[t]>=0: out[t]=Q[QIDX[t]]
    return out
QE=D['實際EPS(季)']['M']; GM=D['毛利率']['M']; OPM=D['OPM']['M']; INV=D['INV天數']['M']
FOR=D['外資']['M']; TRU=D['投信']['M']
# index
tri=json.load(open(B+'idx/tri.json'))
days=sorted(('%d%s%s'%(int(d.split('/')[0])+1911,d.split('/')[1],d.split('/')[2]),x) for v in tri.values() for d,x in v)
I=np.array([[x for d,x in days if d<=p][-1] for p in pdate])
def fwd(h,P=PA):
    F=np.full((T,S),np.nan)
    for t in range(T-h): F[t]=P[t+h]/P[t]-1
    return F
def ifwd(h):
    r=np.full(T,np.nan)
    for t in range(T-h): r[t]=I[t+h]/I[t]-1
    return r
F={h:fwd(h) for h in (1,3,6,12,24)}; IF={h:ifwd(h) for h in (1,3,6,12,24)}
# revisions (target-year aligned)
def target(t): y,m=ym[t]; return y if m<=6 else y+1
def est(s,Ty):
    y,m=ym[s]
    if y==Ty: return C[s]
    if y==Ty-1: return N[s]
    return np.full(S,np.nan)
def rev(k):
    R=np.full((T,S),np.nan)
    for t in range(k,T):
        Ty=target(t); a=est(t,Ty); b=est(t-k,Ty)
        r=a/b-1; r[(b<=0)|(a<=0)|~np.isfinite(a)|~np.isfinite(b)]=np.nan; R[t]=r
    return R
R1=rev(1);R3=rev(3);R6=rev(6)
MASK=(PU>=10)&np.isfinite(PA)
COV=np.zeros((T,S),bool)   # analyst-covered: had next-yr estimate in last 12 months
for t in range(T): COV[t]=np.isfinite(N[max(0,t-11):t+1]).any(axis=0)
COV&=MASK
P6=np.full((T,S),np.nan); DD=np.full((T,S),np.nan); MOM=np.full((T,S),np.nan)
for t in range(6,T): P6[t]=PA[t]/PA[t-6]-1
for t in range(12,T): DD[t]=PA[t]/np.nanmax(PA[t-12:t+1],axis=0)-1; MOM[t]=PA[t-1]/PA[t-12]-1
YRS=np.array([y for y,m in ym])
def ls(sig,univ,h=1,start=24,q=(20,80),name='',out=True):
    """quintile spread: top vs universe mean, bottom vs mean; monthly sampled, non-overlap when h=1"""
    tops=[];bots=[];yy=[]
    Fh=F[h]
    for t in range(start,T-h,h):
        ok=univ[t]&np.isfinite(sig[t])&np.isfinite(Fh[t])
        if ok.sum()<60: continue
        s=sig[t][ok]; r=np.clip(Fh[t][ok],-1,5); lo,hi=np.percentile(s,q)
        m=r.mean(); tops.append(r[s>=hi].mean()-m); bots.append(r[s<=lo].mean()-m); yy.append(ym[t][0])
    a=np.array(tops);b=np.array(bots);yy=np.array(yy);d=a-b
    if not out: return a,b,yy
    tt=lambda x:x.mean()/x.std()*np.sqrt(len(x))
    per=12/h
    yrs=' '.join('%d:%+.0f'%(y,d[yy==y].mean()*per*100) for y in sorted(set(yy)))
    print('%-34s 高組 %+5.2f%%/月(t=%4.1f) 低組 %+5.2f%%/月(t=%4.1f) 高-低為正月份%3.0f%%｜%s'%(name,a.mean()*100/h,tt(a),b.mean()*100/h,tt(b),(d>0).mean()*100,yrs))
    return a,b,yy
def run(sel,univ,h=3,cost=0.006,lag=0,start=36,minn=3):
    per=[];idx=[];n=[];tc=[];ys=[];prev=set()
    for t in range(start,T-h,h):
        ok=univ[t]&np.isfinite(F[h][t])&sel(t-lag)
        cur=set(np.where(ok)[0]); turn=1 if not prev else len(cur-prev)/max(len(cur),1)
        r=(np.clip(F[h][t][ok],-1,5).mean()-cost*turn) if ok.sum()>=minn else IF[h][t]
        per.append(r);idx.append(IF[h][t]);n.append(len(cur));tc.append(turn);ys.append(ym[t][0]);prev=cur
    return np.array(per),np.array(idx),np.array(n),np.array(tc),np.array(ys)
def stats(per,idx,h=3):
    yrs=len(per)*h/12; eq=np.cumprod(1+per); ie=np.cumprod(1+idx)
    a=eq[-1]**(1/yrs)-1;b=ie[-1]**(1/yrs)-1
    mdd=np.min(eq/np.maximum.accumulate(np.r_[1,eq])[1:]-1)
    return a,b,mdd
def report(name,sel,univ,h=3,start=36):
    per,idx,n,tc,ys=run(sel,univ,h=h,start=start); a,b,mdd=stats(per,idx,h)
    a1=stats(run(sel,univ,h=h,lag=1,start=start)[0],idx,h)[0]
    e=lambda m:(np.prod(1+per[m])/np.prod(1+idx[m]))**(1/(m.sum()*h/12))-1
    print('%-36s 年化%+6.1f%% 超額%+5.1f 延遲%+5.1f｜贏季%3.0f%%｜回撤%4.0f%%｜前段%+5.1f 後段%+5.1f｜持股%4.0f'%(name,a*100,(a-b)*100,(a1-b)*100,((per-idx)>0).mean()*100,mdd*100,e(ys<=2022)*100,e(ys>=2023)*100,n.mean()))
    return a-b
