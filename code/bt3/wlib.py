import pickle,numpy as np,sys,os
sys.path.insert(0,'/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt2')
from lib import *
H=os.path.dirname(os.path.abspath(__file__))
W=pickle.load(open(H+'/W.pkl','rb'))
wl=W['CW']['labels']; NW=len(wl)
CU=W['CW']['M']; M20=W['MA20']['M']; M60=W['MA60']['M']
# week -> month index t (same calendar month)
mkey={(int(p[:4]),int(p[4:6])):t for t,p in enumerate(pdate)}
WT=np.array([mkey[(int(l[:4]),int(l[4:6]))] for l in wl])
# adjustment factor per week (place monthly factor change at the worst unadjusted week of that month)
Fm=PA/PU
FW=np.full((NW,S),np.nan)
ru=np.full((NW,S),np.nan); ru[1:]=CU[1:]/CU[:-1]-1
for t in range(T):
    ws=np.where(WT==t)[0]
    if len(ws)==0: continue
    prev=Fm[t-1] if t>0 else Fm[t]
    cur=Fm[t]
    g=cur/prev
    chg=np.isfinite(g)&(np.abs(g-1)>0.002)
    sub=ru[ws]; sub=np.where(np.isfinite(sub),sub,9)
    jmin=np.argmin(sub,axis=0)
    for k,w in enumerate(ws):
        FW[w]=np.where(chg&(k<jmin),prev,cur)
        FW[w]=np.where(np.isfinite(FW[w]),FW[w],cur)
CA0=CU*FW
# clean: chain-link weekly returns; drop spurious factor jumps (corporate actions misaligned between weekly & monthly data)
lr_adj=np.log(CA0[1:]/CA0[:-1]); lr_u=np.log(CU[1:]/CU[:-1])
bad=np.isfinite(lr_adj)&(np.abs(lr_adj)>np.log(1.7))&np.isfinite(lr_u)&(np.abs(lr_u)<np.abs(lr_adj))
lr=np.where(bad,lr_u,lr_adj)
CA=np.full((NW,S),np.nan)
for s_ in range(S):
    ok=np.isfinite(CA0[:,s_])
    if not ok.any(): continue
    w=NW-1
    while w>=0:
        if not ok[w]: w-=1; continue
        CA[w,s_]=CA0[w,s_]; v=CA0[w,s_]; k=w
        while k-1>=0 and ok[k-1] and np.isfinite(lr[k-1,s_]):
            v=v/np.exp(lr[k-1,s_]); CA[k-1,s_]=v; k-=1
        w=k-1
NBAD=bad.sum()
# anchor each continuous segment to the (adjusted) MA20 level when clearly off
NRES=0
for s_ in range(S):
    ok=np.isfinite(CA[:,s_])
    w=0
    while w<NW:
        if not ok[w]: w+=1; continue
        e=w
        while e+1<NW and ok[e+1]: e+=1
        rr=CA[w:e+1,s_]/M20[w:e+1,s_]; rr=rr[np.isfinite(rr)]
        if len(rr)>=4:
            m=np.median(rr)
            if abs(np.log(m))>np.log(1.15): CA[w:e+1,s_]/=m; NRES+=1
        w=e+1
M240=np.full((NW,S),np.nan)
for w in range(51,NW): M240[w]=np.nanmean(CA[w-51:w+1],axis=0); M240[w][np.isnan(CA[w-51:w+1]).sum(0)>5]=np.nan
# weekly index
IW=np.array([[x for d,x in days if d<=l][-1] for l in wl])
# fundamentals at week = month index t-1
def wk(Mo):
    out=np.full((NW,S),np.nan); idx=WT-1; ok=idx>=0; out[ok]=Mo[idx[ok]]; return out
# ---- technical states
A=(M20>M60)&(M60>M240)
B=(CA>M20)&(CA>M60)
C=np.zeros((NW,S),bool); C[1:]=(M20[1:]>M20[:-1])&(M60[1:]>M60[:-1])
# swing lows: CA[w-2] is min of CA[w-4..w]
D=np.zeros((NW,S),bool)
L1=np.full(S,np.nan); L0=np.full(S,np.nan)
for w in range(4,NW):
    win=CA[w-4:w+1]; c=CA[w-2]
    isl=np.isfinite(win).all(0)&(c<=np.nanmin(win,axis=0))
    L0=np.where(isl,L1,L0); L1=np.where(isl,c,L1)
    D[w]=(L1>L0)&(CA[w]>L1)
valid=np.isfinite(CA)&np.isfinite(M20)&np.isfinite(M60)&np.isfinite(M240)&(CU>=10)
A&=valid;B&=valid;C&=valid;D&=valid
