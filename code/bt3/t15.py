import sys; sys.path.insert(0,"/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt3")
from wlib import *
fa=pickle.load(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt2/fac.pkl','rb'))
NQ=len(qkeys)
DL={1:'0515',2:'0814',3:'1114',4:'0331'}
def deadline(y,k): return ('%d%s'%(y+1 if k==4 else y,DL[k]))
qdl=[deadline(y,k) for (y,k) in qkeys]
def monthend_rule(y,k):  # old monthly rule (Q4->April end)
    return {1:'%d0531'%y,2:'%d0831'%y,3:'%d1130'%y,4:'%d0430'%(y+1)}[k]
qme=[monthend_rule(y,k) for (y,k) in qkeys]
def qavail(rule):
    QW=np.full(NW,-1)
    for w,l in enumerate(wl):
        for q in range(NQ):
            if l>rule[q] if rule is qdl else l>=rule[q][:6]+'28' and l[:6]>=rule[q][:6]: pass
    return QW
# simpler explicit
def qidx(rule,strict_after_day=True):
    QW=np.full(NW,-1)
    for w,l in enumerate(wl):
        ok=[q for q in range(NQ) if l>rule[q]]
        if ok: QW[w]=max(ok)
    return QW
QW_dl=qidx(qdl)
# month-end rule: usable at last week of that month or later -> use weeks with date >= last friday of month: approximate as date > rule-7days
def qidx_me():
    QW=np.full(NW,-1)
    for w,l in enumerate(wl):
        nxt=wl[w+1] if w+1<NW else '99999999'
        ok=[q for q in range(NQ) if (l[:6]==qme[q][:6] and nxt[:6]!=l[:6]) or l[:6]>qme[q][:6]]
        if ok: QW[w]=max(ok)
    return QW
QW_me=qidx_me()
def qw(X,QW):
    o=np.full((NW,S),np.nan); ok=QW>=0; o[ok]=X[QW[ok]]; return o
def qd(X,k=1):
    o=np.full(X.shape,np.nan); o[k:]=X[k:]-X[:-k]; return o
def qrank(X,w):
    o=np.full(X.shape,np.nan)
    for q in range(w-1,X.shape[0]):
        win=X[q-w+1:q+1]; lo=np.nanmin(win,axis=0); hi=np.nanmax(win,axis=0)
        o[q]=(X[q]-lo)/np.where(hi>lo,hi-lo,np.nan)
    return o
def yoyq(X):
    o=np.full(X.shape,np.nan); o[4:]=X[4:]-X[:-4]; return o
qGMq1=qd(GM); qGMq2=np.vstack([np.full((1,S),np.nan),qd(GM)[:-1]]); qINVq1=qd(INV); qINVq2=np.vstack([np.full((1,S),np.nan),qd(INV)[:-1]])
qGMpos=qrank(GM,12); qOPMpos=qrank(OPM,8); qINVpos=qrank(INV,12); qGMy=yoyq(GM); qOPMy=yoyq(OPM)
day=np.array([int(l[6:8]) for l in wl])
def wk_exact(Mo):
    idx=np.where(day>=11,WT,WT-1); o=np.full((NW,S),np.nan); ok=idx>=0; o[ok]=Mo[idx[ok]]; return o
NH_=wk_exact(fa['NH']); ACC_=wk_exact(fa['ACC']); Y3acc_=wk_exact(fa['Y3acc'])
FOR3_=wk(fa['FOR3']); COVw=wk(COV.astype(float))>0
P26=np.full((NW,S),np.nan); P26[26:]=CA[26:]/CA[:-26]-1
UNI={'分析師覆蓋股':COVw&valid,'全市場(股價>=10)':valid}
def pct(X,u,w,q):
    v=X[w][u[w]&np.isfinite(X[w])]
    if len(v)<20: return np.zeros(S,bool)
    return X[w]>=np.percentile(v,q)
def rebal_weeks(QW,start):
    return [w for w in range(1,NW-1) if QW[w]!=QW[w-1] and wl[w]>=start]
def run(sel,U,RW,cost=0.006,minn=3):
    per=[];idx=[];prev=set();ys=[];n=[]
    for a,b in zip(RW[:-1],RW[1:]):
        ok=U[a]&sel(a)&np.isfinite(CA[a])&np.isfinite(CA[b])
        cur=set(np.where(ok)[0]); turn=1 if not prev else len(cur-prev)/max(len(cur),1)
        ir=IW[b]/IW[a]-1
        r=(np.clip(CA[b][ok]/CA[a][ok]-1,-0.9,5).mean()-cost*turn) if ok.sum()>=minn else ir
        per.append(r);idx.append(ir);prev=cur;ys.append(int(wl[a][:4]));n.append(len(cur))
    per=np.array(per);idx=np.array(idx);ys=np.array(ys)
    yrs=(RW[-1]-RW[0])/52.18
    a=np.prod(1+per)**(1/yrs)-1; b=np.prod(1+idx)**(1/yrs)-1
    return (a-b)*100,((per-idx)>0).mean()*100,np.mean(n)
def strategies(Q):
    GMq1,GMq2,INVq1,INVq2,GMpos,OPMpos,INVpos,GMy,OPMy=[qw(X,Q) for X in (qGMq1,qGMq2,qINVq1,qINVq2,qGMpos,qOPMpos,qINVpos,qGMy,qOPMy)]
    return [
     ('R1 毛利率連2季上升',lambda U:lambda w:(GMq1[w]>0)&(GMq2[w]>0),0),
     ('R2 毛利率連2季升＋股價漲',lambda U:lambda w:(GMq1[w]>0)&(GMq2[w]>0)&(P26[w]>0),0),
     ('R3 毛利率、營益率都年增',lambda U:lambda w:(GMy[w]>0)&(OPMy[w]>0),0),
     ('R4 營益率創8季新高',lambda U:lambda w:OPMpos[w]>=0.999,0),
     ('R5 營益率創8季新高＋營收加速>0',lambda U:lambda w:(OPMpos[w]>=0.999)&(ACC_[w]>0),0),
     ('R6 營益率年增前20%＋營收創新高',lambda U:lambda w:pct(OPMy,U,w,80)&(NH_[w]==1),0),
     ('R7 毛利率年增>2點＋營收加速＋股價漲',lambda U:lambda w:(GMy[w]>2)&(ACC_[w]>0)&(P26[w]>0),0),
     ('M1 毛利率年增＋營益率年增＋外資買＋股價漲',lambda U:lambda w:(GMy[w]>0)&(OPMy[w]>0)&(FOR3_[w]>0)&(P26[w]>0),0),
     ('M2 營收創新高＋毛利率年增＋外資買超',lambda U:lambda w:(NH_[w]==1)&(GMy[w]>0)&(FOR3_[w]>0),0),
     ('C1 毛利率在12季低檔＋季增',lambda U:lambda w:(GMpos[w]<=0.25)&(GMq1[w]>0),1),
     ('C2 C1＋存貨天數季減',lambda U:lambda w:(GMpos[w]<=0.25)&(GMq1[w]>0)&(INVq1[w]<0),1),
     ('C3 存貨天數12季高檔＋開始下降',lambda U:lambda w:(INVpos[w]>=0.75)&(INVq1[w]<0),1),
     ('C4 存貨連2季降＋營收YoY改善',lambda U:lambda w:(INVq1[w]<0)&(INVq2[w]<0)&(Y3acc_[w]>0),0),
     ('C5 毛利率低檔回升＋存貨降＋營收改善',lambda U:lambda w:(GMpos[w]<=0.25)&(GMq1[w]>0)&(INVq1[w]<0)&(Y3acc_[w]>0),1),
     ('C6 C5＋外資買超',lambda U:lambda w:(GMpos[w]<=0.25)&(GMq1[w]>0)&(INVq1[w]<0)&(Y3acc_[w]>0)&(FOR3_[w]>0),1)]
SA=strategies(QW_me); SB=strategies(QW_dl)
for un,U in UNI.items():
    print('\n####',un,'｜每季財報公布後換股（扣0.6%×換手）；起點2018/04，需12季歷史者2020/04')
    print('%-34s %22s   %22s'%('策略','月底才用（4/5/8/11月底）','截止日後第一週'))
    for (nm,fA,need),(_,fB,_) in zip(SA,SB):
        s0='20200401' if need else '20180401'
        a=run(fA(U),U,rebal_weeks(QW_me,s0)); b=run(fB(U),U,rebal_weeks(QW_dl,s0))
        print('%-34s 超額%+5.1f 贏季%3.0f%% 持股%4.0f   超額%+5.1f 贏季%3.0f%% 持股%4.0f'%(nm,a[0],a[1],a[2],b[0],b[1],b[2]),flush=True)
print('\n換股週（截止日後第一週）示例：',[wl[w] for w in rebal_weeks(QW_dl,'20240101')][:8])
