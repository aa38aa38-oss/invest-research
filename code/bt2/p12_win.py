import sys;sys.path.insert(0,sys.argv[1])
from lib import *
import pickle
FAC=pickle.load(open(sys.argv[1]+'/fac.pkl','rb')); globals().update(FAC)
U=COV
R2=rev(2);R12=rev(12) if False else None
RS={1:R1,2:R2,3:R3,6:R6}
print('== 上修看幾個月前（營收創2年新高＋股價比6月前高，每季換）')
for k,R in RS.items():
    for th in (0.0,0.03):
        report(f'{k}個月前 ≥{int(th*100)}%',lambda t,R=R,th=th:(NH[t]==1)&(R[t]>=th)&(P6[t]>0),U)
print('\n== 有上修≥3%的比例（覆蓋股，平均）')
for k,R in RS.items():
    v=[np.nanmean((R[t]>=0.03)[U[t]&np.isfinite(R[t])]) for t in range(36,T-3)]
    print(k,'個月：%.0f%%'%(np.nanmean(v)*100))
