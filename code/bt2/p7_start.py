import sys;sys.path.insert(0,sys.argv[1])
from lib import *
import pickle
FAC=pickle.load(open(sys.argv[1]+'/fac.pkl','rb')); globals().update(FAC)
FPEc=pickle.load(open(sys.argv[1]+'/pe.pkl','rb'))['未還原']['FPEc']
U=COV
def pct(X,u,t,q):
    v=X[t][u[t]&np.isfinite(X[t])]
    return X[t]>=np.percentile(v,q) if len(v)>=20 else np.zeros(S,bool)
def yearly(sel,start,h=3):
    out=[]
    for y in range(ym[start][0],2027):
        per=[];idx=[]
        for t in range(start,T-h,h):
            if ym[t][0]!=y: continue
            ok=U[t]&np.isfinite(F[h][t])&sel(t)
            per.append(np.clip(F[h][t][ok],-1,5).mean()-0.006 if ok.sum()>=3 else IF[h][t]); idx.append(IF[h][t])
        if per: out.append('%d:%+.0f'%(y,(np.prod(1+np.array(per))-np.prod(1+np.array(idx)))*100))
    return ' '.join(out)
S1=lambda t:pct(R6,U,t,80); S2=lambda t:(R6[t]>=0.1)&(P6[t]>0); S11=lambda t:(R6[t]>=0.1)&(FPEc[t]<=-0.1)&(P6[t]>0)
S15=lambda t:(DD[t]>=-0.05)&pct(R6,U,t,80)
N4=lambda t:(NH[t]==1)&(R6[t]>=0.03)&(P6[t]>0); N3=lambda t:pct(ACC,U,t,80)&(P6[t]>0)
st18=ym.index((2018,1)); st19=ym.index((2019,4)); st20=ym.index((2020,1))
print('可用的最早起點：預估修正類 2018/01；營收創24月新高需要26個月歷史 → 2019/04；營收加速 → 2019/01')
for nm,f,st in (('1 R6前20%',S1,st18),('2 上修≥10%＋股價漲',S2,st18),('11 上修＋PE降＋股價漲',S11,st18),('15 近高點＋R6前20%',S15,st18),
                ('N3 營收加速前20%＋股價漲',N3,ym.index((2019,1))),('N4 營收創新高＋上修＋股價漲',N4,st19)):
    print('\n%s'%nm)
    print('  起點 %d/%02d：'%ym[st],end=''); report('',f,U,start=st)
    print('  起點 2020/01：',end=''); report('',f,U,start=st20)
    print('  逐年差(策略−大盤)：',yearly(f,st))
print('\n大盤逐年(含息):',' '.join('%d:%+.0f%%'%(y,(I[max(i for i in range(T) if ym[i][0]==y)]/I[max(i for i in range(T) if ym[i][0]==y-1)]-1)*100) for y in range(2018,2027)))
