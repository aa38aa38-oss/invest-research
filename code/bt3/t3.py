import sys; sys.path.insert(0,"/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt3")
from wfac import *
nz=lambda a:np.where(np.isfinite(a),a,-9)
ABC=A&B&C
P26=np.full((NW,S),np.nan); P26[26:]=CA[26:]/CA[:-26]-1
NH=nz(WF['NH'])==1; UP=(nz(WF['R6'])>=0.03)&WF['COV']; ACCp=nz(WF['ACC'])>0; FOR=nz(WF['FOR3'])>0; Y3=nz(WF['Y3'])>0.2
E1=WF['COV']&NH&UP&(nz(P26)>0)   # 舊 E1（基本面＋股價漲）
XS={'跌破季線':CA<M60,'跌破季線或基本面轉弱':(CA<M60)|WF['FUNDBAD'],'月線死叉':M20<M60,
    '連2週跌破季線':np.r_[np.zeros((1,S),bool),(CA[1:]<M60[1:])&(CA[:-1]<M60[:-1])],'基本面轉弱(不看線)':WF['FUNDBAD'],'跌破月線':CA<M20}
def sim(entry,X,score,K=20,start=52,cost=0.006,event=False,end=NW-1):
    held={}  # s -> (entry price)
    eq=1.0; slotv=np.full(K,np.nan); curve=[1.0]; icurve=[1.0]; trades=[]; inv=[]
    hold=[None]*K; val=np.ones(K)/K; ent={}
    for w in range(start,end):
        # value update from w to w+1 happens after decisions at close w
        # exits
        for k in range(K):
            s=hold[k]
            if s is not None and (X[w,s] or not np.isfinite(CA[w,s])):
                val[k]*=(1-cost); trades.append(CA[w,s]/ent[s]-1 if np.isfinite(CA[w,s]) else -1); hold[k]=None; ent.pop(s,None)
        # entries
        cand=entry[w]&valid[w]&~X[w]
        if event: cand&=~entry[w-1]
        for s in list(ent): cand[s]=False
        idx=np.where(cand)[0]
        if len(idx):
            idx=idx[np.argsort(-score[w,idx])]
            free=[k for k in range(K) if hold[k] is None]
            tot=val.sum()
            for k,s in zip(free,idx):
                hold[k]=s; ent[s]=CA[w,s]
        # rebalance? no: each slot keeps its value; new slot gets its own idle value
        inv.append(sum(h is not None for h in hold)/K)
        ir=IW[w+1]/IW[w]-1
        for k in range(K):
            s=hold[k]
            if s is None: val[k]*=1+ir
            else:
                r=CA[w+1,s]/CA[w,s]-1
                val[k]*=1+(min(max(r,-0.5),0.8) if np.isfinite(r) else 0)
        curve.append(val.sum()); icurve.append(icurve[-1]*(1+ir))
    c=np.array(curve);ic=np.array(icurve); yrs=(end-start)/52.18
    cagr=c[-1]**(1/yrs)-1; icg=ic[-1]**(1/yrs)-1; mdd=(c/np.maximum.accumulate(c)-1).min()
    t=np.array(trades)
    # yearly excess
    ys=yr[start:end+1]; ye=[]
    for y in sorted(set(ys)):
        m=np.where(ys==y)[0]; a=m[0]-1 if m[0]>0 else 0; b=m[-1]
        ye.append('%d:%+.0f'%(y%100,(c[b]/c[a]-ic[b]/ic[a])*100))
    return cagr,icg,mdd,len(t),np.mean(inv),(t>0).mean() if len(t) else 0,' '.join(ye)
def rep(name,*a,**k):
    cg,ig,mdd,n,inv,win,ye=sim(*a,**k)
    print('%-40s 年化%+6.1f%% 大盤%+5.1f 超額%+5.1f 回撤%4.0f%% 交易%5d 勝率%3.0f%% 平均投入%3.0f%%｜%s'%(name,cg*100,ig*100,(cg-ig)*100,mdd*100,n,win*100,inv*100,ye))
sR=nz(WF['R6']); sM=nz(P26)
EN={'純技術 A+B+C':(ABC,sM),'A+B+C+營收新高NH':(ABC&NH,sR+0*sM),'A+B+C+NH+上修≥3%':(ABC&NH&UP,sR),
    'A+B+C+NH+外資買':(ABC&NH&FOR,sR),'A+B+C+YoY>20%':(ABC&Y3,sR),'A+B+C+NH+ACC>0':(ABC&NH&ACCp,sR),'E1 基本面(NH+上修+半年漲)':(E1,sR)}
for xk in ['跌破季線','跌破季線或基本面轉弱','連2週跌破季線','月線死叉','跌破月線']:
    print('\n== 出場：',xk,'（20格、閒置資金放大盤、每筆出場扣0.6%、2018/01起）')
    for k,(e,sc) in EN.items(): rep(k,e,XS[xk],sc)
print('\n== E1 搭配「只看基本面出場」對照')
rep('E1→基本面轉弱(不看線)',E1,XS['基本面轉弱(不看線)'],sR)
print('\n== 2019/04 起（與之前 N4、抱住贏家可比）')
w0=[i for i,l in enumerate(wl) if l>='20190401'][0]
for k in ['A+B+C+NH+上修≥3%','A+B+C+NH+外資買','E1 基本面(NH+上修+半年漲)']:
    for xk in ['跌破季線','跌破季線或基本面轉弱']:
        rep(k+'→'+xk,EN[k][0],XS[xk],EN[k][1],start=w0)
rep('E1→基本面轉弱(不看線)',E1,XS['基本面轉弱(不看線)'],sR,start=w0)
print('\n== 持股數敏感度（A+B+C+NH+上修≥3% → 跌破季線或基本面轉弱）')
for K in (10,20,30): rep('K=%d'%K,EN['A+B+C+NH+上修≥3%'][0],XS['跌破季線或基本面轉弱'],sR,K=K)
