import json,numpy as np
B='/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/'
o=json.load(open(B+'idx2/ohlc.json')); tri=json.load(open(B+'idx/tri.json'))
cv=lambda d:'%d%s%s'%(int(d.split('/')[0])+1911,d.split('/')[1],d.split('/')[2])
P={cv(r[0]):r[1:] for v in o.values() for r in v}
TR={cv(d):x for v in tri.values() for d,x in v}
dates=sorted(set(P)&set(TR)); n=len(dates)
O,H,L,C=[np.array([P[d][i] for d in dates]) for i in range(4)]; R=np.array([TR[d] for d in dates])
MA60=np.full(n,np.nan); MA20=np.full(n,np.nan)
for t in range(59,n): MA60[t]=C[t-59:t+1].mean()
for t in range(19,n): MA20[t]=C[t-19:t+1].mean()
ret=np.r_[np.nan,C[1:]/C[:-1]-1]
def fw(h): f=np.full(n,np.nan); f[:n-h]=R[h:]/R[:-h]-1; return f
HS=(20,60,120,250); FW={h:fw(h) for h in HS}
