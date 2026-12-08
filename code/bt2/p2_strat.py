import sys;sys.path.insert(0,sys.argv[1])
from lib import *
def L(X,k): return np.vstack([np.full((k,S),np.nan),X[:-k]])
res={}
for tag,P in (('還原',PA),('未還原',PU)):
    FPE=np.where(N>0,P/N,np.nan); EY=np.where(N>0,N/P,np.nan)
    gf=np.where((C>0)&(N>0),N/C-1,np.nan); PEG=np.where(gf>=0.10,FPE/(gf*100),np.nan)
    MED=np.full((T,S),np.nan)
    for t in range(36,T): MED[t]=np.nanmedian(FPE[t-36:t],axis=0)
    REL=FPE/MED-1; FPEc=FPE/L(FPE,6)-1
    res[tag]=dict(FPE=FPE,EY=EY,PEG=PEG,REL=REL,FPEc=FPEc)
def pct(X,u,t,q,hi=True):
    v=X[t][u[t]&np.isfinite(X[t])]
    if len(v)<20: return np.zeros(S,bool)
    c=np.percentile(v,q); return X[t]>=c if hi else X[t]<=c
g1=C/np.vstack([np.full((12,S),np.nan),C[:-12]])-1
gf=np.where((C>0)&(N>0),N/C-1,np.nan)
GROW=(C>0)&(N>0)&(g1>=0.1)&(np.vstack([np.full((12,S),np.nan),g1[:-12]])>=0.1)&(gf>=0.1)
U=COV
print('範圍：分析師覆蓋股（近12個月有明年預估），2020/01~，每季換股，成本0.6%×換手；大盤＝含息加權報酬指數')
print('\n== 不用PE的策略（重跑，確認新範圍）')
report('1 R6前20%',lambda t:pct(R6,U,t,80),U)
report('2 上修≥10%＋股價漲',lambda t:(R6[t]>=0.1)&(P6[t]>0),U)
report('15 近高點＋R6前20%',lambda t:(DD[t]>=-0.05)&pct(R6,U,t,80),U)
for tag in ('還原','未還原'):
    r=res[tag]
    print('\n== 用PE的策略：%s價'%tag)
    report('3 PEG最低20%',lambda t:pct(r['PEG'],U,t,20,False),U)
    report('4 PE低於自身3年中位20%＋未下修',lambda t:(r['REL'][t]<=-0.2)&(R6[t]>=0),U)
    report('5 盈餘殖利率前20%＋上修',lambda t:pct(r['EY'],U,t,80)&(R6[t]>=0.03),U)
    report('11 上修＋PE下降10%＋股價漲',lambda t:(R6[t]>=0.1)&(r['FPEc'][t]<=-0.1)&(P6[t]>0),U)
    report('16 低PE30%＋動能前30%',lambda t:pct(r['FPE'],U,t,30,False)&pct(MOM,U,t,70),U)
    report('17 PE低於自身＋股價漲＋未下修',lambda t:(r['REL'][t]<=-0.2)&(P6[t]>0)&(R6[t]>=0),U)
    report('P1 純低PE最低20%',lambda t:pct(r['FPE'],U,t,20,False),U)
    report('P2 PE低於自身3年中位20%',lambda t:(r['REL'][t]<=-0.2),U)
    report('P3 PE高於自身3年中位50%',lambda t:(r['REL'][t]>=0.5),U)
    report('P4 成長股＋PEG<1',lambda t:GROW[t]&(r['PEG'][t]<1),U)
    report('P5 成長股＋PEG<1＋上修',lambda t:GROW[t]&(r['PEG'][t]<1)&(R6[t]>=0.03),U)
    ls(-r['FPE'],U,name='[因子] 低PE(月換)')
    ls(-r['REL'],U,name='[因子] 相對自身PE低(月換)')
import pickle; pickle.dump({k:{kk:vv for kk,vv in v.items()} for k,v in res.items()},open(sys.argv[1]+'/pe.pkl','wb'))
