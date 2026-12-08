import sys;sys.path.insert(0,sys.argv[1])
from lib import *
FPEa=np.where(N>0,PA/N,np.nan); FPEu=np.where(N>0,PU/N,np.nan)
print('== 還原價 vs 未還原價算出的預估PE（分析師覆蓋股，中位數）')
for t in range(0,T,12):
    m=COV[t]&np.isfinite(FPEu[t])
    print(ym[t][0],'未還原PE %.1f  還原PE %.1f  偏低 %.0f%%'%(np.median(FPEu[t][m]),np.median(FPEa[t][m]),(np.median(FPEa[t][m]/FPEu[t][m])-1)*100))
pickle_ok=True
