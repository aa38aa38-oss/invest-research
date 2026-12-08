import sys;sys.path.insert(0,sys.argv[1])
from lib import *
import pickle
FAC=pickle.load(open(sys.argv[1]+'/fac.pkl','rb')); globals().update(FAC)
def qd(X,k=1):
    o=np.full(X.shape,np.nan); o[k:]=X[k:]-X[:-k]; return o
GMq1=qmap(qd(GM)); GMq2=qmap(np.vstack([np.full((1,S),np.nan),qd(GM)[:-1]]))   # latest & previous QoQ
OPMq1=qmap(qd(OPM)); INVq1=qmap(qd(INV)); INVq2=qmap(np.vstack([np.full((1,S),np.nan),qd(INV)[:-1]]))
def qrank(X,w):  # position of latest vs last w quarters: 1=at high, 0=at low
    o=np.full(X.shape,np.nan)
    for q in range(w-1,X.shape[0]):
        win=X[q-w+1:q+1]; lo=np.nanmin(win,axis=0); hi=np.nanmax(win,axis=0)
        o[q]=(X[q]-lo)/np.where(hi>lo,hi-lo,np.nan)
    return o
GMpos=qmap(qrank(GM,12)); OPMpos=qmap(qrank(OPM,8)); INVpos=qmap(qrank(INV,12))
FORpos=np.zeros((T,S)); 
for t in range(3,T): FORpos[t]=(FOR[t]>0).astype(int)+(FOR[t-1]>0)+(FOR[t-2]>0)
TRUnew=np.zeros((T,S),bool)
for t in range(4,T):
    base=np.nanmean(np.abs(TRU[t-12:t]),axis=0) if t>=12 else np.nan
    TRUnew[t]=(TRU[t]>0)&(np.nansum(np.abs(TRU[t-3:t]),axis=0)<0.5*np.where(np.isfinite(base),base,np.inf))&(TRU1[t]>2)
st=ym.index((2018,3)); st3=ym.index((2020,3))
def pct(X,u,t,q,hi=True):
    v=X[t][u[t]&np.isfinite(X[t])]
    if len(v)<20: return np.zeros(S,bool)
    c=np.percentile(v,q); return X[t]>=c if hi else X[t]<=c
for un,U in (('分析師覆蓋股',COV),('全市場(股價>=10)',MASK)):
    print('\n################',un,'｜每季換股，扣成本，對含息大盤；起點 2018/03（需12季歷史者 2020/03）')
    print('-- 對照')
    report('全部等權',lambda t:np.ones(S,bool),U,start=st)
    report('N3 營收加速前20%＋股價漲',lambda t:pct(ACC,U,t,80)&(P6[t]>0),U,start=st+10)
    print('-- 右側：獲利能力轉強')
    report('R1 毛利率連2季上升',lambda t:(GMq1[t]>0)&(GMq2[t]>0),U,start=st)
    report('R2 毛利率連2季升＋股價漲',lambda t:(GMq1[t]>0)&(GMq2[t]>0)&(P6[t]>0),U,start=st)
    report('R3 毛利率、營益率都年增',lambda t:(GMy[t]>0)&(OPMy[t]>0),U,start=st)
    report('R4 營益率創8季新高',lambda t:OPMpos[t]>=0.999,U,start=st+6)
    report('R5 營益率創8季新高＋營收加速>0',lambda t:(OPMpos[t]>=0.999)&(ACC[t]>0),U,start=st+10)
    report('R6 營益率年增前20%＋營收創新高',lambda t:pct(OPMy,U,t,80)&(NH[t]==1),U,start=st+13)
    report('R7 毛利率年增>2點＋營收加速>0＋股價漲',lambda t:(GMy[t]>2)&(ACC[t]>0)&(P6[t]>0),U,start=st+10)
    print('-- 右側：籌碼')
    report('F1 外資3月買超前20%',lambda t:pct(FOR3,U,t,80),U,start=st)
    report('F2 外資連3個月買超',lambda t:FORpos[t]==3,U,start=st)
    report('F3 外資連3月買超＋股價漲',lambda t:(FORpos[t]==3)&(P6[t]>0),U,start=st)
    report('F4 外資3月買超前20%＋營收創新高',lambda t:pct(FOR3,U,t,80)&(NH[t]==1),U,start=st+13)
    report('F5 投信「新進場」大買',lambda t:TRUnew[t],U,start=st)
    report('F6 投信3月買超前20%',lambda t:pct(TRU3,U,t,80),U,start=st)
    report('F7 投信3月賣超最多20%（反向）',lambda t:pct(TRU3,U,t,20,False),U,start=st)
    print('-- 綜合')
    report('M1 毛利率年增＋營益率年增＋外資買超＋股價漲',lambda t:(GMy[t]>0)&(OPMy[t]>0)&(FOR3[t]>0)&(P6[t]>0),U,start=st)
    report('M2 營收創新高＋毛利率年增＋外資買超',lambda t:(NH[t]==1)&(GMy[t]>0)&(FOR3[t]>0),U,start=st+13)
    print('-- 左側：景氣循環底部（不需要股價先跌）')
    report('C1 毛利率在近12季低檔(<25%位置)＋毛利率季增',lambda t:(GMpos[t]<=0.25)&(GMq1[t]>0),U,start=st3)
    report('C2 C1＋存貨天數季減',lambda t:(GMpos[t]<=0.25)&(GMq1[t]>0)&(INVq1[t]<0),U,start=st3)
    report('C3 存貨天數在近12季高檔＋開始下降',lambda t:(INVpos[t]>=0.75)&(INVq1[t]<0),U,start=st3)
    report('C4 存貨天數連2季下降＋營收YoY改善',lambda t:(INVq1[t]<0)&(INVq2[t]<0)&(Y3acc[t]>0),U,start=st+10)
    report('C5 毛利率低檔回升＋存貨降＋營收YoY改善',lambda t:(GMpos[t]<=0.25)&(GMq1[t]>0)&(INVq1[t]<0)&(Y3acc[t]>0),U,start=st3)
    report('C6 C5＋外資轉買超',lambda t:(GMpos[t]<=0.25)&(GMq1[t]>0)&(INVq1[t]<0)&(Y3acc[t]>0)&(FOR3[t]>0),U,start=st3)
pickle.dump(dict(GMq1=GMq1,GMq2=GMq2,OPMq1=OPMq1,INVq1=INVq1,INVq2=INVq2,GMpos=GMpos,OPMpos=OPMpos,INVpos=INVpos,FORpos=FORpos,TRUnew=TRUnew),open(sys.argv[1]+'/fac2.pkl','wb'))
