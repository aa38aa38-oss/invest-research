import sys;sys.path.insert(0,sys.argv[1])
from lib import *
import pickle
def L(X,k): return np.vstack([np.full((k,S),np.nan),X[:-k]])
# ---- revenue factors (row t = month t-1 revenue, published by 10th of month t => usable at price date t)
# NOTE price date of month t is month-end (or 12/07 for last). Revenue for month t-1 published by 10th => ok.
Y1=RYOY
R3sum=np.full((T,S),np.nan); R3sumL=np.full((T,S),np.nan)
for t in range(2,T): R3sum[t]=np.nansum(REV[t-2:t+1],axis=0)*np.where(np.isfinite(REV[t-2:t+1]).all(axis=0),1,np.nan)
for t in range(14,T): R3sumL[t]=R3sum[t-12]
Y3=R3sum/R3sumL-1                     # 3-month cumulative YoY
Y3acc=Y3-L(Y3,3)                      # acceleration vs 3 months earlier
Y12=np.full((T,S),np.nan)
for t in range(24,T): Y12[t]=np.nansum(REV[t-11:t+1],axis=0)/np.nansum(REV[t-23:t-11],axis=0)-1
ACC=Y3-Y12                            # 3m YoY above 12m YoY
NH=np.full((T,S),np.nan)              # 3m revenue at 24-month high of rolling 3m sums
for t in range(26,T): NH[t]=(R3sum[t]>=np.nanmax(R3sum[t-24:t],axis=0)).astype(float)*np.where(np.isfinite(R3sum[t]),1,np.nan)
REVNEW=np.full((T,S),np.nan)          # single month at 12-month high
for t in range(12,T): REVNEW[t]=(REV[t]>=np.nanmax(REV[t-12:t],axis=0)).astype(float)*np.where(np.isfinite(REV[t]),1,np.nan)
# ---- quarterly factors, mapped to availability
qE=QE
SUEq=np.full(qE.shape,np.nan)
for q in range(12,qE.shape[0]):
    d=qE[q]-qE[q-4]; hist=np.array([qE[k]-qE[k-4] for k in range(q-8,q)])
    sd=np.nanstd(hist,axis=0); SUEq[q]=d/np.where(sd>0,sd,np.nan)
def yoyq(X):
    out=np.full(X.shape,np.nan); out[4:]=X[4:]-X[:-4]; return out
def qoq(X):
    out=np.full(X.shape,np.nan); out[1:]=X[1:]-X[:-1]; return out
SUE=qmap(SUEq); GMy=qmap(yoyq(GM)); OPMy=qmap(yoyq(OPM)); INVy=qmap(yoyq(INV)); GMq=qmap(qoq(GM))
EPSy=qmap(np.where(np.abs(np.vstack([np.full((4,S),np.nan),qE[:-4]]))>0.05,qE/np.abs(np.vstack([np.full((4,S),np.nan),qE[:-4]]))-1,np.nan))
# ---- flows: normalized by own avg |monthly flow| over prior 12m
def flow(X,k):
    s=np.full((T,S),np.nan); den=np.full((T,S),np.nan)
    for t in range(12,T):
        s[t]=np.nansum(X[t-k+1:t+1],axis=0); den[t]=np.nanmean(np.abs(X[t-12:t]),axis=0)
    return s/np.where(den>0,den,np.nan)
FOR1=flow(FOR,1);FOR3=flow(FOR,3);TRU1=flow(TRU,1);TRU3=flow(TRU,3)
FAC=dict(Y1=Y1,Y3=Y3,Y3acc=Y3acc,ACC=ACC,NH=NH,REVNEW=REVNEW,SUE=SUE,GMy=GMy,OPMy=OPMy,INVy=INVy,GMq=GMq,EPSy=EPSy,FOR1=FOR1,FOR3=FOR3,TRU1=TRU1,TRU3=TRU3)
pickle.dump(FAC,open(sys.argv[1]+'/fac.pkl','wb'))
for un,U in (('分析師覆蓋股',COV),('全市場(股價>=10)',MASK)):
    print('\n######',un,'｜每月依因子排序，下個月報酬：高20% / 低20% 相對同範圍平均')
    for nm,X in (('R6 預估修正(對照)',R6),('R3 預估修正(對照)',R3),('MOM 12-1動能(對照)',MOM),
                 ('單月營收YoY',Y1),('近3月營收YoY',Y3),('營收YoY加速(3月vs前3月)',Y3acc),('營收YoY加速(3月vs12月)',ACC),
                 ('SUE 季EPS意外(年增/波動)',SUE),('季EPS年增率',EPSy),('毛利率年增(百分點)',GMy),('毛利率季增',GMq),('營益率年增',OPMy),('存貨天數年減(負=改善)',-INVy),
                 ('外資買超(1月,標準化)',FOR1),('外資買超(3月)',FOR3),('投信買超(1月)',TRU1),('投信買超(3月)',TRU3)):
        ls(X,U,name=nm)
    for nm,X in (('3月營收創24月新高(0/1)',NH),('單月營收創12月新高(0/1)',REVNEW)):
        # binary: compare =1 vs =0
        d=[];yy=[]
        for t in range(26,T-1):
            ok=U[t]&np.isfinite(X[t])&np.isfinite(F[1][t])
            a=ok&(X[t]==1);b=ok&(X[t]==0)
            if a.sum()<10: continue
            r=np.clip(F[1][t],-1,5); d.append(r[a].mean()-r[ok].mean()); yy.append(ym[t][0])
        d=np.array(d);yy=np.array(yy)
        print('%-34s 創新高組 %+5.2f%%/月(t=%4.1f) 正月份%3.0f%%｜%s'%(nm,d.mean()*100,d.mean()/d.std()*np.sqrt(len(d)),(d>0).mean()*100,' '.join('%d:%+.0f'%(y,d[yy==y].mean()*1200) for y in sorted(set(yy)))))
