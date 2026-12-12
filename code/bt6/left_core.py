import sys;sys.path.insert(0,'../bt2')
from lib import *
import pickle
FAC=pickle.load(open('../bt2/fac.pkl','rb')); Y3=FAC['Y3']
L='2330 2317 6505 2412 2882 1301 1303 2881 2454 1326 3008 1216 2891 2886 2002 2308 2207 2912 2474 2303 2357 2382 2498 3711 2892 2880 2884 2885 2105'.split()
cidx={str(c).split('.')[0]:i for i,c in enumerate(codes)}
BIG=np.zeros(S,bool); BIG[[cidx[c] for c in L]]=True
# rule quality: last 12 available quarters EPS>0 and last-4Q sum > sum of quarters 9-12 back
Q=np.zeros((T,S),bool)
for t in range(T):
    qi=QIDX[t]
    if qi<11: continue
    q=QE[qi-11:qi+1]
    Q[t]=(q>0).all(axis=0)&(q[-4:].sum(0)>q[:4].sum(0))
Q&=COV
DDm=np.full((T,S),np.nan)
for t in range(12,T): DDm[t]=PA[t]/np.nanmax(PA[t-12:t+1],axis=0)-1
def events(univ,th):
    ev=[];last={}
    for t in range(12,T):
        u=univ[t] if univ.ndim==2 else univ&COV[t]
        for s in np.where(u&(DDm[t]<=th)&(DDm[t-1]>th))[0]:
            if last.get(s,-99)>=t-6: continue
            last[s]=t; ev.append((t,s))
    return ev
def stat(evs,h):
    x=[PA[t+h,s]/PA[t,s]-1-IF[h][t] for t,s in evs if t+h<T and np.isfinite(PA[t+h,s])]
    x=np.array(x)
    if len(x)<8: return '  n=%3d 樣本太少'%len(x)
    return '  n=%3d 中位%+6.1f 平均%+6.1f 贏%3.0f%%'%(len(x),np.median(x)*100,x.mean()*100,(x>0).mean()*100)
G={'全部':lambda t,s:True,
   '預估沒下修(R6>=0)':lambda t,s:R6[t,s]>=0,
   '預估下修(R6<0)':lambda t,s:R6[t,s]<0,
   '營收沒衰退(近3月YoY>=0)':lambda t,s:Y3[t,s]>=0,
   '營收衰退(近3月YoY<0)':lambda t,s:Y3[t,s]<0,
   '兩者都沒壞':lambda t,s:R6[t,s]>=0 and Y3[t,s]>=0,
   '兩者都壞':lambda t,s:R6[t,s]<0 and Y3[t,s]<0}
for un,U in (('A 2017年初大型權值股(29檔)',BIG),('B 規則型優質股(近12季皆獲利且3年成長)',Q),('C 全部有分析師追蹤',COV)):
    for th in (-0.2,-0.3):
        ev=events(U,th)
        print('\n==',un,'從12個月高點跌 %d%% 當月買'%(-th*100),'事件',len(ev))
        for g,f in G.items():
            need={'預':[R6],'營':[Y3],'兩':[R6,Y3]}.get(g[0],[])
            e=[x for x in ev if f(*x) and all(np.isfinite(M[x]) for M in need)]
            print('%-24s 12月%s ｜24月%s'%(g,stat(e,12),stat(e,24)))
