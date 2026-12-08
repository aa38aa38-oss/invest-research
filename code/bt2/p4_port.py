import sys;sys.path.insert(0,sys.argv[1])
from lib import *
import pickle
FAC=pickle.load(open(sys.argv[1]+'/fac.pkl','rb')); globals().update(FAC)
PE=pickle.load(open(sys.argv[1]+'/pe.pkl','rb'))['未還原']; FPEc=PE['FPEc']
def pct(X,u,t,q,hi=True):
    v=X[t][u[t]&np.isfinite(X[t])]
    if len(v)<20: return np.zeros(S,bool)
    c=np.percentile(v,q); return X[t]>=c if hi else X[t]<=c
def rk(X,u,t):
    v=np.where(u[t],X[t],np.nan); return pd.Series(v).rank(pct=True).fillna(0.5).values
def topn(score,u,t,n):
    v=np.where(u[t]&np.isfinite(score),score,-np.inf); idx=np.argsort(v)[-n:]; m=np.zeros(S,bool); m[idx]=True; return m&np.isfinite(v)
for un,U in (('分析師覆蓋股',COV),('全市場(股價>=10)',MASK)):
  for h in (3,1):
    print('\n######',un,'每%d個月換股，2020/01~'%h)
    report('對照 全部等權',lambda t:np.ones(S,bool),U,h=h)
    report('2 上修≥10%＋股價漲(舊)',lambda t:(R6[t]>=0.1)&(P6[t]>0),U,h=h)
    report('11 上修＋PE降＋股價漲(舊)',lambda t:(R6[t]>=0.1)&(FPEc[t]<=-0.1)&(P6[t]>0),U,h=h)
    report('N1 營收加速前20%',lambda t:pct(ACC,U,t,80),U,h=h)
    report('N2 3月營收創24月新高',lambda t:NH[t]==1,U,h=h)
    report('N3 營收加速前20%＋股價漲',lambda t:pct(ACC,U,t,80)&(P6[t]>0),U,h=h)
    report('N4 營收創新高＋上修≥3%＋股價漲',lambda t:(NH[t]==1)&(R6[t]>=0.03)&(P6[t]>0),U,h=h)
    report('N5 營收加速前30%＋外資3月買超前30%',lambda t:pct(ACC,U,t,70)&pct(FOR3,U,t,70),U,h=h)
    report('N6 營收加速＞0＋毛利率年增＞0＋上修≥3%',lambda t:(ACC[t]>0)&(GMy[t]>0)&(R6[t]>=0.03),U,h=h)
    report('N7 SUE前20%＋上修≥3%',lambda t:pct(SUE,U,t,80)&(R6[t]>=0.03),U,h=h)
    sc=lambda t:rk(ACC,U,t)+rk(R3,U,t)+rk(FOR3,U,t)+rk(GMy,U,t)
    report('N8 綜合分數前20%(營收加速+R3+外資+毛利)',lambda t:(lambda s:(s>=np.percentile(s[U[t]],80)))(sc(t)),U,h=h)
    report('N9 綜合分數最高15檔',lambda t:topn(sc(t),U,t,15),U,h=h)
    report('N10 避雷：排除營收減速後20%與雙殺',lambda t:~pct(ACC,U,t,20,False)&~((R6[t]<=-0.1)&(P6[t]<0)),U,h=h)
