exec(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt5/base.py').read())
def rollmax(X,n):  # max over previous n weeks (excluding current)
    o=np.full(X.shape,np.nan)
    for w in range(n,len(X)): o[w]=np.nanmax(X[w-n:w],axis=0)
    return o
# --- A: new highs
HAprev=rollmax(HA,51)
NH52=(HA>=HAprev)&np.isfinite(HAprev)
IWmax=np.array([IW[max(0,w-51):w+1].max() for w in range(NW)])
IDD=IW/IWmax-1                       # index drawdown from its 52w high (close)
IDD26=np.array([IDD[max(0,w-25):w+1].min() for w in range(NW)])
LEAD5=NH52&(IDD[:,None]<=-0.05)
LEAD10=NH52&(IDD26[:,None]<=-0.10)&(IDD[:,None]<0)   # index had >=10% correction in last 26w and has not regained its high
RS=CA/IW[:,None]; RSprev=rollmax(RS,51); RSNH=(RS>=RSprev)&np.isfinite(RSprev)
# --- B/C: down/up capture over past 52 weeks
DC=np.full((NW,S),np.nan); UC=np.full((NW,S),np.nan)
for w in range(52,NW):
    rr=r[w-51:w+1]; ii=ri[w-51:w+1]; dn=ii<0; up=ii>0
    cnt=np.isfinite(rr).sum(0)
    d=np.nanmean(rr[dn]-ii[dn,None],axis=0); u=np.nanmean(rr[up]-ii[up,None],axis=0)
    d[cnt<40]=np.nan; u[cnt<40]=np.nan; DC[w]=d; UC[w]=u
# --- D: swing lows/highs from weekly low/high (pivot k: lower than k weeks each side; confirmed k weeks later)
def swings(k):
    D1=np.zeros((NW,S),bool); D2=np.zeros((NW,S),bool); D3=np.zeros((NW,S),bool)
    l1=np.full(S,np.nan); l0=np.full(S,np.nan); lm=np.full(S,np.nan); h1=np.full(S,np.nan); h0=np.full(S,np.nan)
    for w in range(2*k,NW):
        c=w-k
        L=LA[c-k:w+1]; H=HA[c-k:w+1]
        fin=np.isfinite(L).all(0)
        isl=fin&(LA[c]<np.min(LA[c-k:c],axis=0))&(LA[c]<=np.min(LA[c+1:w+1],axis=0))
        ish=fin&(HA[c]>np.max(HA[c-k:c],axis=0))&(HA[c]>=np.max(HA[c+1:w+1],axis=0))
        lm=np.where(isl,l0,lm); l0=np.where(isl,l1,l0); l1=np.where(isl,LA[c],l1)
        h0=np.where(ish,h1,h0); h1=np.where(ish,HA[c],h1)
        above=CA[w]>l1
        D1[w]=(l1>l0)&above
        D2[w]=D1[w]&(h1>h0)
        D3[w]=D1[w]&(l0>lm)
    return D1,D2,D3
SW={k:swings(k) for k in (2,4)}
V=valid
