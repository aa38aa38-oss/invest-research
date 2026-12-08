import sys; sys.path.insert(0,"/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt3")
from wlib import *
import itertools
print('weeks',NW,'adj check 2330',CA[0,list(codes).index('2330')])
st={'A排列':A,'B站上':B,'C上揚':C,'D墊高':D}
# baseline weekly excess
rw=np.full((NW,S),np.nan); rw[1:]=CA[1:]/CA[:-1]-1; rw=np.clip(rw,-0.6,2)
iw=np.full(NW,np.nan); iw[1:]=IW[1:]/IW[:-1]-1
start=52
def cond_fwd(X):
    a=[];b=[]
    for w in range(start,NW-1):
        ok=valid[w]&np.isfinite(rw[w+1])
        if ok.sum()<100: continue
        x=X[w][ok]; r=rw[w+1][ok]
        if x.sum()>20 and (~x).sum()>20: a.append(r[x].mean()-iw[w+1]); b.append(r[~x].mean()-iw[w+1])
    return np.array(a),np.array(b)
print('\n== 狀態成立時「下一週」超額（每週平均，橫斷面等權）')
res=[]
for r_ in range(1,5):
    for comb in itertools.combinations(st,r_):
        X=np.logical_and.reduce([st[k] for k in comb])
        a,b=cond_fwd(X); d=a-b; t=d.mean()/d.std()*np.sqrt(len(d))
        share=np.mean([X[w][valid[w]].mean() for w in range(start,NW)])
        res.append(('+'.join(comb),a.mean()*52*100,b.mean()*52*100,t,share*100))
for n,a,b,t,s in sorted(res,key=lambda x:-x[1]): print('%-22s 成立時年化超額%+6.1f  不成立%+6.1f  t=%4.1f  佔比%3.0f%%'%(n,a,b,t,s))
# episodes
print('\n== 事件：狀態出現 -> 消失（含當週收盤進出）')
yr=np.array([int(l[:4]) for l in wl])
rows=[]
for r_ in range(1,5):
    for comb in itertools.combinations(st,r_):
        X=np.logical_and.reduce([st[k] for k in comb])
        ret=[];ex=[];dur=[];ys=[]
        for s in range(S):
            x=X[:,s]; w=start
            while w<NW-1:
                if x[w] and not x[w-1]:
                    e=w+1
                    while e<NW-1 and x[e]: e+=1
                    if e>=NW-1: break  # unfinished
                    p0,p1=CA[w,s],CA[e,s]
                    if np.isfinite(p0) and np.isfinite(p1):
                        R=p1/p0-1; Ri=IW[e]/IW[w]-1
                        ret.append(R);ex.append(R-Ri);dur.append(e-w);ys.append(yr[w])
                    w=e
                w+=1
        ret=np.array(ret);ex=np.array(ex);dur=np.array(dur);ys=np.array(ys)
        # year-equal mean excess
        ye=np.mean([ex[ys==y].mean() for y in sorted(set(ys))])
        rows.append(('+'.join(comb),len(ex),np.median(dur),ret.mean()*100,np.median(ret)*100,ex.mean()*100,np.median(ex)*100,(ex>0).mean()*100,ex.sum()/dur.sum()*52*100,ye*100,np.percentile(ex,90)*100))
print('%-20s %6s %5s %7s %7s %7s %7s %5s %8s %7s %6s'%('組合','次數','週數','平均報','中位報','平均超','中位超','勝率','每年化超','逐年平均','P90超'))
for r in sorted(rows,key=lambda x:-x[8]): print('%-20s %6d %5.0f %+7.1f %+7.1f %+7.1f %+7.1f %4.0f%% %+8.1f %+7.1f %+6.1f'%r)
