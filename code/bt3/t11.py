exec(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt3/t8.py').read().split("starts=")[0])
# decision weeks for monthly mode: first week each month whose date >= 10th
DM=np.zeros(NW,bool); seen=set()
for i,l in enumerate(wl):
    k=l[:6]
    if k not in seen and int(l[6:8])>=10: DM[i]=True; seen.add(k)
def sim2(entry,X,score,K=5,start=52,cost=0.006,trail=None,monthly=False,trail_weekly=True):
    hold=[None]*K; val=np.ones(K)/K; ent={}; peak={}; c=[1.0]; ic=[1.0]
    for w in range(start,NW-1):
        dec=DM[w] or not monthly
        for k in range(K):
            s=hold[k]
            if s is None: continue
            p=CA[w,s]
            if np.isfinite(p): peak[s]=max(peak[s],p)
            hit_tr = trail is not None and np.isfinite(p) and p<=(1-trail)*peak[s] and (trail_weekly or dec)
            if (dec and X[w,s]) or hit_tr or not np.isfinite(p):
                val[k]*=(1-cost); hold[k]=None; ent.pop(s,None); peak.pop(s,None)
        if dec:
            cand=entry[w]&valid[w]&~X[w]
            for s in list(ent): cand[s]=False
            idx=np.where(cand)[0]; idx=idx[np.argsort(-score[w,idx])]
            free=[k for k in range(K) if hold[k] is None]
            for k,s in zip(free,idx): hold[k]=s; ent[s]=CA[w,s]; peak[s]=CA[w,s]
        ir=IW[w+1]/IW[w]-1
        for k in range(K):
            s=hold[k]
            if s is None: val[k]*=1+ir
            else:
                r=CA[w+1,s]/CA[w,s]-1; val[k]*=1+(min(max(r,-0.5),0.8) if np.isfinite(r) else 0)
        c.append(val.sum()); ic.append(ic[-1]*(1+ir))
    c=np.array(c);ic=np.array(ic);yrs=(NW-1-start)/52.18
    return c[-1]**(1/yrs)-1, ic[-1]**(1/yrs)-1, (c/np.maximum.accumulate(c)-1).min()
starts=[i for i,l in enumerate(wl) if l[:4]>='2018' and l<'20240101' and l[4:6] in ('01','04','07','10') and (i==0 or wl[i-1][4:6]!=l[4:6])]
def run(nm,**kw):
    ex=[];md=[]
    for s0 in starts:
        cg,ig,mdd=sim2(start=s0,**kw); ex.append((cg-ig)*100); md.append(mdd*100)
    ex=np.array(ex);md=np.array(md)
    print('%-34s 超額中位%+5.1f 贏大盤起點%3.0f%% 最差%+5.1f｜回撤中位%4.0f%% 最差%4.0f%%'%(nm,np.median(ex),(ex>0).mean()*100,ex.min(),np.median(md),md.min()),flush=True)
m=nz(P26); REVE=COVw&NH&ACCp&up
for lab,e,X,sc in [('EPS版',E1,XF,sR),('營收版',REVE,XR,m)]:
    print('==',lab,'5檔')
    run('每月檢查一次（營收公布後）',entry=e,X=X,score=sc,monthly=True)
    run('每週檢查一次',entry=e,X=X,score=sc,monthly=False)
    for tr in (0.25,0.30,0.35):
        run('每月檢查＋每週看「從高點回落%d%%」'%(tr*100),entry=e,X=X,score=sc,monthly=True,trail=tr)
