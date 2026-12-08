import sys; sys.path.insert(0,"/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt3")
from wlib import *
print('修正筆數',NBAD)
rw=CA[1:]/CA[:-1]-1
print('剩餘極端週', (np.isfinite(rw)&((rw>1.0)|(rw<-0.6))).sum())
r=CA/M20; r=r[np.isfinite(r)]; print('收盤/月線 分位數',np.percentile(r,[1,5,50,95,99]).round(3))
for c in ['2327','5314','2330','2603']:
    j=list(codes).index(c); w=[i for i,l in enumerate(wl) if l>='20250801'][0]
    print(c,[ (wl[i],round(CA[i,j],1),round(M20[i,j],1)) for i in range(w-3,w+3)])
print('重定錨段數',NRES)
r=CA/M20; print('收盤/月線 <0.6 或 >1.6 的筆數',(np.isfinite(r)&((r<0.6)|(r>1.6))).sum(),'/',np.isfinite(r).sum())
bad=np.argwhere(np.isfinite(r)&((r<0.6)|(r>1.6)))
from collections import Counter
print(Counter(codes[s] for w,s in bad).most_common(10))
