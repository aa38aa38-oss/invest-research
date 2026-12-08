import sys;sys.path.insert(0,sys.argv[1])
from lib import *
import pickle
FAC=pickle.load(open(sys.argv[1]+'/fac.pkl','rb')); globals().update(FAC)
U=COV
PANIC=np.array([np.nanmean(DD[t][U[t]&np.isfinite(DD[t])]<=-0.2) if t>=12 else np.nan for t in range(T)])
MA10=np.full((T,S),np.nan)
for t in range(9,T): MA10[t]=np.nanmean(PA[t-9:t+1],axis=0)
FIRSTDD=np.zeros((T,S),bool)
for t in range(13,T): FIRSTDD[t]=(DD[t]<=-0.2)&(DD[t-1]>-0.2)
# left-side E5: within last 12 months had first-dip, now rebound>=10% from 3m low and revenue new high
RB=np.zeros((T,S),bool)
for t in range(4,T): RB[t]=PA[t]>=1.10*np.nanmin(PA[t-3:t],axis=0)
HADDIP=np.zeros((T,S),bool)
for t in range(13,T): HADDIP[t]=FIRSTDD[max(13,t-12):t+1].any(axis=0)
nz=lambda X:np.nan_to_num(X,nan=-9)
ENTRY={
 'E1 右側：營收創新高＋上修＋股價漲':(lambda t:U[t]&(NH[t]==1)&(R6[t]>=0.03)&(P6[t]>0), lambda t:nz(R6[t])),
 'E2 右側：上修≥10%＋股價漲':(lambda t:U[t]&(R6[t]>=0.10)&(P6[t]>0), lambda t:nz(R6[t])),
 'E3 左側：跌破-20%立刻買':(lambda t:U[t]&FIRSTDD[t], lambda t:nz(ACC[t])),
 'E4 左側：恐慌＋營收仍成長才買':(lambda t:U[t]&FIRSTDD[t]&(PANIC[t]>=0.4)&(Y3[t]>0), lambda t:nz(ACC[t])),
 'E5 左側：跌後等營收創新高＋反彈10%':(lambda t:U[t]&HADDIP[t]&RB[t]&(NH[t]==1)&(DD[t]<=-0.05), lambda t:nz(R6[t])),
}
def exitf(kind):
    def f(t,s,p):
        held=t-p['t0']
        if kind=='Q': return held>=3
        if kind=='Y': return held>=12
        if kind=='NEVER': return False
        if kind=='TRAIL30': return PA[t,s]<=0.70*p['peak']
        if kind=='TREND': return held>=2 and PA[t,s]<MA10[t,s]
        if kind=='FUND': return (np.isfinite(ACC[t,s]) and ACC[t,s]<0 and np.isfinite(ACC[t-1,s]) and ACC[t-1,s]<0) or (np.isfinite(R6[t,s]) and R6[t,s]<=-0.10)
        if kind=='FUND_TRAIL': return exitf('FUND')(t,s,p) or PA[t,s]<=0.65*p['peak']
        if kind=='CUT20': return PA[t,s]<=0.80*p['entry']
        if kind=='CUT20_TRAIL40': return PA[t,s]<=0.80*p['entry'] or PA[t,s]<=0.60*p['peak']
    return f
EXITS={'Q':'每3個月換(對照)','Y':'固定抱12個月','NEVER':'買了不賣(長抱到底)','TRAIL30':'從最高點回落30%才賣',
       'TREND':'跌破10個月均線才賣','FUND':'營收連2月減速或預估下修>10%才賣','FUND_TRAIL':'基本面轉弱或回落35%才賣',
       'CUT20':'虧20%停損，賺錢不賣','CUT20_TRAIL40':'虧20%停損，賺錢回落40%才賣'}
def sim(entry,score,exitk,K=20,start=None,cost=0.006):
    start=start or ym.index((2019,4)); ex=exitf(exitk)
    slots=[{'v':1.0/K,'s':None} for _ in range(K)]
    eq=[1.0]; idx=[1.0]; trades=[]; inv=[]
    for t in range(start,T):
        if t>start:
            for sl in slots:
                if sl['s'] is None: sl['v']*=I[t]/I[t-1]
                else:
                    s=sl['s']; a,b=PA[t,s],PA[t-1,s]
                    if np.isfinite(a) and np.isfinite(b) and b>0: sl['v']*=a/b
                    if np.isfinite(a): sl['peak']=max(sl['peak'],a)
            eq.append(sum(sl['v'] for sl in slots)); idx.append(I[t]/I[start])
        if t==T-1: break
        for sl in slots:
            if sl['s'] is not None and np.isfinite(PA[t,sl['s']]) and ex(t,sl['s'],sl):
                trades.append((sl['s'],PA[t,sl['s']]/sl['entry']-1-cost,t-sl['t0'],I[t]/I[sl['t0']]-1,sl['t0']))
                sl['v']*=1-cost; sl['s']=None
        held={sl['s'] for sl in slots if sl['s'] is not None}
        idle=[sl for sl in slots if sl['s'] is None]
        if idle:
            m=entry(t)&np.isfinite(PA[t])
            cand=[s for s in np.argsort(-score(t)) if m[s] and s not in held][:len(idle)]
            for sl,s in zip(idle,cand):
                sl.update(s=s,entry=PA[t,s],peak=PA[t,s],t0=t)
        inv.append(sum(sl['s'] is not None for sl in slots)/K)
    # open positions at end
    for sl in slots:
        if sl['s'] is not None: trades.append((sl['s'],PA[T-1,sl['s']]/sl['entry']-1,T-1-sl['t0'],I[T-1]/I[sl['t0']]-1,sl['t0']))
    eq=np.array(eq);idx=np.array(idx); yrs=(len(eq)-1)/12
    cagr=eq[-1]**(1/yrs)-1; icagr=idx[-1]**(1/yrs)-1
    mdd=np.min(eq/np.maximum.accumulate(eq)-1); imdd=np.min(idx/np.maximum.accumulate(idx)-1)
    tr=np.array([x[1] for x in trades]); ti=np.array([x[3] for x in trades]); hold=np.array([x[2] for x in trades])
    gains=np.sort(tr)[::-1]; top=gains[:max(1,len(gains)//10)].sum()/max(gains[gains>0].sum(),1e-9)
    return dict(cagr=cagr,icagr=icagr,mdd=mdd,imdd=imdd,n=len(trades),hold=np.median(hold),win=(tr>ti).mean(),inv=np.mean(inv),top=top,trades=trades)
if __name__=='__main__':
    for en,(ef,sf) in ENTRY.items():
        print('\n##',en,'｜20個槽位，空槽放大盤，2019/04~2026/12，賣出成本0.6%')
        for xk,xn in EXITS.items():
            r=sim(ef,sf,xk)
            print('  %-26s 年化%+6.1f%% (大盤%+5.1f%%) 超額%+5.1f｜回撤%4.0f%%(大盤%3.0f%%)｜交易%4d筆 持有中位%3.0f月 贏大盤%3.0f%%｜平均持股比%3.0f%%｜前10%%交易占獲利%3.0f%%'%(xn,r['cagr']*100,r['icagr']*100,(r['cagr']-r['icagr'])*100,r['mdd']*100,r['imdd']*100,r['n'],r['hold'],r['win']*100,r['inv']*100,r['top']*100))
