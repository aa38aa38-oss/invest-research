from wlib import *
fa=pickle.load(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt2/fac.pkl','rb')); fb=pickle.load(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt2/fac2.pkl','rb'))
WF={k:wk(v) for k,v in list(fa.items())+list(fb.items())}
WF['R6']=wk(R6); WF['R3']=wk(R3); WF['COV']=wk(COV.astype(float))>0
ACCm=fa['ACC']; FW_=np.zeros((T,S),bool)
FW_[1:]=(ACCm[1:]<0)&(ACCm[:-1]<0); FW_|=(R6<=-0.10)
WF['FUNDBAD']=wk(FW_.astype(float))>0
start=52
yr=np.array([int(l[:4]) for l in wl])
def episodes(E,X,cost=0.006,start=start):
    out=[]
    for s in range(S):
        e_=E[:,s]; x_=X[:,s]; w=start
        while w<NW-1:
            if e_[w] and not e_[w-1]:
                e=w+1
                while e<NW-1 and not x_[e]: e+=1
                if e>=NW-1 and not x_[e]: break
                p0,p1=CA[w,s],CA[e,s]
                if np.isfinite(p0) and np.isfinite(p1) and p1>0:
                    R=p1/p0-1-cost; Ri=IW[e]/IW[w]-1; out.append((s,w,e,R,R-Ri))
                w=e
            w+=1
    return np.array(out) if out else np.zeros((0,5))
def summ(name,ep):
    if len(ep)==0: print(name,'none');return
    d=ep[:,2]-ep[:,1]; ex=ep[:,4]; R=ep[:,3]; ys=yr[ep[:,1].astype(int)]
    yy=' '.join('%d:%+.0f'%(y%100,ex[ys==y].mean()*100) for y in sorted(set(ys)))
    print('%-34s 次數%6d 週數中位%3.0f 平均超額%+6.1f 中位%+5.1f 勝率%3.0f%% 年化超額%+6.1f 前10%%獲利占%3.0f%%｜%s'%(name,len(ex),np.median(d),ex.mean()*100,np.median(ex)*100,(ex>0).mean()*100,ex.sum()/d.sum()*52*100,
      100*np.sort(ex)[::-1][:max(1,len(ex)//10)].sum()/max(ex[ex>0].sum(),1e-9),yy))
